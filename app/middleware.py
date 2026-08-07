from django.shortcuts import redirect
from django.contrib.auth import logout
import re

class AdminAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

        # All admin URL patterns that must be ignored
        self.admin_safe_patterns = [
            r"^/admin/login/?$",
            r"^/admin/logout/?$",
            r"^/admin/password_reset/?$",
            r"^/admin/jsi18n/?$",
            r"^/admin/static/.*$",       # important for CSS & JS
        ]

    def _is_admin_safe(self, path):
        return any(re.match(pattern, path) for pattern in self.admin_safe_patterns)

    def __call__(self, request):

        # 🛑 Do NOT touch admin login or static/admin requests
        if self._is_admin_safe(request.path):
            return self.get_response(request)

        # 🛑 Block users (non-staff) if they try to open admin pages
        if request.path.startswith("/admin/"):
            if request.user.is_authenticated and not request.user.is_staff:
                logout(request)
                return redirect("/admin/login/")

        return self.get_response(request)
