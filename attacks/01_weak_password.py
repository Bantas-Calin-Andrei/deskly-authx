#!/usr/bin/env python3
"""
ATAC 4.1 - Password Policy slab
================================

Demonstrează că în v1 (vulnerable) aplicația acceptă parole triviale
de 1 caracter, în timp ce în v2 (fixed) le respinge.

Folosire:
    python3 attacks/01_weak_password.py

Cerinte:
    pip install requests
"""
import requests
import sys
import re

BASE = 'http://localhost:8000'
TARGET = f'{BASE}/accounts/register/'

WEAK_PASSWORDS = ['1', 'a', '12', 'abc', 'pass']
USERS = ['weak1', 'weak2', 'weak3', 'weak4', 'weak5']


def get_csrf(session):
    r = session.get(TARGET)
    m = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', r.text)
    return m.group(1) if m else None


def try_register(username, password):
    s = requests.Session()
    csrf = get_csrf(s)
    data = {
        'csrfmiddlewaretoken': csrf,
        'username':  username,
        'email':     f'{username}@example.com',
        'password':  password,
        'password1': password,   # for the v2 (UserCreationForm) build
        'password2': password,
    }
    r = s.post(TARGET, data=data, headers={'Referer': TARGET}, allow_redirects=False)
    # If status is 302 -> account created; else look at form errors
    return r.status_code, r.text


def main():
    print('=' * 60)
    print('  ATTACK 4.1 - Weak Password Policy')
    print('=' * 60)
    accepted, rejected = [], []
    for u, p in zip(USERS, WEAK_PASSWORDS):
        code, body = try_register(u, p)
        if code in (302, 301):
            print(f'  [+] ACCEPTED: user={u!r:10s} password={p!r}')
            accepted.append((u, p))
        else:
            short = ''
            if 'too short' in body.lower(): short = '(too short)'
            elif 'too common' in body.lower(): short = '(too common)'
            print(f'  [-] REJECTED: user={u!r:10s} password={p!r} {short}')
            rejected.append((u, p))
    print()
    print(f'  Accepted: {len(accepted)} / Rejected: {len(rejected)}')
    if accepted:
        print('  >>> VULNERABILITY CONFIRMED: trivial passwords were accepted.')
        sys.exit(0)
    else:
        print('  >>> SECURE: all trivial passwords rejected.')


if __name__ == '__main__':
    main()
