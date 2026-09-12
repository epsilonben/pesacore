#!/usr/bin/env python3
"""
Debug script to check router URLs
"""
import os
import sys
import django

# Add the src directory to Python path
sys.path.insert(0, '/app/src')

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.dev')
django.setup()

from accounts.views import UserSessionViewSet
from rest_framework.routers import DefaultRouter

# Create router and register ViewSet
router = DefaultRouter()
router.register(r'sessions', UserSessionViewSet, basename='usersession')

print("Router URLs:")
for pattern in router.urls:
    print(f"  {pattern.pattern} -> {pattern.name}")

print("\nViewSet actions:")
for action in UserSessionViewSet.get_extra_actions():
    print(f"  {action.__name__}")

print("\nupdate_activity method exists:", hasattr(UserSessionViewSet, 'update_activity'))
print("update_activity callable:", callable(getattr(UserSessionViewSet, 'update_activity', None)))
