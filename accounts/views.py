"""Authentication views.

Each view branches on settings.SECURITY_MODE to demonstrate v1 (vulnerable)
vs v2 (fixed) behavior. The vulnerabilities implemented here, all required
by the project spec:

  4.1  Weak password policy
  4.2  Insecure password storage  (UnsaltedMD5 vs Argon2)
  4.3  No rate-limiting / brute-force protection
  4.4  User enumeration via different error messages
  4.5  Insecure session/cookie flags
  4.6  Insecure password-reset tokens
"""

import time
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from .forms import get_register_form_class
from .models import User, PasswordResetToken
from .utils import (
    log_audit, get_client_ip, record_login_attempt,
    make_vulnerable_token, make_fixed_token, is_token_valid_fixed,
)


# ----------------------------------------------------------------------
# REGISTER
# ----------------------------------------------------------------------
@require_http_methods(['GET', 'POST'])
def register(request):
    FormCls = get_register_form_class()
    if request.method == 'POST':
        form = FormCls(request.POST)
        if form.is_valid():
            user = form.save()
            user.role = 'USER'
            user.save()
            log_audit(request, 'REGISTER', 'user', user.id,
                      extra=f'username={user.username}')
            messages.success(request, 'Account created. Please log in.')
            return redirect('login')
    else:
        form = FormCls()
    return render(request, 'accounts/register.html', {'form': form})


# ----------------------------------------------------------------------
# LOGIN  -- the most attack-relevant view
# ----------------------------------------------------------------------
@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.method == 'GET':
        return render(request, 'accounts/login.html')

    username = request.POST.get('username', '').strip()
    password = request.POST.get('password', '')
    ip = get_client_ip(request)

    if settings.SECURITY_MODE == 'fixed':
        # v2 -------------------------------------------------------------
        # 1. Uniform error message  (fixes 4.4 user enumeration)
        # 2. authenticate() goes through django-axes -> rate limit (fix 4.3)
        # 3. Argon2 verify is constant-ish time (fix for timing oracle)
        user = authenticate(request, username=username, password=password)
        if user is None:
            record_login_attempt(username, ip, success=False)
            log_audit(request, 'LOGIN_FAILED', 'auth', '',
                      extra=f'username={username}')
            # Generic error in BOTH cases (no-such-user and wrong-password)
            messages.error(request, 'Invalid credentials.')
            return render(request, 'accounts/login.html', status=401)

        auth_login(request, user)
        # Session hardening: rotate session id (Django does this by default
        # via login(), but we make it explicit for the report).
        request.session.cycle_key()
        record_login_attempt(username, ip, success=True)
        log_audit(request, 'LOGIN_SUCCESS', 'auth', user.id)
        return redirect('ticket_list')

    # v1 (vulnerable) ----------------------------------------------------
    # 4.4 user enumeration via different messages + non-uniform timing
    try:
        user_obj = User.objects.get(username=username)
    except User.DoesNotExist:
        record_login_attempt(username, ip, success=False)
        log_audit(request, 'LOGIN_FAILED', 'auth', '',
                  extra=f'reason=no_such_user username={username}')
        messages.error(request, 'User does not exist.')
        return render(request, 'accounts/login.html', status=401)

    # Deliberately introduce a timing difference - extra DB-ish work for
    # existing users so the response time differs from the no-such-user case
    time.sleep(0.05)

    # 4.3 No rate limiting at all -> brute force allowed
    user = authenticate(request, username=username, password=password)
    if user is None:
        record_login_attempt(username, ip, success=False)
        log_audit(request, 'LOGIN_FAILED', 'auth', user_obj.id,
                  extra=f'reason=wrong_password username={username}')
        messages.error(request, 'Wrong password.')
        return render(request, 'accounts/login.html', status=401)

    auth_login(request, user)
    record_login_attempt(username, ip, success=True)
    log_audit(request, 'LOGIN_SUCCESS', 'auth', user.id)
    return redirect('ticket_list')


# ----------------------------------------------------------------------
# LOGOUT
# ----------------------------------------------------------------------
@require_http_methods(['POST', 'GET'])
def logout_view(request):
    if request.user.is_authenticated:
        log_audit(request, 'LOGOUT', 'auth', request.user.id)
    auth_logout(request)
    messages.info(request, 'Logged out.')
    return redirect('login')


# ----------------------------------------------------------------------
# FORGOT PASSWORD
# ----------------------------------------------------------------------
@require_http_methods(['GET', 'POST'])
def forgot_password(request):
    if request.method == 'GET':
        return render(request, 'accounts/forgot_password.html')

    username_or_email = request.POST.get('identifier', '').strip()

    if settings.SECURITY_MODE == 'fixed':
        # v2: never confirm whether the account exists (anti-enum).
        try:
            user = User.objects.get(username=username_or_email)
        except User.DoesNotExist:
            try:
                user = User.objects.get(email=username_or_email)
            except User.DoesNotExist:
                user = None
        if user is not None:
            rt = make_fixed_token(user)
            link = request.build_absolute_uri(
                reverse('reset_password', args=[rt.token]))
            log_audit(request, 'PASSWORD_RESET_REQUESTED', 'user', user.id)
        else:
            link = None
            log_audit(request, 'PASSWORD_RESET_REQUESTED', 'user', '',
                      extra=f'unknown identifier={username_or_email}')
        # ALWAYS show the same message; in lab we still display the link
        # IF a user actually existed - in production it would be emailed.
        return render(request, 'accounts/forgot_password.html', {
            'message': 'If the account exists, an email was sent.',
            'lab_link': link,
        })

    # v1 vulnerable: confirm existence, give predictable token, no expiry
    try:
        user = User.objects.get(username=username_or_email)
    except User.DoesNotExist:
        messages.error(request, f'No such user: {username_or_email}')
        return render(request, 'accounts/forgot_password.html')

    rt = make_vulnerable_token(user)
    link = request.build_absolute_uri(
        reverse('reset_password', args=[rt.token]))
    log_audit(request, 'PASSWORD_RESET_REQUESTED', 'user', user.id)
    return render(request, 'accounts/forgot_password.html', {
        'message': f'Reset token for {user.username}: {rt.token}',
        'lab_link': link,
    })


@require_http_methods(['GET', 'POST'])
def reset_password(request, token):
    rt = PasswordResetToken.objects.filter(token=token).first()

    if settings.SECURITY_MODE == 'fixed':
        if rt is None or not is_token_valid_fixed(rt):
            messages.error(request, 'Invalid or expired token.')
            return redirect('forgot_password')
    else:
        # v1: token is reusable, never expires, only checked for existence
        if rt is None:
            messages.error(request, 'Invalid token.')
            return redirect('forgot_password')

    if request.method == 'POST':
        new_password = request.POST.get('password', '')
        if settings.SECURITY_MODE == 'fixed':
            from django.contrib.auth.password_validation import validate_password
            try:
                validate_password(new_password, user=rt.user)
            except Exception as exc:
                return render(request, 'accounts/reset_password.html', {
                    'token': token,
                    'errors': list(getattr(exc, 'messages', [str(exc)])),
                })
        rt.user.set_password(new_password)
        rt.user.save()
        log_audit(request, 'PASSWORD_RESET_DONE', 'user', rt.user.id)
        if settings.SECURITY_MODE == 'fixed':
            rt.used = True
            rt.save(update_fields=['used'])
            # Also invalidate any other tokens for this user
            PasswordResetToken.objects.filter(user=rt.user, used=False)\
                .exclude(id=rt.id).update(used=True)
        messages.success(request, 'Password reset.')
        return redirect('login')

    return render(request, 'accounts/reset_password.html', {'token': token})
