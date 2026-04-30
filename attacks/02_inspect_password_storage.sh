#!/bin/bash
# ===================================================================
# ATAC 4.2 - Stocare nesigura a parolelor
# ===================================================================
# Demonstreaza ca in v1 parolele sunt hashuite cu UnsaltedMD5 (rupt
# de mult, recuperabil aproape instant cu rainbow tables) iar in v2
# sunt hashuite cu Argon2 (rezistent la GPU/ASIC).
#
# Folosire:
#   bash attacks/02_inspect_password_storage.sh
# ===================================================================

set -e

DB_NAME="${DB_NAME:-authx_db}"
DB_USER="${DB_USER:-authx_user}"

echo "============================================================"
echo "  ATTACK 4.2 - Insecure password storage"
echo "============================================================"
echo "  Date / time: $(date)"
echo "  Hostname   : $(hostname)"
echo "  User       : $(whoami)"
echo
echo "  Dumping password hashes from PostgreSQL..."
echo

PGPASSWORD="${DB_PASSWORD:-authx_password}" psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c \
"SELECT username, role, password FROM accounts_user WHERE is_superuser = false ORDER BY id;"

echo
echo "  Interpretation:"
echo "  -- v1 (vulnerable): hash starts with 'unsalted_md5\$' or is a"
echo "     32-char hex string -> trivially crackable with hashcat -m 0"
echo "  -- v2 (fixed): hash starts with 'argon2\$argon2id...' -> resistant"
echo
echo "  Quick crack demo (only the v1 MD5 case):"
echo "  Take any md5 hash above and:"
echo "      echo -n 'password' | md5sum"
echo "  -> if it matches, the password is recovered instantly."
