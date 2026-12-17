from plugins.fileannouncement import store


def _txn(credential):
    return {
        "id": "credential-txn-1",
        "time": 1700000000,
        "relationship": {"credential": credential},
    }


def test_public_credential_recovers_issuer_from_did_vc_issuer():
    vc = {
        "type": ["VerifiableCredential"],
        "issuer": "did:yadacoin:issuer-sig",
    }
    txn = _txn(
        {
            "subject_username_signature": "subject-sig",
            "claim": "ageOver18",
            "expires": 1900000000,
            "vc": vc,
        }
    )
    names = {"issuer-sig": "alice", "subject-sig": "bob"}

    row = store._public_credential(txn, "chain", 0, names)

    assert row["issuer_username_signature"] == "issuer-sig"
    assert row["issuer_username"] == "alice"
    assert row["subject_username_signature"] == "subject-sig"
    assert row["subject_username"] == "bob"
    assert row["transaction_id"] == "credential-txn-1"
    assert row["claim"] == "ageOver18"
    assert row["expires"] == 1900000000
    assert row["source"] == "chain"
    assert row["time"] == 1700000000
    assert row["proof_valid"] is None
    assert row["vc"] is vc


def test_public_credential_preserves_explicit_issuer_signature():
    txn = _txn(
        {
            "subject_username_signature": "subject-sig",
            "issuer_username_signature": " explicit-sig ",
            "claim": "ageOver18",
            "expires": 1900000000,
            "vc": {"issuer": "did:yadacoin:from-vc-sig"},
        }
    )
    names = {"explicit-sig": "alice", "from-vc-sig": "mallory"}

    row = store._public_credential(txn, "mempool", 1700000001, names)

    assert row["issuer_username_signature"] == "explicit-sig"
    assert row["issuer_username"] == "alice"
    assert row["source"] == "mempool"
    assert row["time"] == 1700000000


def test_public_credential_without_issuer_uses_empty_signature():
    txn = _txn(
        {
            "subject_username_signature": "subject-sig",
            "claim": "ageOver18",
            "expires": 1900000000,
            "vc": {"issuer": "not-a-did"},
        }
    )

    row = store._public_credential(txn, "chain", 0, {})

    assert row["issuer_username_signature"] == ""
    assert row["issuer_username"] == ""
