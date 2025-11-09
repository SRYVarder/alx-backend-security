from django.core.management.base import BaseCommand
from ip_tracking.models import BlockedIP
from django.core.cache import cache
from ip_tracking.middleware import BLOCKED_CACHE_KEY

class Command(BaseCommand):
    help = 'Remove an IP from the BlockedIP list'

    def add_arguments(self, parser):
        parser.add_argument('ip', type=str, help='IP address to unblock')

    def handle(self, *args, **options):
        ip = options['ip']
        deleted, _ = BlockedIP.objects.filter(ip_address=ip).delete()
        cache.delete(BLOCKED_CACHE_KEY)
        if deleted:
            self.stdout.write(self.style.SUCCESS(f'Unblocked IP: {ip}'))
        else:
            self.stdout.write(self.style.WARNING(f'IP not found: {ip}'))
