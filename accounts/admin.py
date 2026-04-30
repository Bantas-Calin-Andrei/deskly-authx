from django.contrib import admin
from .models import User, AuditLog, LoginAttempt, PasswordResetToken


admin.site.register(User)
admin.site.register(AuditLog)
admin.site.register(LoginAttempt)
admin.site.register(PasswordResetToken)
