import logging
import secrets
from django.utils import timezone
from datetime import timedelta
from .models import AuditLog, LoginAttempt, PasswordResetToken


audit_logger = logging.getLogger('authx.audit')


def get_client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def log_audit(request, action, resource='', resource_id='', extra=''):
    """Persist an audit event to DB AND to audit.log file."""
    user = request.user if getattr(request, 'user', None) and \
        request.user.is_authenticated else None
    ip = get_client_ip(request)
    entry = AuditLog.objects.create(
        user=user, action=action, resource=resource,
        resource_id=str(resource_id), ip_address=ip, extra=extra,
    )
    audit_logger.info(
        'user=%s action=%s resource=%s id=%s ip=%s extra=%s',
        user.username if user else 'anonymous',
        action, resource, resource_id, ip, extra,
    )
    return entry


def record_login_attempt(username, ip, success):
    LoginAttempt.objects.create(username=username, ip_address=ip, success=success)


# ---- Password reset tokens ----

def make_vulnerable_token(user):
    """v1: predictable, short, never expires, reusable."""
    # Deliberately weak: 4-digit numeric token tied to user id
    base = (user.id * 1234) % 10000
    token_str = f'{base:04d}'
    return PasswordResetToken.objects.create(
        user=user, token=token_str,
        expires_at=None, used=False,
    )


def make_fixed_token(user):
    """v2: 256-bit random, 15-min TTL, single-use."""
    # Invalidate all existing tokens for this user (including stale v1 tokens)
    PasswordResetToken.objects.filter(user=user, used=False).update(used=True)
    token_str = secrets.token_urlsafe(32)  # 256 bits of entropy
    return PasswordResetToken.objects.create(
        user=user, token=token_str,
        expires_at=timezone.now() + timedelta(minutes=15),
        used=False,
    )


def is_token_valid_fixed(rt: PasswordResetToken) -> bool:
    if rt.used:
        return False
    if rt.expires_at is None:  # v1 tokens have no expiry — reject in fixed mode
        return False
    if timezone.now() > rt.expires_at:
        return False
    return True
