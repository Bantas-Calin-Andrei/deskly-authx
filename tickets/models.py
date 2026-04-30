from django.db import models
from django.conf import settings


class Ticket(models.Model):
    SEVERITY_CHOICES = [('LOW', 'Low'), ('MED', 'Medium'), ('HIGH', 'High')]
    STATUS_CHOICES   = [('OPEN', 'Open'),
                        ('IN_PROGRESS', 'In progress'),
                        ('RESOLVED', 'Resolved')]

    title       = models.CharField(max_length=200)
    description = models.TextField()
    severity    = models.CharField(max_length=4, choices=SEVERITY_CHOICES,
                                   default='LOW')
    status      = models.CharField(max_length=15, choices=STATUS_CHOICES,
                                   default='OPEN')
    owner       = models.ForeignKey(settings.AUTH_USER_MODEL,
                                    on_delete=models.CASCADE,
                                    related_name='tickets')
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'#{self.id} {self.title} ({self.status})'
