# Your student programming workspace

Terraform creates the cloud server. Ansible prepares Python, Git, this directory,
and the Student Lab web interface.

Open the Terraform workspace_url output in your browser from the allowed IP.
Use My program in the Python playground to write your own code, or edit the
Hello World, Calculator, and Even or odd starters. Supply Program input one line
per input() call, then press Run code (or Ctrl/Cmd+Enter). The code runs in your
browser using Pyodide, with a fresh runtime each time. Use Stop for a long loop.
Drafts are saved on this device. Use Download .py to keep a portable copy.
The Overview page shows host runtime details and this browser's recent runs.

You can also run the exercises through SSH:

```bash
cd /home/ubuntu/student-workspace
python3 hello.py
python3 calculator.py
python3 even_odd.py
```

For the calculator, enter 2, 3, and + to get Result: 5.
To practise editing, make a separate copy:

```bash
cp hello.py my_practice.py
nano my_practice.py
python3 my_practice.py
```

Ansible restores the managed examples when rerun. Your new files are preserved,
but must be downloaded before destroying the server. There is no automatic backup.
The host verification API only runs the three trusted example scripts; your
edited code runs separately in the browser and does not overwrite those files.
