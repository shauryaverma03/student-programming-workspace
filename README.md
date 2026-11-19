# Automated Student Programming Workspace Setup

A simple classroom project using **Terraform and Ansible**.

Terraform creates one Ubuntu server on AWS. Ansible installs Python 3 and Git,
creates a workspace, and copies three practice programs. The student uses SSH
and a terminal to run the programs. No website or database is needed.

## What each tool does

| Tool | Responsibility |
|---|---|
| Terraform | Creates the EC2 instance, encrypted root disk, and SSH security group; outputs the server IP |
| Ansible | Installs Python and Git, creates the workspace, copies exercises, and verifies the result |
| AWS EC2 | Hosts the Ubuntu server |
| Python | Runs the three practice programs |

```text
Your laptop
  +-- Terraform -- AWS API --> Ubuntu EC2 server
  +-- Ansible ---- SSH ----> Python + Git + practice files

Student -- SSH --> /home/ubuntu/student-workspace
```

## Folder structure

```text
student-programming-workspace/
  README.md
  requirements.txt
  ansible.cfg
  terraform/
    versions.tf
    variables.tf
    main.tf
    outputs.tf
    terraform.tfvars.example
    .terraform.lock.hcl
  ansible/
    inventory.ini.example
    setup.yml
    verify.yml
    tasks/verify.yml
    files/
      hello.py
      calculator.py
      even_odd.py
      WORKSPACE_GUIDE.md
  tests/test_programs.py
  docs/
    CLASS_DEMO.md
    VALIDATION.md
    (project documentation and synopsis)
```

## 1. Prepare your laptop and AWS account

Use Linux, macOS, or Ubuntu WSL as the control environment. On Windows, run the
commands inside Ubuntu WSL, not PowerShell.

Install Terraform (1.5 or later), Python 3.12, an SSH client, and the AWS CLI.
The project uses the AWS provider 6.x and Ansible Core 2.19.x.

For macOS with Homebrew, the prerequisite commands are:

```bash
brew tap hashicorp/tap
brew install hashicorp/tap/terraform python@3.12 awscli
```

For other systems, follow the official installation guides listed below.
On Ubuntu 24.04, Python 3.12 is the system Python; install its venv package if needed.

Open a terminal in this project folder. For the requested Desktop location:

```bash
cd "$HOME/Desktop/student-programming-workspace"
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Configure the AWS CLI using your account's supported authentication method and
confirm the intended account with:

```bash
aws sts get-caller-identity
```

For a profile, set `AWS_PROFILE` in this same terminal. Terraform uses the AWS
credential chain; do not put access keys in Terraform files.

Before continuing, have these items available in the **same AWS region**:

- An EC2 key pair and its private key stored locally, outside the project folder.
  In EC2 > Key pairs, you can create a key pair and download the private key.
- An existing public subnet. In VPC > Subnets, choose one with a route to an
  internet gateway and outbound internet access. A suitable subnet in a default
  VPC is sufficient if your account has one. This project does not create a VPC,
  subnet, internet gateway, or key pair.
- Permission to read the existing subnet, key pair, and Ubuntu AMI and to create,
  tag, and delete EC2 instances, volumes, and security groups/rules.
- Your current public IPv4 address, such as the address reported by your network
  administrator or a public IP lookup. It must be followed by `/32` below.

The server, disk, and public IPv4 address can incur charges. Check your account's
pricing and remove the project resources when finished; do not assume free usage.

## 2. Configure Terraform

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
```

Edit `terraform/terraform.tfvars` and replace the example values:

```hcl
aws_region       = "us-east-1"
subnet_id        = "subnet-YOUR_REAL_SUBNET_ID"
key_pair_name    = "YOUR_EXISTING_EC2_KEY_PAIR_NAME"
allowed_ssh_cidr = "YOUR_CURRENT_PUBLIC_IPV4/32"

project_name  = "student-programming-workspace"
instance_type = "t3.micro"
```

These are placeholders, not working credentials or resource IDs. If you select
another region, use a subnet and key pair from that region. Only your supplied
IPv4 address is allowed inbound on SSH port 22. No web ports are opened.

Terraform automatically looks up a Canonical Ubuntu 24.04 x86_64 image. You can
set `ubuntu_ami_id` to a specific Canonical image in the region. After the first
deployment, pin the `selected_ami_id` output if you want later plans to reuse
that image; a new latest image can otherwise cause an instance replacement.

## 3. Create the server

Run from the project root:

```bash
terraform -chdir=terraform init
terraform -chdir=terraform fmt -check
terraform -chdir=terraform validate
terraform -chdir=terraform plan
terraform -chdir=terraform apply
terraform -chdir=terraform output
```

Review the plan, then enter `yes` when Terraform asks to apply. The plan should
create one instance, one security group, and two security group rules. The
encrypted 8 GiB root volume is part of the instance configuration. Existing
network resources and the existing key pair are read, not managed or destroyed.

Copy the `public_ip` value. AWS creation may take a few minutes. No Ansible tasks
run automatically during `terraform apply`.

## 4. Verify the SSH connection

Replace the uppercase placeholders, using the matching private key:

```bash
chmod 600 /ABSOLUTE/PATH/your-key.pem
ssh -i /ABSOLUTE/PATH/your-key.pem ubuntu@PUBLIC_IP
```

Verify the new server host key before accepting it. The EC2 console system log
includes the SSH host key fingerprints for comparison. Leave host key checking
enabled. Once connected, type `exit` to return to the laptop.

## 5. Configure and run Ansible

```bash
cp ansible/inventory.ini.example ansible/inventory.ini
```

Edit the new inventory with the server's actual IP and an absolute private key path:

```ini
[workspace]
lab ansible_host=YOUR_SERVER_IP ansible_user=ubuntu

[workspace:vars]
ansible_ssh_private_key_file=/absolute/path/to/your-key.pem
ansible_python_interpreter=/usr/bin/python3
```

If the path contains spaces, put quotes around its value. Run from the project
root, with the virtual environment active:

```bash
ansible-playbook -i ansible/inventory.ini ansible/setup.yml --syntax-check
ansible -i ansible/inventory.ini workspace -m ansible.builtin.ping
ansible-playbook -i ansible/inventory.ini ansible/setup.yml
```

The playbook waits for SSH readiness, checks for Ubuntu, installs Python and Git,
creates the directory, copies the examples, and verifies the tools and programs.
It reports a failure if the verification result differs from the expected result.
Ubuntu EC2 images normally allow the ubuntu user to use sudo without a password.

The workspace is `/home/ubuntu/student-workspace`. It is owned by ubuntu; the
directory mode is 0755 and file modes are 0644.

## 6. Use the programming workspace

Connect again through SSH and run:

```bash
python3 --version
git --version
cd /home/ubuntu/student-workspace
ls -l
python3 hello.py
python3 calculator.py
python3 even_odd.py
```

- Hello World prints `Hello from my automated workspace!`.
- The calculator asks for the first number, the second number, and an operation.
  Enter `2`, `3`, and `+` to get `Result: 5`. It supports `+`, `-`, `*`, and `/`.
- The even/odd checker reports `4 is even.` or `7 is odd.` for those inputs.
- Invalid input prints an error and exits with status 1; valid runs exit with 0.

For student edits, copy an example to a new filename. Ansible restores managed
files when rerun. It does not remove other files students create in the directory.

## 7. Verify or repeat the setup

Exit SSH before running these commands on your laptop:

```bash
# Read-only checks of the installed tools and practice programs:
ansible-playbook -i ansible/inventory.ini ansible/verify.yml

# Reapply the desired configuration:
ansible-playbook -i ansible/inventory.ini ansible/setup.yml
```

The second setup run should avoid unnecessary changes. Package cache refreshes
or student edits to managed files can legitimately cause changes.

You can try the exercises locally without AWS:

```bash
python3 ansible/files/calculator.py
python3 -m unittest discover -s tests -v
```

Local tests do not verify AWS provisioning or remote package installation. See
`docs/VALIDATION.md` for the checks actually performed before delivery.

## 8. Remove the cloud resources

Download any student work you want to keep, then run on your laptop:

```bash
terraform -chdir=terraform plan -destroy
terraform -chdir=terraform destroy
```

Review the resources and enter `yes` to delete them. This removes the server,
its root disk, security group, and rules. The workspace is deleted with the disk.
It does not remove the existing subnet or key pair. Check the EC2 console to
confirm cleanup. Keep the Terraform state until destruction has completed.

Do not commit private keys, credentials, actual inventory, `.tfvars`, or state to
Git. The included `.gitignore` excludes them. The provider lock file should be
committed.

## Troubleshooting

| Problem | Check |
|---|---|
| Terraform has no AWS credentials | Activate the correct AWS login/profile and run `aws sts get-caller-identity` |
| Subnet or key pair not found | Ensure the names/IDs and region agree |
| No matching Ubuntu AMI | Confirm the region has the Canonical Ubuntu 24.04 x86 image, or supply its AMI ID |
| SSH times out | Check instance status, public IP, subnet internet route, network ACLs, and your current public IP `/32` |
| Permission denied (publickey) | Use ubuntu, the matching private key, and file permission 600 |
| SSH host key changed | Verify the new EC2 fingerprint; after replacing a server, remove only the obsolete known-host entry using `ssh-keygen -R PUBLIC_IP`, then reconnect |
| apt is busy | Initial Ubuntu startup may be using apt; the playbook waits for the lock, and can be rerun if startup takes longer |
| Ansible not found | Activate `.venv` and install `requirements.txt` |
| Student example changed after setup | The examples are managed files; practise in separate copies |

## Explain it in class

> Terraform creates the computer. Ansible makes it ready for programming.
> My project prepares a Python workspace automatically, verifies it, and removes
> the cloud resources after use.

See `docs/CLASS_DEMO.md` for the presentation sequence. The project documentation
and synopsis in `docs/` describe the same one-server design.

## Official references

- [Install Terraform](https://developer.hashicorp.com/terraform/install)
- [Terraform CLI](https://developer.hashicorp.com/terraform/cli/commands)
- [Ansible installation](https://docs.ansible.com/projects/ansible/latest/installation_guide/intro_installation.html)
- [Ansible playbooks](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_intro.html)
- [AWS CLI authentication](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-authentication.html)
- [EC2 key pairs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html)

