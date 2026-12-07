from helpers import run_cli


def test_validate_exits_zero():
    result = run_cli("validate")
    assert result.returncode == 0, result.stderr


def test_list_includes_core_and_phases():
    result = run_cli("list")
    assert result.returncode == 0
    assert "zs.core" in result.stdout
    assert "P11" in result.stdout


def test_info_resolves_a_canonical_id():
    result = run_cli("info", "zs.core")
    assert result.returncode == 0
    assert "skills/zero-scout/SKILL.md" in result.stdout


def test_info_rejects_unknown_id():
    result = run_cli("info", "zs.does.not.exist")
    assert result.returncode == 1
