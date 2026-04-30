#!/bin/bash
# ============================================================
# Deskly / AuthX - one-shot setup script for Ubuntu 22.04 VM
# Run with:  bash setup.sh
# Author: Bantas Calin Andrei
# ============================================================

set -e  # exit on first error

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

step() { echo -e "\n${BLUE}==> $1${NC}"; }
ok()   { echo -e "${GREEN}    [OK] $1${NC}"; }
warn() { echo -e "${YELLOW}    [!] $1${NC}"; }

# Detect project directory (the dir where this script lives)
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

step "1/7  Updating apt and installing system packages"
sudo apt update
sudo apt install -y \
    git curl wget unzip \
    python3 python3-pip python3-venv python3-dev \
    postgresql postgresql-contrib libpq-dev \
    build-essential
ok "System packages installed"

step "2/7  Starting PostgreSQL service"
sudo systemctl start postgresql
sudo systemctl enable postgresql
ok "PostgreSQL service started"

step "3/7  Creating PostgreSQL database and user"
# Use IF NOT EXISTS-style logic so the script is idempotent
sudo -u postgres psql <<'SQL' 2>&1 | grep -v "already exists" || true
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_user WHERE usename = 'authx_user') THEN
    CREATE USER authx_user WITH PASSWORD 'authx_password';
  END IF;
END
$$;
SQL

if ! sudo -u postgres psql -lqt | cut -d \| -f 1 | grep -qw authx_db; then
    sudo -u postgres createdb -O authx_user authx_db
fi
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE authx_db TO authx_user;"
sudo -u postgres psql -c "ALTER USER authx_user CREATEDB;"
ok "Database 'authx_db' ready"

step "4/7  Creating Python virtual environment"
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --quiet --upgrade pip
ok "Virtualenv ready (.venv)"

step "5/7  Installing Python dependencies (Django, psycopg2, etc.)"
pip install --quiet -r requirements.txt
pip install --quiet requests   # used by attack scripts
ok "Python dependencies installed"

step "6/7  Setting up .env file"
if [ ! -f ".env" ]; then
    cp .env.example .env
fi
ok ".env created"

step "7/7  Running Django migrations and seeding demo users"
export SECURITY_MODE=vulnerable
python manage.py migrate
python manage.py shell < scripts/seed_users.py
ok "Database initialized, demo users created"

# ------------------------------------------------------------
echo
echo -e "${GREEN}========================================================${NC}"
echo -e "${GREEN}  SETUP COMPLETE${NC}"
echo -e "${GREEN}========================================================${NC}"
echo
echo "Next step:  start the development server with"
echo
echo "    source .venv/bin/activate"
echo "    export SECURITY_MODE=vulnerable"
echo "    python manage.py runserver 0.0.0.0:8000"
echo
echo "Then open  http://localhost:8000  in Firefox."
echo
echo "Demo accounts (created by seed):"
echo "    alice  / Alice123!StrongPass"
echo "    bob    / Bob123!StrongPass"
echo "    admin1 / AdminPass2025!"
echo "    victim / password           <-- the easy target for brute-force demo"
echo
