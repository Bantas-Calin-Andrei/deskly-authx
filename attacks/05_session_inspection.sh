#!/bin/bash
# ===================================================================
# ATAC 4.5 - Gestionare nesigura a sesiunilor
# ===================================================================
# Loghin si inspecteaza cookie-ul de sesiune cu curl pentru a vedea
# atributele HttpOnly / Secure / SameSite si durata de viata.
# ===================================================================

set -e

BASE="${BASE:-http://localhost:8000}"

echo "============================================================"
echo "  ATTACK 4.5 - Insecure session/cookie flags"
echo "============================================================"
echo "  Hostname : $(hostname)"
echo "  User     : $(whoami)"
echo "  Date     : $(date)"
echo "  Target   : $BASE"
echo

# 1. Get CSRF token
CSRF=$(curl -s -c /tmp/jar.txt "$BASE/accounts/login/" \
    | grep -oP 'name="csrfmiddlewaretoken" value="\K[^"]+' | head -1)

echo "  CSRF token obtained: ${CSRF:0:30}..."
echo

# 2. Submit login (using seeded user 'victim' / 'password' for v1)
echo "  Logging in as 'victim' / 'password' ..."
curl -s -i -b /tmp/jar.txt -c /tmp/jar.txt \
     -e "$BASE/accounts/login/" \
     -d "csrfmiddlewaretoken=$CSRF&username=victim&password=password" \
     "$BASE/accounts/login/" > /tmp/login_response.txt

echo
echo "  --- Set-Cookie headers returned ---"
grep -i 'set-cookie' /tmp/login_response.txt || echo "  (no Set-Cookie headers found)"
echo
echo "  --- Cookie jar content ---"
cat /tmp/jar.txt
echo
echo "  Interpretation:"
echo "  -- v1 (vulnerable): NO 'HttpOnly' / 'Secure' / 'SameSite' flags"
echo "     -> XSS can steal sessionid via document.cookie"
echo "  -- v2 (fixed): cookies have HttpOnly + SameSite=Lax + 30-min lifetime"
