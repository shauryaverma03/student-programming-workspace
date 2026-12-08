# Validation record: editable Student Lab

Checked on 7 December 2026. Students can now write their own Python, edit the
three starters, provide stdin, and run code in a self-hosted Pyodide Web Worker.
No student source is submitted to the server for host execution.

## Completed checks

- 12 Python CLI/HTTP test methods passed on Python 3.14.8. The previous 11-test
  baseline also passed on Python 3.12.16 before the editor change.
- Runtime delivery tests passed for the module loader, JavaScript bootstrap,
  WebAssembly binary, standard-library zip, and JSON lockfile. MIME types and
  the WebAssembly magic bytes were checked. Unknown runtime paths return 404.
- JavaScript syntax checks passed for app.js and python-worker.js.
- Browser: custom input-driven squares program returned [1, 4, 9, 16, 25].
- Browser: malformed code displayed a SyntaxError traceback referencing main.py.
- Browser: an infinite loop was terminated automatically after 10 seconds.
- Browser: Stop terminated a run; code and input survived a page reload.
- Export/import controls are implemented. Automated browser download capture
  stalled, so actual .py download and import were not verified in this session.
- The original trusted-program API tests, payload limits, path restrictions,
  and origin checks still passed. That API does not accept edited code.
- Terraform validation and both Ansible syntax checks passed for the preceding
  interface deployment. This editor update changes app/static, which the same
  Ansible copy task deploys; it does not change the Terraform resources.

The pinned Pyodide 314.0.8 runtime is included under app/static/vendor/pyodide.
The download script records SHA-256 values; those detect subsequent local
changes, not independent publisher authenticity. The upstream license is included.
No runtime CDN connection or npm install is needed to run the checked-out app.

## Execution and storage limits

Each run has a fresh worker and virtual filesystem. Stop and a 10-second timer
terminate the worker. Python startup has a separate 60-second limit. Captured
output is limited to 64 KB per stream. Large allocations can still exhaust the
browser's memory; this is a classroom environment, not a resource-hardened service.
Python standard-library console programs are supported. Extra pip packages,
desktop windows, and host subprocess execution are not provided.

Drafts and inputs are stored in browser localStorage, independently for each
starter and My program. There is no shared database, account, grading, or cross-
device sync. Download .py to preserve code outside browser storage.

## Cloud verification limits

No AWS resources were provisioned and no remote Ansible deployment was executed.
The AWS environment label is launch configuration, not independent AWS evidence.
Actual provisioning, SSH, Nginx, systemd, remote assets, and rerun idempotence
still require deployment using the real account and inventory in README.md.
The EC2 class demo uses IP-restricted HTTP access rather than public accounts.
The older Word/PDF synopsis artifacts describe the original terminal-only lab.

## Repeat checks

```bash
python3 -m unittest discover -s tests -v
node --check app/static/app.js
node --check app/static/python-worker.js
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform validate
source .venv/bin/activate
ansible-playbook -i ansible/inventory.ini.example ansible/setup.yml --syntax-check
ansible-playbook -i ansible/inventory.ini.example ansible/verify.yml --syntax-check
```

Use the example inventory only for syntax checking. For a UI smoke test, write
an input-driven program, verify its result, try a syntax error and an infinite
loop, reload to verify draft persistence, and download main.py.
