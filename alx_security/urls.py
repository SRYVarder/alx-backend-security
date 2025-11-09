from django.contrib import admin
from django.urls import path, include
from ip_tracking import views as ip_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', ip_views.login_view, name='login'),
    path('', include('ip_tracking.urls')),
]
