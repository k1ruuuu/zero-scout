import pytest

from zero_scout.static_review import review_python_files


def test_local_static_review_normalizes_only_metadata(tmp_path):
    pytest.importorskip("bandit")
    source = tmp_path / "sample.py"
    source.write_text("assert True\n", encoding="utf-8")
    result = review_python_files(tmp_path, ["sample.py"], authorization_ref="OWNED-FIXTURE")
    assert result["confirmed_findings"] == 0
    assert result["requires_human_review"]
    assert any(lead["rule_id"] == "B101" for lead in result["leads"])
    assert all(lead["path"] == "sample.py" for lead in result["leads"])
    assert all("code" not in lead for lead in result["leads"])


def test_local_review_rejects_outside_paths_and_missing_grant(tmp_path):
    with pytest.raises(ValueError, match="authorization"):
        review_python_files(tmp_path, ["file.py"], authorization_ref="")
    with pytest.raises(ValueError, match="relative Python"):
        review_python_files(tmp_path, ["../file.py"], authorization_ref="OWNED-FIXTURE")


def test_local_review_rejects_symlinks(tmp_path):
    source = tmp_path / "source.py"
    source.write_text("assert True\n")
    (tmp_path / "link.py").symlink_to(source)
    with pytest.raises(ValueError, match="symlink"):
        review_python_files(tmp_path, ["link.py"], authorization_ref="OWNED-FIXTURE")
