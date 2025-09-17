from django.core.exceptions import PermissionDenied
from functools import wraps

def student_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_student():
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return _wrapped

def teacher_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_teacher():
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return _wrapped
