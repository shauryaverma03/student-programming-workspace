# Student Lab: Automated Cloud Programming Workspace

A classroom-ready Python programming lab with a web dashboard, deployed using
**Terraform and Ansible**. Matches INT333 Practical 15: Terraform with Ansible
for end-to-end automation.

## What the project does

Terraform creates an Ubuntu EC2 server, encrypted 8 GiB disk, and IP-restricted
SSH and HTTP rules. Ansible installs Python, Git, and Nginx, copies the student
exercises and web application, and starts the application with systemd.
Students open the lab in a browser, write their own Python programs, and run them.
Three editable starter exercises provide a starting point.

This is one application deployed using two DevOps tools, not two microservices.

### The interface

- **Overview:** live Python/Git versions, exercise availability, environment,
  exercise cards, architecture overview, and recent runs from this browser.
- **Python playground:** a code editor with line numbers, indentation, custom
  programs, editable Hello World/calculator/even-odd starters, input, output,
  Python tracebacks, Stop, autosaved drafts, and .py file import/download.
- **Deployment guide:** architecture, deployment commands, viva answers, and
  presentation mode. Use Escape to exit presentation mode.

The application uses Python's standard library and HTML/CSS/JavaScript. It needs
no frontend build, external runtime CDN, font, database, or pip dependency at runtime.
The browser Python files are vendored in app/static/vendor/pyodide (~13 MB).
Student-written Python runs using the self-hosted Pyodide 314.0.8 runtime in a
fresh Web Worker, with its own virtual filesystem. It does not execute as a host
Python process or access the host disk. Standard-library console programs are
supported; additional pip packages, desktop GUIs, and host subprocesses are not.
Stop terminates the worker; a 10-second execution timeout and 64 KB output limit
handle runaway programs. Runtime initialization has a separate 60-second timeout.
These are classroom safeguards, not a guarantee against browser memory exhaustion.

Drafts (code and input) and recent activity are saved in browser localStorage.
Each starter has its own draft. Clearing browser data removes them; use Download
.py for a durable copy. There is no shared database, account, or cross-device sync.
Program input is supplied before execution, one line per input() call.
Every run starts fresh; variables and virtual files do not persist between runs.
The server API still verifies the three trusted CLI examples, but never accepts
student source for host execution.

## Run locally first

Use Python 3.10 or later (tested on 3.12 and 3.14):

```bash
cd /Users/shauryaverma/Desktop/student-programming-workspace
python3 app/server.py
```

Open **http://127.0.0.1:8000**. If port 8000 is occupied:

```bash
python3 app/server.py --port 8001
```

Then open http://127.0.0.1:8001. Stop with Ctrl+C. The server binds only to
loopback by default. The **Local demo** badge distinguishes this from a cloud
installation. Local execution does not provision or prove AWS deployment.

```bash
python3 -m unittest discover -s tests -v
```

The tests start a temporary loopback HTTP server and check the real API, static
assets, source views, successful execution, invalid inputs, unknown paths,
request limits, and origin checks, as well as the original CLI exercises.

## Architecture

```text
Laptop
  Terraform -- AWS API --> EC2 Ubuntu 24.04
  Ansible   -- SSH -----> packages, files, Nginx, systemd service

Student browser -- HTTP :80 --> Nginx --> 127.0.0.1:8000 Python web service
                                             |
                                      trusted CLI checks only
                                      /home/ubuntu/student-workspace

Browser editor --> Web Worker --> self-hosted Pyodide --> output in browser
```

The app runs as ubuntu rather than root. Nginx is the public-facing reverse
proxy. The Python port is not exposed by the security group. HTTP and SSH are
restricted to the same supplied public IPv4 /32. This is an IP-restricted class
demo using HTTP, without user accounts or TLS; do not enter personal data.

## Repository structure

```text
app/server.py                  Python HTTP API and curated program runner
app/static/                    Dashboard, code editor, Python worker, guide
app/static/vendor/pyodide/      Pinned Python WebAssembly runtime and license
scripts/vendor_pyodide.py       Re-download the pinned runtime when needed
terraform/                     AWS infrastructure, variables, outputs
ansible/setup.yml              Package, file, service, and Nginx configuration
ansible/templates/             Nginx and systemd configuration templates
ansible/files/                 Original Python exercises and student guide
ansible/tasks/verify.yml        CLI and web/API verification
ansible/verify.yml              Standalone verification playbook
tests/                         CLI and HTTP integration tests
docs/CLASS_DEMO.md              Presentation sequence and viva notes
docs/VALIDATION.md              Actual checks and remaining cloud validation
```

The pre-existing Word/PDF synopsis files describe the earlier terminal-only
version. Use this README and CLASS_DEMO.md for the updated web-interface version.

## Deploy to AWS

### 1. Prerequisites

Use macOS, Linux, or Ubuntu WSL as the control environment. Install Terraform
1.5 or later (<2), AWS CLI, an SSH client, and Python 3.12 for Ansible Core 2.19.
Create a virtual environment and install the pinned Ansible dependency:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
aws sts get-caller-identity
```

Set AWS_PROFILE if using a named profile. Never put access keys in Terraform
files. Have an existing EC2 key pair and public subnet in the same AWS region.
The subnet needs an internet gateway route and outbound internet access.
Keep the private key outside the repository. AWS resources can incur charges.

### 2. Configure and provision

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
```

Replace the placeholders with your real region, subnet ID, key pair name, and
current public IPv4 followed by /32. The allowed_ssh_cidr input controls both
SSH (22) and the web interface (80); update it if your classroom network changes.

```bash
terraform -chdir=terraform init
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform validate
terraform -chdir=terraform plan
terraform -chdir=terraform apply
terraform -chdir=terraform output
```

Review the plan before applying. A new deployment manages one instance, one
security group, and three security group rules. The encrypted disk is part of
the instance. The existing subnet and key pair are read, not managed.

Terraform selects the latest matching Canonical Ubuntu 24.04 x86 image. Pin
ubuntu_ami_id to the selected_ami_id output to avoid image changes on later runs.
Terraform does not automatically run Ansible.

### 3. Verify SSH and configure inventory

Compare the SSH host key fingerprint with the EC2 console system log before
accepting the host key. Keep host key checking enabled.

```bash
chmod 600 /absolute/path/to/your-key.pem
ssh -i /absolute/path/to/your-key.pem ubuntu@YOUR_SERVER_IP
```

Exit SSH, then create the actual inventory:

```bash
cp ansible/inventory.ini.example ansible/inventory.ini
```

Replace the example IP and private key path. Quote paths containing spaces.

### 4. Install the application

From the repository root, with the Ansible virtual environment active:

```bash
ansible-playbook -i ansible/inventory.ini ansible/setup.yml --syntax-check
ansible -i ansible/inventory.ini workspace -m ansible.builtin.ping
ansible-playbook -i ansible/inventory.ini ansible/setup.yml
terraform -chdir=terraform output -raw workspace_url
```

Open the printed URL from your allowed public IP. The badge says **AWS lab**
when Ansible has deployed the service with the AWS environment setting. It is
configuration metadata, not independent AWS account or resource verification.

Ansible installs python3, git, and nginx; creates the student workspace; copies
the exercises and app; configures student-lab.service and Nginx; and verifies
both CLI behavior and web execution. Handlers restart/reload services only when
managed files change. No inventory credentials are included in the app.

### 5. Verify repeatability

```bash
ansible-playbook -i ansible/inventory.ini ansible/verify.yml
ansible-playbook -i ansible/inventory.ini ansible/setup.yml
```

The repeat run should avoid unnecessary changes. Package cache expiration or
edits to managed files can legitimately cause changes. Student-created files
are preserved; managed exercise files are restored.

### 6. Troubleshoot

| Symptom | Check |
|---|---|
| Local address already in use | Start with --port 8001 |
| Cannot open the EC2 page | Allowed IP /32, security group port 80, subnet route, instance status |
| SSH times out | Allowed IP, subnet routing, network ACLs, EC2 status |
| SSH permission denied | ubuntu user, matching private key, chmod 600 |
| Bad gateway | sudo systemctl status student-lab; sudo journalctl -u student-lab -n 50 |
| Nginx default page | sudo nginx -t; check sites-enabled/student-lab; rerun Ansible |
| Missing exercise files | Rerun Ansible setup; inspect /home/ubuntu/student-workspace |
| Ansible missing | Activate .venv and install requirements.txt with Python 3.12 |
| AWS lookup fails | Credentials, region, subnet, and key pair must agree |

### 7. Clean up

Download any student work first. Destruction deletes the server and disk.

```bash
terraform -chdir=terraform plan -destroy
terraform -chdir=terraform destroy
```

Review before confirming. The existing subnet and key pair remain. Keep state
until destruction completes and verify cleanup in EC2. Do not commit private
keys, actual inventory, tfvars, credentials, or state.

## Classroom pitch

> My project automates a browser-based student programming workspace on AWS.
> Terraform provisions the infrastructure, Ansible configures and deploys the
> application, and students write and run their own Python in a browser.

See docs/CLASS_DEMO.md for the walkthrough and docs/VALIDATION.md for verification
limits. No AWS resources were created while building the local interface.

## Browser runtime maintenance

The runtime is included so a classroom demo needs no internet after checkout.
To restore the pinned files, run `python3 scripts/vendor_pyodide.py` with internet
access. The script downloads from the CDN documented by the Pyodide project,
saves the upstream license, version, and SHA-256 download record. The record
detects later local changes; it is not an independent publisher signature.
Ansible copies these files along with the rest of app/static.

Official reference: https://pyodide.org/en/stable/usage/webworker.html
