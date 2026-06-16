class PageViewMiddleware:
    SKIP_PREFIXES = ('/admin', '/static', '/media', '/i18n', '/favicon')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code == 200 and not any(request.path.startswith(p) for p in self.SKIP_PREFIXES):
            try:
                from .models import PageView
                PageView.objects.create(path=request.path)
            except Exception:
                pass
        return response
