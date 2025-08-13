# exams/permissions.py
from rest_framework.permissions import BasePermission, IsAdminUser
from django.conf import settings

class AdminOrAPIKeyPermission(BasePermission):
    """
    Allows access if user is admin (staff) OR request has a valid X-API-KEY header.
    Use this on admin endpoints (create/update/delete exams).
    """
    def has_permission(self, request, view):
        # Admin user
        if IsAdminUser().has_permission(request, view):
            return True
        # API key header
        api_key = request.headers.get("X-API-KEY")
        return bool(api_key and settings.ADMIN_API_KEY and api_key == settings.ADMIN_API_KEY)
