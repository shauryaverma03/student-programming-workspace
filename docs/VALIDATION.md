# Validation record

Checked on 19 November 2026 before packaging the project.

## Completed checks

| Check | Result |
|---|---|
| `terraform init -backend=false -input=false` | Passed; installed the signed HashiCorp AWS provider and generated the lock file |
| `terraform fmt -check -recursive` | Passed |
| `terraform validate` | Passed with the installed AWS provider schema |
| Ansible setup playbook syntax check | Passed with the example inventory |
| Ansible verification playbook syntax check | Passed with the example inventory |
| Ansible inventory parsing | Passed; workspace group contains lab |
| Local Python exercise tests | Passed: 5 test methods covering 18 command-line input scenarios |

The Python checks cover the welcome output, all four arithmetic operations,
division by zero, invalid numbers, invalid operations, non-finite inputs,
overflow, incomplete input, positive and negative integers, zero, and invalid
integer input. They passed on Python 3.12.14 and Python 3.14.8.

Validation tools used: Terraform 1.16.4, HashiCorp AWS provider 6.73.0,
Ansible Core 2.19.15, and Python 3.12.14 on macOS ARM64. The Terraform lock file
records the provider selection and checksums. Provider binaries and the temporary
Ansible validation environment are not included in the delivered project.

## Deployment status

No AWS resources have been created. No AWS plan, apply, or destroy command has
been executed for this project. Remote SSH access, Ubuntu package installation,
remote verification, repeat-run behaviour, and resource cleanup still require
testing with your AWS account and configuration.

Before deployment, fill in the actual region, public subnet ID, EC2 key pair
name, allowed SSH IP, server IP in inventory, and private key path. Follow the
README in order. Syntax and local tests do not prove that the cloud deployment
will succeed with a particular account or network.

## Repeat the local checks

Run from the project root after installing the prerequisites and Ansible:

```bash
python3 -m unittest discover -s tests -v
terraform -chdir=terraform init -backend=false -input=false
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform validate
ansible-playbook -i ansible/inventory.ini.example ansible/setup.yml --syntax-check
ansible-playbook -i ansible/inventory.ini.example ansible/verify.yml --syntax-check
ansible-inventory -i ansible/inventory.ini.example --graph
```

The example IP is reserved for documentation. Do not use the example inventory
for real remote execution. These syntax checks do not connect to that IP.

