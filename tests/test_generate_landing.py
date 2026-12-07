from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

import scripts.generate_landing as gl


def instance_website(**registration) -> dict:
    return {
        "instance": "202706",
        "registration": {
            "enabled": True,
            "opening_date": "2027-01-01",
            "closing_date": "2027-05-31",
            "url": "https://example.org/register?course=sci&session=2",
            **registration,
        },
    }


def test_load_yaml_dict_rejects_non_mapping(tmp_path: Path) -> None:
    bad = tmp_path / "bad.yml"
    bad.write_text("- not-a-mapping\n", encoding="utf-8")
    with pytest.raises(gl.ValidationError) as exc:
        gl.load_yaml_dict(bad)
    assert "top-level mapping" in str(exc.value)


def test_validate_labels_rejects_unknown_keys() -> None:
    with pytest.raises(gl.ValidationError) as exc:
        gl.validate_labels({"hero_view_current_lable": "Broken typo"})
    assert "unknown key(s)" in str(exc.value)


def test_load_yaml_dict_explains_layout_mistakes(tmp_path: Path) -> None:
    bad = tmp_path / "course.yml"
    bad.write_text(
        'course:\n'
        '  title: "Training title\n'
        '  subtitle: "Training subtitle"\n',
        encoding="utf-8",
    )

    with pytest.raises(gl.ValidationError) as excinfo:
        gl.load_yaml_dict(bad)

    message = str(excinfo.value)
    assert "line 3" in message
    assert 'title: "Training title' in message
    assert "quotation mark" in message
    assert "Traceback" not in message


def test_load_yaml_dict_points_at_unclosed_quote(tmp_path: Path) -> None:
    bad = tmp_path / "course.yml"
    bad.write_text('course:\n  title: "Training title\n', encoding="utf-8")

    with pytest.raises(gl.ValidationError) as excinfo:
        gl.load_yaml_dict(bad)

    assert "line 2" in str(excinfo.value)


def test_validate_labels_fills_in_defaults() -> None:
    labels = gl.validate_labels({"hero_registration_open_label": "Sign up"})
    assert labels["hero_registration_open_label"] == "Sign up"
    assert labels["hero_view_current_label"] == gl.UI_DEFAULTS["hero_view_current_label"]


def test_validate_labels_ignores_the_old_banner_title() -> None:
    labels = gl.validate_labels({"instances_band_title": "Earlier runs"})
    assert "instances_band_title" not in labels


def test_repository_instance_is_valid() -> None:
    instance = gl.load_instance_website()["instance"]
    current = gl.current_instance(gl.load_instance_website())
    assert current["instance_url"] == f"./{instance}/"


def test_current_instance_links_to_its_folder() -> None:
    current = gl.current_instance(instance_website(), today=date(2027, 3, 1))
    assert current["instance_url"] == "./202706/"
    assert current["registration_url"] == "https://example.org/register?course=sci&session=2"


@pytest.mark.parametrize("today", [date(2026, 12, 31), date(2027, 6, 1)])
def test_registration_button_only_while_open(today) -> None:
    current = gl.current_instance(instance_website(), today=today)
    assert current["registration_url"] == ""


def test_no_registration_button_when_disabled() -> None:
    current = gl.current_instance(instance_website(enabled=False), today=date(2027, 3, 1))
    assert current["registration_url"] == ""


def test_registration_url_must_be_a_web_address() -> None:
    with pytest.raises(gl.ValidationError, match="registration.url"):
        gl.current_instance(instance_website(url="//evil.example/path"), today=date(2027, 3, 1))


@pytest.mark.parametrize("value", ["2706", "", "v2027.06.1"])
def test_current_instance_needs_six_digits(value) -> None:
    website = instance_website()
    website["instance"] = value
    with pytest.raises(gl.ValidationError, match="YYYYMM"):
        gl.current_instance(website)


def test_hero_actions_use_labels_and_keep_urls_unescaped() -> None:
    current = gl.current_instance(instance_website(), today=date(2027, 3, 1))
    hero = gl.render_hero_actions(
        current,
        {"hero_view_current_label": "Open", "hero_registration_open_label": "[Join]"},
    )
    assert "[Open](<./202706/>)" in hero
    assert "\\[Join\\]" in hero
    assert "(<https://example.org/register?course=sci&session=2>)" in hero
    assert "&amp;" not in hero


def test_hero_actions_without_registration() -> None:
    hero = gl.render_hero_actions(
        {"instance_url": "./202706/", "registration_url": ""}, gl.UI_DEFAULTS
    )
    assert hero.count("- ") == 1
