from zero_scout.validate import read_text


def test_docs_no_longer_claim_an_empty_license():
    readme = read_text("README.md")
    assert "currently empty" not in readme
    assert "No license file is included" in readme
