# Your student programming workspace

Terraform created this server. Ansible installed Python and Git and copied these files.

```bash
cd /home/ubuntu/student-workspace
python3 hello.py
python3 calculator.py
python3 even_odd.py
```

The calculator asks for the first number, the second number, then an operation.
For example, enter `2`, `3`, then `+` to get `Result: 5`.

Try editing a separate copy of a program:

```bash
cp hello.py my_practice.py
nano my_practice.py
python3 my_practice.py
```

Ansible restores the original managed examples when rerun. Keep your own work in
separate files and download it before deleting the server. Terraform destruction
removes the server and its workspace. There is no automatic backup.

