from django.test import TestCase, Client
from django.urls import reverse
from .models import BlockedIP

class SimpleIPTrackingTests(TestCase):
    def test_ip_status(self):
        c = Client()
        r = c.get(reverse('ip_status'))
        self.assertEqual(r.status_code, 200)
