# Student Lab classroom presentation

## Project title

Automated Cloud Programming Workspace using Terraform and Ansible.

## Before class

Run `python3 app/server.py` (or add `--port 8001`) and open the printed URL.
The local version works without internet or AWS. For a cloud presentation,
complete the AWS deployment in README.md beforehand and test from the classroom
network. Keep the allowed IP current. Do not show credentials or private keys.

## A five-minute walkthrough

1. **Problem (30 seconds):** Setting up Python, Git, files, and services manually
   takes time and produces inconsistent student environments.
2. **Overview (45 seconds):** Show live Python and Git versions, the three
   exercises, and the Local demo/AWS lab environment label. Explain which mode
   is actually running; local mode does not demonstrate cloud provisioning.
3. **Playground (90 seconds):** Open My program. Write a loop that prints the
   squares of 1 through 5. Run it, edit it, and run again. Add input() and supply
   a value in Program input. Introduce a syntax error and show the traceback.
   Download main.py. Show that reloading preserves the browser draft.
   Explain that Pyodide runs the code inside a browser worker, not on EC2.
4. **Automation (90 seconds):** Open Deployment guide and enter presentation
   mode. Show the architecture. Terraform creates EC2 and network rules;
   Ansible installs packages, deploys the application, configures Nginx, and
   enables systemd. Show the actual repository files if asked.
5. **Repeatability (45 seconds):** Show a completed Ansible rerun if you have a
   deployed server. Explain handlers and idempotence. Show the automated tests.
   Explain cleanup with terraform destroy. Exit presentation mode with Escape.

## Commands to show

```bash
python3 -m unittest discover -s tests -v
terraform -chdir=terraform validate
terraform -chdir=terraform plan
ansible-playbook -i ansible/inventory.ini ansible/setup.yml
ansible-playbook -i ansible/inventory.ini ansible/verify.yml
```

Terraform and Ansible cloud commands require configured AWS access, a real
inventory, and a server. Do not claim these ran based only on local tests.
Review Terraform plans before apply or destroy; deployment can incur charges.

## Viva answers

**What are the two syllabus technologies?** Terraform and Ansible. Python is
the application runtime; Nginx serves as the reverse proxy; AWS hosts the server.

**What does Terraform manage?** One EC2 instance with an encrypted disk, a
security group, SSH and HTTP ingress rules, and an outbound rule. It reads an
existing subnet, key pair, and Canonical Ubuntu AMI.

**What does Ansible manage?** Python/Git/Nginx packages, workspace ownership,
exercise files, app files, the systemd unit, and the Nginx site configuration.

**What is a handler?** A task triggered by configuration changes, used here to
restart the app or validate and reload Nginx after relevant files change.

**What is idempotence?** Reapplying the same configuration avoids unnecessary
changes when the managed resources already match the desired state.

**Why Nginx and systemd?** Nginx receives browser requests and proxies them to
the loopback Python app. Systemd starts the app at boot and restarts it on failure.

**Can students write their own code?** Yes. They edit any starter or use My
program, supply input, and run Python in a fresh browser Web Worker. Pyodide
provides the Python interpreter and virtual filesystem. Student code is never
sent to the server for host execution. Stop and a 10-second timeout terminate
runs; output is limited to 64 KB. Large memory allocations can still exhaust
browser resources, so this is a beginner classroom environment.

**What is stored?** Code/input drafts and run history in this browser's localStorage. No student
accounts, database, or shared grading system are included.

**Is it microservices?** No. One web application deployed using two DevOps tools.

**Which practical does it match?** Practical 15: Terraform infrastructure
provisioning followed by Ansible configuration; it also demonstrates inventories,
playbooks, AWS application deployment, variables, facts, templates, and handlers.

**What are the limits?** The class demo uses HTTP and IP-restricted access.
It has no login or TLS. Local tests do not prove successful AWS deployment.

**What happens after destroy?** EC2, its disk, and the project's network rules
are removed. Save student work first. The existing subnet and key pair remain.
