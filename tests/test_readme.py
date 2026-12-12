from zero_scout.validate import read_text


def test_readme_links_both_repository_licenses():
    readme = read_text("README.md")

    assert "[MIT](LICENSE)" in readme
    assert "[CC BY-NC 4.0](LICENSE-CONTENT)" in readme
    assert read_text("LICENSE").startswith("MIT License\n")
    assert read_text("LICENSE-CONTENT").startswith("Attribution-NonCommercial 4.0 International\n")
