from zero_scout.validate import read_text


def test_mobile_finding_does_not_require_server_boundary():
    text = read_text("references/vuln/MOBILE.md")
    assert "A server-side boundary is not required" in text


def test_nonce_uniqueness_is_not_always_randomness():
    text = read_text("references/vuln/CRYPTOGRAPHY.md")
    assert "uniqueness" in text.lower() or "unique per encryption" in text.lower()


def test_signature_alone_does_not_clear_deserialization():
    text = read_text("references/vuln/DESERIALIZATION.md")
    assert "signature alone does not remove deserialization risk" in text


def test_mutable_ci_reference_remains_a_lead():
    text = read_text("references/vuln/SUPPLY-CHAIN.md")
    assert "reviewed mutable tag is still a lead" in text


def test_callback_absence_does_not_kill_ssrf():
    text = read_text("references/vuln/WEB.md")
    assert "does not kill the hypothesis" in text


def test_idempotency_key_presence_is_not_proof():
    text = read_text("references/vuln/RACE-CONDITIONS.md")
    assert "atomicity and scope still unverified" in text


def test_unknown_patch_status_is_insufficient_evidence():
    text = read_text("references/research/NDAY-ZERODAY.md")
    assert "mark insufficient evidence, do not kill" in text


def test_callback_does_not_prove_metadata_access():
    text = read_text("references/vuln/CLOUD-INFRA.md")
    assert "proves egress, not internal metadata access" in text


def test_web_separates_cors_host_header_and_cache():
    text = read_text("references/vuln/WEB.md")
    for row in ("CORS misconfiguration", "Host-header handling", "Cache isolation"):
        assert row in text
