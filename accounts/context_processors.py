from django.conf import settings


def security_mode(request):
    return {'SECURITY_MODE': settings.SECURITY_MODE}
