import asyncio

import pytest

import yadacoin.verifier.credential_verifier as shared_verifier
from plugins.fileannouncement import credentials, relay

SHARED_SYMBOLS = (
    "ADULT_CLAIMS",
    "PresentationError",
    "badge_satisfies",
    "badges_include_over18",
    "canonical_issuer",
    "claim_matches",
    "credential_requirement",
    "credential_requirements",
    "credentials_satisfy",
    "is_adult_post",
    "issuer_id",
    "issuer_matches",
    "looks_like_username",
    "presentation_from_parts",
    "requirement_applies",
    "same_issuer",
    "verify_presentation",
)


@pytest.mark.parametrize("name", SHARED_SYMBOLS)
def test_credentials_reexports_shared_verifier_symbols(name):
    assert hasattr(shared_verifier, name)
    assert getattr(credentials, name) is getattr(shared_verifier, name)


def test_credentials_is_compatibility_shim_only():
    assert credentials is not shared_verifier
    assert credentials.__file__ != shared_verifier.__file__
    unexpected = [
        name
        for name in vars(credentials)
        if not name.startswith("__") and name not in SHARED_SYMBOLS
    ]
    assert unexpected == []


def test_handle_paid_media_resolves_shared_credential_verifier(monkeypatch):
    live = {
        "file_id": "file-1",
        "price": "5",
        "public_key_hash": "owner-key",
        "required_credentials": [{"claim": "ageOver18", "issuer": "alice"}],
    }

    async def fake_get_live(config, transaction_id):
        return live

    async def fake_payment(config, payment_id):
        return None

    async def fake_signatures(config, username):
        return ["issuer-sig"]

    monkeypatch.setattr(relay.store, "get_live_by_transaction_id", fake_get_live)
    monkeypatch.setattr(relay.purchase, "payment_by_id", fake_payment)
    monkeypatch.setattr(relay.store, "signatures_for_username", fake_signatures)

    def unused_compat(*args, **kwargs):
        raise AssertionError("compatibility credentials module was imported")

    monkeypatch.setattr(credentials, "looks_like_username", unused_compat)
    monkeypatch.setattr(credentials, "presentation_from_parts", unused_compat)
    monkeypatch.setattr(credentials, "verify_presentation", unused_compat)

    calls = {}
    vp_sentinel = object()

    def fake_presentation_from_parts(header, query):
        calls["header"] = header
        calls["query"] = query
        return vp_sentinel

    def fake_verify_presentation(vp, gates=None, issuer_names=None):
        calls["vp"] = vp
        calls["gates"] = gates
        calls["issuer_names"] = issuer_names
        raise shared_verifier.PresentationError("credential required")

    monkeypatch.setattr(
        shared_verifier,
        "presentation_from_parts",
        fake_presentation_from_parts,
    )
    monkeypatch.setattr(
        shared_verifier,
        "verify_presentation",
        fake_verify_presentation,
    )

    class FakeRPC:
        config = object()

        def __init__(self):
            self.written = []

        async def write_result(self, stream, method, result, request_id):
            self.written.append((stream, method, result, request_id))

    rpc = FakeRPC()
    stream = object()
    body = {
        "id": 7,
        "params": {
            "transaction_id": "txn-1",
            "payment_id": "payment-1",
            "vp": "vp-token",
        },
    }

    asyncio.run(relay.handle_paid_media(rpc, body, stream))

    assert calls["header"] == "vp-token"
    assert calls["query"] == ""
    assert calls["vp"] is vp_sentinel
    assert calls["gates"] == [{"claim": "ageOver18", "issuer": "alice"}]
    assert calls["issuer_names"] == {"issuer-sig": "alice"}
    assert rpc.written == [
        (
            stream,
            "paid_media_result",
            {"ok": False, "error": "credential required"},
            7,
        )
    ]
