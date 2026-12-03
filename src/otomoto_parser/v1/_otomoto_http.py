"""Outbound HTTP boundary for pages and API calls to Otomoto."""
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

_ALLOWED_AUTHORITIES = {"otomoto.pl", "www.otomoto.pl", "otomoto.pl:443", "www.otomoto.pl:443"}


def require_otomoto_url(url: str) -> None:
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc.lower() not in _ALLOWED_AUTHORITIES:
        raise ValueError("Use an HTTPS URL on otomoto.pl or www.otomoto.pl.")


class _OtomotoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, *redirect):
        message, headers, destination = redirect
        require_otomoto_url(destination)
        return super().redirect_request(req, fp, code, message, headers, destination)


def open_otomoto(request: Request, timeout: float):
    require_otomoto_url(request.full_url)
    return build_opener(_OtomotoRedirectHandler()).open(request, timeout=timeout)
