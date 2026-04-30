# Quickstart cheatsheet — copy-paste din terminal

## A. Primă rulare în VM (o singură dată)

```bash
# === Sistem ===
sudo apt update
sudo apt install -y git python3 python3-pip python3-venv \
                    postgresql postgresql-contrib curl

# === Cod (presupunând că ai zip-ul în Downloads) ===
cd ~
unzip ~/Downloads/deskly-authx.zip -d ~/
cd ~/deskly-authx

# === Venv + dependențe Python ===
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# === PostgreSQL ===
sudo -u postgres psql <<'SQL'
CREATE USER authx_user WITH PASSWORD 'authx_password';
CREATE DATABASE authx_db OWNER authx_user;
GRANT ALL PRIVILEGES ON DATABASE authx_db TO authx_user;
ALTER USER authx_user CREATEDB;
SQL

# === Env ===
cp .env.example .env

# === Migrate + seed în mod vulnerable ===
export SECURITY_MODE=vulnerable
python manage.py migrate
python manage.py shell < scripts/seed_users.py

# === Start aplicație ===
python manage.py runserver 0.0.0.0:8000
```

## B. În alt terminal — rulează atacurile

```bash
cd ~/deskly-authx
source .venv/bin/activate
pip install requests

# Pe rând (cu pauze pentru capturi):
python3 attacks/01_weak_password.py
bash    attacks/02_inspect_password_storage.sh
python3 attacks/03_brute_force.py victim
python3 attacks/04_user_enumeration.py
bash    attacks/05_session_inspection.sh

# Pentru atacul 6, întâi declanșezi un reset prin UI:
#   1. în browser: /accounts/forgot-password/
#   2. introduci 'victim' și apeși Send -> apare token în pagină
# apoi rulezi:
python3 attacks/06_password_reset.py 4

# Sau toate o dată:
bash attacks/run_all.sh
```

## C. Comutare la modul fixed

```bash
# Oprește serverul (Ctrl+C în terminalul A), apoi:
cd ~/deskly-authx
source .venv/bin/activate
export SECURITY_MODE=fixed
python manage.py migrate          # creează tabelele django-axes
python manage.py shell < scripts/seed_users.py   # rehash cu argon2
python manage.py runserver 0.0.0.0:8000
```

Apoi rulează **din nou** toate atacurile din pasul B în alt terminal.
Toate ar trebui să eșueze / să fie blocate.

## D. Inspectare audit log

```bash
# Fișier text:
tail -n 50 ~/deskly-authx/audit.log

# Bază de date:
PGPASSWORD=authx_password psql -h localhost -U authx_user -d authx_db \
  -c "SELECT id, timestamp, action, resource, ip_address FROM accounts_auditlog ORDER BY id DESC LIMIT 20;"
```

## E. Setup git pentru cele două branch-uri

```bash
cd ~/deskly-authx
git init
git config user.name "Bantas Calin Andrei"
git config user.email "calinbantas@example.com"

git add .
git commit -m "Initial scaffold of Deskly/AuthX project"

# Branch v1 (vulnerable)
git checkout -b vulnerable
echo "SECURITY_MODE=vulnerable" > .security_mode
git add .security_mode && git commit -m "v1 - vulnerable build (default mode)"

# Branch v2 (fixed)
git checkout main 2>/dev/null || git checkout master
git checkout -b fixed
echo "SECURITY_MODE=fixed" > .security_mode
git add .security_mode && git commit -m "v2 - fixed build (hardened)"

# Verifică:
git branch
git log --oneline --all --graph
```

## F. Dezactivare lockout (dacă te-ai blocat singur în v2)

```bash
python manage.py axes_reset
```
