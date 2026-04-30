"""
Run with:  python manage.py shell < scripts/seed_users.py

Creates a couple of demo accounts so the lab does not start empty.
"""
import django
from django.contrib.auth import get_user_model

User = get_user_model()

ACCOUNTS = [
    ('alice',   'alice@example.com',   'Alice123!StrongPass'),
    ('bob',     'bob@example.com',     'Bob123!StrongPass'),
    ('admin1',  'admin1@example.com',  'AdminPass2025!'),
    # The following user has a TRIVIAL password - used to demonstrate
    # weak-password policy in v1 (will be rejected automatically in v2)
    ('victim',  'victim@example.com',  'password'),
]

for username, email, password in ACCOUNTS:
    if User.objects.filter(username=username).exists():
        print(f'  - {username} already exists, skipping')
        continue
    u = User(username=username, email=email, role='USER')
    u.set_password(password)
    u.save()
    print(f'  + created user {username} / {password}')

print('Seed complete.')
