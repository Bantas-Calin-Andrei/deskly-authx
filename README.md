# Deskly / AuthX — Break the Login lab project

> Author: **Bantas Calin Andrei** — Universitatea din București
> Curs: Dezvoltarea Aplicațiilor Software Securizate
> Conf. Univ. Dr. Marius Iulian Mihăilescu

A small Django + PostgreSQL application built **deliberately insecure**
in `vulnerable` mode and **hardened** in `fixed` mode. The repo lets you
demonstrate six classic authentication vulnerabilities and verify the
fixes:

| #   | Vulnerability                          | v1 (vulnerable)          | v2 (fixed)                       |
|-----|----------------------------------------|--------------------------|----------------------------------|
| 4.1 | Weak password policy                   | accepts `1`              | min 12 chars + complexity        |
| 4.2 | Insecure password storage              | `UnsaltedMD5`            | `Argon2`                         |
| 4.3 | No rate limiting / brute force         | unlimited tries          | django-axes locks after 5        |
| 4.4 | User enumeration                       | distinct error messages  | uniform "Invalid credentials"    |
| 4.5 | Insecure cookies / sessions            | no HttpOnly / 30-day TTL | HttpOnly + SameSite + 30-min TTL |
| 4.6 | Predictable / reusable reset tokens    | 4-digit derived from id  | 256-bit random + 15-min TTL      |

---

## 1. Requirements

- Ubuntu 22.04 LTS in a **VirtualBox VM**
- Hostname: `deskly-vm`
- Username: `calinbantas` (these two are required by the project barem)

---

## 2. One-time setup inside the VM

```bash
# system packages
sudo apt update
sudo apt install -y git python3 python3-pip python3-venv \
                    postgresql postgresql-contrib curl

# clone the repo (or copy the zip)
git clone <repo-url> ~/deskly-authx     # OR upload zip and unzip it
cd ~/deskly-authx

# python virtualenv
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Configure PostgreSQL

```bash
sudo -u postgres psql <<'SQL'
CREATE USER authx_user WITH PASSWORD 'authx_password';
CREATE DATABASE authx_db OWNER authx_user;
GRANT ALL PRIVILEGES ON DATABASE authx_db TO authx_user;
ALTER USER authx_user CREATEDB;            -- needed for tests
SQL
```

### Environment variables

```bash
cp .env.example .env
# .env defaults are already fine for local lab use
```

---

## 3. Run mode A — **vulnerable** (v1)

```bash
export SECURITY_MODE=vulnerable
python manage.py migrate
python manage.py shell < scripts/seed_users.py
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver 0.0.0.0:8000
```

Open <http://localhost:8000/accounts/login/>. The top-right banner
should read **MODE: VULNERABLE** in red.

---

## 4. Run mode B — **fixed** (v2)

```bash
# Stop the running server first (Ctrl+C), then:
export SECURITY_MODE=fixed
python manage.py migrate                         # creates axes tables
python manage.py runserver 0.0.0.0:8000
```

Banner should read **MODE: FIXED** in green.

> NOTE: When switching from `vulnerable` to `fixed`, the **already-stored
> MD5 password hashes will not log in anymore** under the Argon2 hasher.
> Either re-create users (`scripts/seed_users.py`) or use the password-
> reset flow on the v2 build to set new strong passwords.

---

## 5. Running the attacks

All attacks live in `attacks/` and target `http://localhost:8000`.

```bash
# Inside venv, while the app is running, in another terminal:
pip install requests

# Run each attack one by one:
python3 attacks/01_weak_password.py
bash    attacks/02_inspect_password_storage.sh
python3 attacks/03_brute_force.py victim
python3 attacks/04_user_enumeration.py
bash    attacks/05_session_inspection.sh
python3 attacks/06_password_reset.py 4

# Or all at once and save output:
bash attacks/run_all.sh
```

Run them **once with `SECURITY_MODE=vulnerable`** to capture the PoC,
then **again with `SECURITY_MODE=fixed`** to capture the re-test.

---

## 6. Branch / commit strategy required by the barem

```bash
cd ~/deskly-authx
git init
git add . && git commit -m "Initial scaffold"

git checkout -b vulnerable
# (the code in this branch already runs in vulnerable mode by default)
git commit --allow-empty -m "v1 - vulnerable build"

git checkout -b fixed
# Edit code so SECURITY_MODE defaults to 'fixed', or document the env var
git commit -am "v2 - fixed build"
```

Both branches share the same code base; the difference is controlled
by the `SECURITY_MODE` env var. This satisfies the barem requirement
for "two clear branches / commits" while keeping the repo small.

---

## 7. Audit log

Each request that is interesting from a security standpoint is logged
**both** in PostgreSQL (`accounts_auditlog` table) and in `audit.log`
(plain text file at the project root). To view it during the demo:

```bash
tail -f audit.log
# or:
psql -h localhost -U authx_user -d authx_db \
     -c "SELECT timestamp, action, resource, ip_address FROM accounts_auditlog ORDER BY id DESC LIMIT 20;"
```

---

## 8. Where to take screenshots (the barem is strict about this)

Every screenshot must show:
- the terminal **prompt** with `calinbantas@deskly-vm`
- system **date / time**
- full **command** and full **output**
- VirtualBox window title (so the VM is identifiable)

Recommended capture order — see `docs/screenshots_checklist.md`.
