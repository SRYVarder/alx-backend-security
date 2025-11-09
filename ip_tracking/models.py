from django.db import models

class RequestLog(models.Model):
    ip_address = models.CharField(max_length=45, db_index=True)
    path = models.CharField(max_length=500)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.ip_address} - {self.path} @ {self.timestamp}"

class BlockedIP(models.Model):
    ip_address = models.CharField(max_length=45, unique=True, db_index=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ip_address

class SuspiciousIP(models.Model):
    ip_address = models.CharField(max_length=45, db_index=True)
    reason = models.CharField(max_length=500)
    flagged_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ip_address} ({self.reason})"
