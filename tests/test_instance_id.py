"""The instance id comes from website.instance in data/website.yml."""

from __future__ import annotations

import pytest

import scripts.generate_landing  # noqa: F401  (puts scripts/ on the path)
from renderers import fair
from validators import validate_website


def write_website(tmp_path, monkeypatch, text):
    path = tmp_path / "website.yml"
    path.write_text(text, encoding="utf-8")
    monkeypatch.setattr(fair, "WEBSITE_FILE", path)


def test_instance_id_from_data_file(tmp_path, monkeypatch):
    write_website(tmp_path, monkeypatch, 'website:\n  instance: "202706"\n')
    assert fair.instance_id() == "202706"


@pytest.mark.parametrize("value", ['"2706"', '""', '"27-06"', '"v2027.06.1"', '"release-2706"'])
def test_instance_id_must_be_six_digits(tmp_path, monkeypatch, value):
    write_website(tmp_path, monkeypatch, f"website:\n  instance: {value}\n")
    assert fair.instance_id() == ""


def test_instance_id_ignores_the_git_ref(tmp_path, monkeypatch):
    write_website(tmp_path, monkeypatch, 'website:\n  instance: "202706"\n')
    monkeypatch.setenv("GITHUB_REF_NAME", "v2027.11.1")
    assert fair.instance_id() == "202706"


def test_instance_id_without_data_file(tmp_path, monkeypatch):
    monkeypatch.setattr(fair, "WEBSITE_FILE", tmp_path / "missing.yml")
    assert fair.instance_id() == ""


def test_repository_instance_is_valid():
    # "000000" in the template itself, the year and month in a training.
    assert len(fair.instance_id()) == 6


def test_validator_requires_instance():
    website = {
        "pages": {},
        "footer": {
            "repository": {
                "url": "https://github.com/organisation/repository"
            }
        },
    }
    with pytest.raises(ValueError, match="website.instance"):
        validate_website(dict(website))

    website["instance"] = "202706"
    validate_website(website)


def test_validator_rejects_invalid_month():
    website = {
        "pages": {},
        "instance": "202713",
        "footer": {
            "repository": {
                "url": "https://github.com/organisation/repository"
            }
        },
    }
    with pytest.raises(ValueError, match="YYYYMM"):
        validate_website(website)
