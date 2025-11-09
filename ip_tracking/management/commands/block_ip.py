from django.core.management.base import BaseCommand, CommandError
from ip_tracking.models import BlockedIP
from django.core.cache import cache
from ip_tracking.middleware import BLOCKED_CACHE_KEY

class Command(BaseCommand):
    help = 'Add an IP to the BlockedIP list'

    def add_arguments(self, parser):
        parser.add_argument('ip', type=str, help='IP address to block')

    def handle(self, *args, **options):
        ip = options['ip']
        obj, created = BlockedIP.objects.get_or_create(ip_address=ip)
        if created:
            # Clear cache to pick up new blocked IP quickly
            cache.delete(BLOCKED_CACHE_KEY)
            self.stdout.write(self.style.SUCCESS(f'Blocked IP: {ip}'))
        else:
            self.stdout.write(self.style.WARNING(f'IP already blocked: {ip}'))
