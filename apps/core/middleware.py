"""Geographic subdomain routing middleware for iyou_life.

Parses the request host right-to-left against LIFE_BASE_DOMAIN to extract
the geographic scope.  For example:
  `dkc.il.us.life.iyou.me` -> `dkc.il.us`
  `life.iyou.me`           -> None (global)
"""
from django.conf import settings


class GeographicRoutingMiddleware:
    """Extract geographic scope from subdomain and attach to request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host().split(":")[0]  # strip port
        base_domain = getattr(settings, "LIFE_BASE_DOMAIN", "life.iyou.me")

        if host == base_domain or host == "localhost" or host == "127.0.0.1":
            request.geographic_scope = None
        elif host.endswith("." + base_domain):
            prefix = host[: -(len(base_domain) + 1)]
            request.geographic_scope = prefix
        else:
            request.geographic_scope = None

        response = self.get_response(request)
        return response
