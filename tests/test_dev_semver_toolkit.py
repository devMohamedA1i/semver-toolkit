from dev_semver_toolkit import bump, compare_versions, max_satisfying, parse_version, satisfies
from dev_semver_toolkit.cli import main


def test_prerelease_ordering():
    assert compare_versions("1.0.0-alpha", "1.0.0-alpha.1") < 0
    assert compare_versions("1.0.0-alpha.1", "1.0.0-alpha.beta") < 0
    assert compare_versions("1.0.0-alpha.beta", "1.0.0-beta") < 0
    assert compare_versions("1.0.0-beta", "1.0.0") < 0
    assert compare_versions("1.0.0", "2.0.0") < 0
    assert str(parse_version("v1.2.3-rc.1+build")) == "1.2.3-rc.1+build"


def test_ranges():
    assert satisfies("1.9.0", "^1.2.3")
    assert not satisfies("2.0.0", "^1.2.3")
    assert satisfies("0.2.9", "^0.2.3")
    assert not satisfies("0.3.0", "^0.2.3")
    assert satisfies("1.2.9", "~1.2.3")
    assert not satisfies("1.3.0", "~1.2.3")
    assert satisfies("1.5.0", ">=1.0.0 <2.0.0")
    assert satisfies("3.0.0", "^1.0.0 || ^3.0.0")
    assert max_satisfying(["1.0.0", "1.9.0", "2.0.0"], "^1.0.0") == "1.9.0"


def test_bump():
    assert bump("1.2.3", "major") == "2.0.0"
    assert bump("1.2.3", "minor") == "1.3.0"
    assert bump("1.2.3-rc.1", "patch") == "1.2.4"


def test_cli(capsys):
    assert main(["check", "1.9.0", "^1.2.3", "--json"]) == 0
    assert main(["check", "2.0.0", "^1.2.3"]) == 1
    assert main(["bump", "1.2.3", "--kind", "minor"]) == 0
    assert "1.3.0" in capsys.readouterr().out
