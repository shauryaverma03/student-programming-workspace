# Classroom demonstration

## Before class

1. Set up your AWS login, existing public subnet, and EC2 SSH key pair.
2. Fill in `terraform/terraform.tfvars`; keep the private key outside the project.
3. Install prerequisites and Ansible as described in the README.
4. Try the Python exercises locally and keep screenshots as a backup.
5. Update your allowed SSH `/32` if the classroom uses a different network.

## Demonstration sequence

### 1. Explain the idea

“My project automatically prepares a Linux programming workspace. Terraform
creates an Ubuntu server, and Ansible installs Python and Git and copies practice
programs. The student can then log in and start programming.”

### 2. Show the infrastructure code

Open `terraform/main.tf`. Point out the existing subnet and key pair lookups,
security group, Ubuntu image, and EC2 instance. Show the inputs and outputs.

Run from the project root:

```bash
terraform -chdir=terraform init
terraform -chdir=terraform validate
terraform -chdir=terraform plan
terraform -chdir=terraform apply
terraform -chdir=terraform output -raw public_ip
```

Explain that Terraform manages infrastructure; it does not install the exercises.
Enter the resulting IP in the Ansible inventory and verify the first SSH host key
as described in the README. AWS startup can take several minutes.

### 3. Show the Ansible playbook

Open `ansible/setup.yml`. Identify packages, directory creation, file copying,
ownership, and verification. Then run:

```bash
ansible-playbook -i ansible/inventory.ini ansible/setup.yml
```

### 4. Show the result

Connect through SSH using your actual key and IP. On the server:

```bash
python3 --version
git --version
cd /home/ubuntu/student-workspace
ls -l
python3 hello.py
python3 calculator.py
python3 even_odd.py
```

Use `2`, `3`, and `+` in the calculator. Use `7` in the even/odd checker.
Optionally demonstrate division by zero and explain the error message.

### 5. Demonstrate repeatability

Exit SSH and rerun the setup playbook on the laptop. Explain that resources
already in the desired state do not need to change. An expired package cache
may still refresh.

### 6. Clean up

Save any work, review the destruction plan, and destroy the project resources:

```bash
terraform -chdir=terraform plan -destroy
terraform -chdir=terraform destroy
```

Show that the EC2 instance is terminated. The existing subnet and key pair remain.

## Common viva questions

**What is Terraform doing?** Creating and tracking the cloud infrastructure.

**What is Ansible doing?** Configuring the server's tools, folders, and files.

**Why use both?** They demonstrate the infrastructure and configuration steps
separately, with a clear handoff through the server IP.

**What is an inventory?** The file telling Ansible which server to connect to
and which login and SSH key to use.

**What is idempotence?** Reapplying the configuration avoids unnecessary changes
when the managed resources already match the requested state.

**What is Terraform state?** Terraform's record mapping configuration to managed
resources. It is needed to plan changes and destroy the correct resources.

**Is it a website or a microservices application?** No. It is one programming
workspace prepared by two DevOps tools.

**What happens to student files after destruction?** They are removed with the
server disk unless saved elsewhere first.

