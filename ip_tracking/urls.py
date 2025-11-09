from django.urls import path
from . import views

urlpatterns = [
    path('ip-status/', views.ip_status, name='ip_status'),
]
