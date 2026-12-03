from urllib.request import Request

import pytest
from pydantic import ValidationError

from otomoto_parser.v1 import _otomoto_http as http
from otomoto_parser.v2._app_models import CreateRequestPayload


@pytest.mark.parametrize("url", ["https://example.invalid/", "http://www.otomoto.pl/", "https://otomoto.pl:8443/"])
def test_origin_policy_rejects_addresses_outside_contract(url):
    with pytest.raises(ValidationError, match="Use an HTTPS URL"):
        CreateRequestPayload(url=url)
    with pytest.raises(ValueError, match="Use an HTTPS URL"):
        http.require_otomoto_url(url)


def test_allowed_url_reaches_transport(monkeypatch):
    address = "https://www.otomoto.pl:443/osobowe"
    assert CreateRequestPayload(url=address).url.host == "www.otomoto.pl"

    class FakeOpener:
        def open(self, request, timeout):
            assert request.full_url == address
            assert timeout == 12
            return "response"

    def fake_build_opener(handler):
        assert isinstance(handler, http._OtomotoRedirectHandler)
        return FakeOpener()

    monkeypatch.setattr(http, "build_opener", fake_build_opener)
    assert http.open_otomoto(Request(address), timeout=12) == "response"


def test_redirect_policy_preserves_allowed_origin_only():
    handler = http._OtomotoRedirectHandler()
    start = Request("https://otomoto.pl/osobowe")
    allowed = "https://www.otomoto.pl/osobowe"
    assert handler.redirect_request(start, None, 301, "Moved", {}, allowed).full_url == allowed
    with pytest.raises(ValueError, match="Use an HTTPS URL"):
        handler.redirect_request(start, None, 301, "Moved", {}, "https://example.invalid/")
