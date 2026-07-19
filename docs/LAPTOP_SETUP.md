# Laptop / New-Machine Setup — BEAST PROC

Bootstrap the full Odoo 14 Enterprise stack on a fresh machine after cloning
this repo. The repo tracks **only the project** (`addons/`, `docs/`, configs);
Odoo core, Enterprise, and the custom vendor portal are **gitignored** and
must be supplied per machine.

> After setup, read `HANDOFF.md` (repo root) to resume the work — the active
> program continues at **task #38**.

---

## 0. Prerequisites
- **Python 3.10** (Windows build used here: see `requirements-win310.txt`).
- **PostgreSQL** (12–14) running locally, with a role that can create DBs.
- **Git**. On Windows, Git Bash is assumed for the shell snippets below.
- Build tools for a couple of wheels (Windows: the usual VC++ build tools;
  Linux/macOS: a C compiler + `libpq`/`libxml2`/`libxslt` dev headers).

---

## 1. Clone the project
```bash
git clone https://github.com/Saleh-admin/Beast-Proc.git "Beast Proc"
cd "Beast Proc"
git log --oneline -8      # confirm the latest commit is present
```

## 2. Supply the gitignored dependencies
Place these INSIDE the project root (they are `.gitignore`d on purpose):

| Path | What | Where to get it |
|---|---|---|
| `odoo/` | Odoo 14 **Community** source | Odoo 14.0 (git branch `14.0` or the same build used originally) |
| `enterprise/` | Odoo 14 **Enterprise** addons | Your licensed Odoo Enterprise 14.0 copy |
| `odoo-infra-staging-v2/` | contains `custom_vendor_portal` (`portal.vendor`) | Copy from the original machine / your infra repo |

Without `odoo-infra-staging-v2/custom_vendor_portal` the vendor-portal
integrations (invites, engagement, upcoming reviewer portal) won't load. The
BEAST code guards `'portal.vendor' not in env`, so **tests skip** gracefully,
but the live features need it.

## 3. Python environment
```bash
python -m venv venv
# Windows (Git Bash):
venv/Scripts/python.exe -m pip install --upgrade pip
venv/Scripts/python.exe -m pip install -r requirements-win310.txt
# (on macOS/Linux use venv/bin/python and, if needed, requirements from the
#  Odoo 14 core requirements.txt for your OS)
```

## 4. Configuration
```bash
cp docs/odoo.conf.local.example odoo.conf        # then edit paths + DB creds
```
Set `addons_path` to your absolute paths (order: `odoo/addons`, `enterprise`,
`odoo-infra-staging-v2`, `addons`) and the `db_user`/`db_password` to your
local Postgres role. `data_dir` → a local `filestore/` (gitignored).

> `odoo.conf.local` and `filestore/` are gitignored, so machine-specific
> settings never get committed. You can keep the working file named
> `odoo.conf` (as on the original machine) or `odoo.conf.local`.

## 5. Create the databases
Two DBs, mirroring the original machine:
- **`beast_dev`** — interactive dev DB (served on `:8069`).
- **`beast_test`** — test DB (tests run on `:8070`; dev upgrades use `:8071`).

Create them fresh by installing `beast_proc_core` (it **cascades** every
`beast_proc_*` addon):
```bash
# dev DB (interactive)
venv/Scripts/python.exe odoo/odoo-bin -c odoo.conf -d beast_dev \
  -i beast_proc_core --stop-after-init

# test DB
venv/Scripts/python.exe odoo/odoo-bin -c odoo.conf -d beast_test \
  -i beast_proc_core --stop-after-init
```
(If you prefer, restore a `beast_dev` dump from the original machine instead
of `-i`. If you restore an OLD dump, watch for the orphan `ir.actions.
act_window` gotcha — see `HANDOFF.md` §6.)

## 5b. (Optional) Restore the EXACT database instead of a fresh install

If you have the snapshot artefacts (created 2026-07-19; travel by file/drive,
NOT in git) and want the identical data state (configured workflows, test PRs,
etc.) rather than a clean `-i`:

- `beast_dev-<date>.dump` — `pg_dump` custom-format of `beast_dev`.
- `beast_dev-filestore-<date>.tgz` — the `beast_dev` attachments.

Restore (PostgreSQL 14+; use the same major version you dumped from — these
were dumped with pg 17):
```bash
# 1. create an empty DB owned by the odoo role
createdb -h localhost -U odoo14 beast_dev            # (enter the db password)
# 2. restore the schema + data
pg_restore -h localhost -U odoo14 -d beast_dev --no-owner "beast_dev-<date>.dump"
# 3. restore the attachments into <data_dir>/filestore/
mkdir -p filestore/filestore
tar -xzf "beast_dev-<date>.tgz" -C filestore/filestore     # yields filestore/filestore/beast_dev
```
Then start the server (§7). If Odoo prompts about module updates on first run,
run once with `-u beast_proc_core --stop-after-init` to reconcile, then start
normally. (`beast_test` doesn't need restoring — the suite rebuilds it.)

## 6. Verify — run the suite
```bash
venv/Scripts/python.exe odoo/odoo-bin -c odoo.conf -d beast_test \
  -u beast_proc_core --test-enable --test-tags=+beast_proc \
  --stop-after-init --http-port=8070 --logfile=suite.log
grep -E "[0-9]+ failed, [0-9]+ error" suite.log      # expect: 0 failed, 0 error(s) of 528 tests
```

## 7. Run it interactively
```bash
venv/Scripts/python.exe odoo/odoo-bin -c odoo.conf -d beast_dev --logfile=server.log
# then open http://localhost:8069  (verify: curl returns 200 on /web/login)
```

## 8. Deploy rhythm (applying code changes to beast_dev)
1. Kill the running 8069 server.
   - Windows (Git Bash): `pid=$(netstat -ano | grep ":8069" | grep LISTENING | head -1 | awk '{print $NF}'); taskkill //PID $pid //F`
2. Upgrade the changed module(s) on `:8071`:
   `... -d beast_dev -u <module[,module]> --stop-after-init --http-port=8071 --logfile=upg.log`
3. Restart 8069 (background) and `curl` `http://localhost:8069/web/login` → `200`.

---

## Cross-platform notes
- The original machine is **Windows native, threaded mode** (`workers = 0`).
- On macOS/Linux: forward-slash paths in `odoo.conf`, use `venv/bin/python`,
  and install Odoo 14's own `requirements.txt` if `requirements-win310.txt`
  has Windows-specific pins. Everything else (commands, DBs, ports) is the same.
- Ports 8069/8070/8071 are a convention here, not a hard requirement — change
  them consistently if they clash locally.
