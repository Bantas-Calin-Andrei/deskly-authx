from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Custom user model required by the project spec.

    Roles per the requirements:  USER (default), ANALYST, MANAGER.
    The 'locked' field exists so the brute-force lab can mark accounts
    as blocked even when running the v1 (vulnerable) build that does
    NOT use django-axes.
    """
    ROLE_CHOICES = [
        ('USER',     'User'),
        ('ANALYST',  'Analyst'),
        ('MANAGER',  'Manager'),
    ]
    role   = models.CharField(max_length=10, choices=ROLE_CHOICES, default='USER')
    locked = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.username} ({self.role})'


class PasswordResetToken(models.Model):
    """Token used by the 'forgot password' flow.

    In v1 (vulnerable) we generate a tiny predictable token and never
    expire / invalidate it. In v2 (fixed) we generate a 32-byte
    cryptographically-random token, set an expiration, and mark it as
    used after a successful reset.
    """
    user        = models.ForeignKey(User, on_delete=models.CASCADE)
    token       = models.CharField(max_length=128, unique=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    expires_at  = models.DateTimeField(null=True, blank=True)
    used        = models.BooleanField(default=False)

    def __str__(self):
        return f'reset-token user={self.user.username} used={self.used}'


class LoginAttempt(models.Model):
    """Tracks every login attempt - used by both modes.

    In v1 we just log them but never act on the count.
    In v2 django-axes ALSO tracks attempts and locks the account, but
    we keep this model so the audit trail is preserved across both modes.
    """
    username    = models.CharField(max_length=150)
    ip_address  = models.GenericIPAddressField(null=True, blank=True)
    success     = models.BooleanField(default=False)
    timestamp   = models.DateTimeField(auto_now_add=True)


class AuditLog(models.Model):
    """Trasabilitate completă - cerință 'Audit & logging' din barem."""
    user        = models.ForeignKey(User, on_delete=models.SET_NULL,
                                    null=True, blank=True)
    action      = models.CharField(max_length=50)
    resource    = models.CharField(max_length=50, blank=True)
    resource_id = models.CharField(max_length=50, blank=True)
    ip_address  = models.GenericIPAddressField(null=True, blank=True)
    timestamp   = models.DateTimeField(auto_now_add=True)
    extra       = models.TextField(blank=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        who = self.user.username if self.user else 'anon'
        return f'[{self.timestamp:%Y-%m-%d %H:%M:%S}] {who} {self.action}'
