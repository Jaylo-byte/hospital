from django.shortcuts import redirect
from django.http import HttpResponseForbidden
from functools import wraps

def allowed_roles(roles=[]):
    """
    Restrict view access to specific user roles.
    Usage:
        @allowed_roles(['admin', 'doctor'])
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper_func(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:login')

            if request.user.role in roles or request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            else:
                return HttpResponseForbidden("Access Denied: You don't have permission to view this page.")
        return wrapper_func
    return decorator
