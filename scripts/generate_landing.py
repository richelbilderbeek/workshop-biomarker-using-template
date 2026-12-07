#!/usr/bin/env python3
"""
Validate the landing page data and generate the landing page.

Runs as the Quarto pre-render step of the landing/ folder. It reads
the data files in landing/data/, checks them, and writes:

- the landing page sections to landing/_generated/ (included by
  landing/_sections/);
- the Bioschemas markup of the training to
  landing/_generated/bioschemas.html.

CITATION.cff, .zenodo.json and the generated blocks of README.md are
not written here: they describe the training instance in the main
folder, and are written by scripts/render_course.py.

In template mode (website.template: true), the footer describes the
template itself, from the files in _template/.
"""

from __future__ import annotations

import html
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml


SCRIPTS_DIR = Path(__file__).resolve().parent

# Make scripts/renderers importable, also when this module is imported
# by the tests as scripts.generate_landing.
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from renderers.fair import (  # noqa: E402
    licence_id,
    render_bioschemas,
)
from renderers.footer import render_footer  # noqa: E402
from renderers import fair  # noqa: E402
from renderers.landing import (  # noqa: E402
    render_bottom_cards,
    render_hero_brand,
    render_hero_copy,
    render_template_banner,
    render_top_cards,
)


REPOSITORY_ROOT = SCRIPTS_DIR.parent
ROOT = REPOSITORY_ROOT / "landing"
DATA_DIR = ROOT / "data"
COURSE_FILE = DATA_DIR / "course.yml"
TEAM_FILE = DATA_DIR / "team.yml"
WEBSITE_FILE = DATA_DIR / "website.yml"
TEMPLATE_DIR = REPOSITORY_ROOT / "_template"
INSTANCE_WEBSITE_FILE = REPOSITORY_ROOT / "data" / "website.yml"
GENERATED_DIR = ROOT / "_generated"
HERO_ACTIONS_FILE = GENERATED_DIR / "hero-actions.qmd"

DOI_PATTERN = r"^(https?://(dx\.)?doi\.org/|doi:)?10\.\d{4,9}/\S+$"
ORCID_PATTERN = r"^(https://orcid\.org/)?\d{4}-\d{4}-\d{4}-\d{3}[\dX]$"
GITHUB_REPOSITORY_PATTERN = r"^https://github\.com/[^/\s]+/[^/\s]+?/?$"
ALLOWED_ROLES = ("Founder", "Contributor")

class ValidationError(ValueError):
    """Raised when YAML data fails validation."""


UI_DEFAULTS = {
    "hero_view_current_label": "View current instance",
    "hero_registration_open_label": "Registration open!",
}

# Labels of earlier versions of the template, no longer used.
OLD_LABELS = ("instances_band_title",)


def esc_text(value: Any) -> str:
    text = str(value).replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
    return html.escape(text, quote=False)


def esc_url(value: str) -> str:
    return value.replace("<", "%3C").replace(">", "%3E")


def format_link(label: str, href: str, classes: list[str]) -> str:
    class_attrs = " ".join(f".{css_class}" for css_class in classes)
    return f"[{esc_text(label)}](<{esc_url(href)}>){{{class_attrs}}}"


def yaml_error_message(label: str, error: yaml.YAMLError, text: str) -> str:
    """
    Turn a YAML layout error into a short message for the user.

    Instead of a long Python error, the message names the file and the
    line, shows that line and the one above it (where the mistake often
    is, for example a missing closing quotation mark), and says what to
    check.
    """

    mark = getattr(error, "problem_mark", None) or getattr(error, "context_mark", None)

    # A quotation mark that is never closed is only noticed much further
    # down. The start of the quoted text is where the mistake is.
    if "quoted scalar" in str(getattr(error, "context", "") or ""):
        mark = getattr(error, "context_mark", None) or mark

    if mark is None:
        return f"{label}: the layout of this file is not right ({error})."

    lines = text.splitlines()
    number = mark.line + 1
    shown = []

    for n in (number - 1, number):
        if 1 <= n <= len(lines):
            shown.append(f"    {n:>4} | {lines[n - 1]}")

    return "\n".join([
        f"{label}, line {number}: the layout of the file is not right here,"
        " or on the line just above it.",
        "",
        *shown,
        "",
        "Check that:",
        "- the line starts with the same number of spaces as the lines"
        " that belong with it;",
        "- every quotation mark (\") has a closing quotation mark;",
        "- there are no tabs: use spaces only.",
    ])


def load_yaml_dict(path: Path) -> dict[str, Any]:
    path_label = str(path)
    try:
        path_label = path.relative_to(REPOSITORY_ROOT).as_posix()
    except ValueError:
        pass

    text = path.read_text(encoding="utf-8")

    try:
        content = yaml.safe_load(text)
    except yaml.YAMLError as error:
        raise ValidationError(
            yaml_error_message(path_label, error, text)
        ) from None

    if not isinstance(content, dict):
        raise ValidationError(
            f"{path_label} must contain a top-level mapping/object."
        )
    return content


def validate_labels(content: Any) -> dict[str, str]:
    """Check website.labels and fill in the default for a missing label."""

    if content is None:
        return UI_DEFAULTS.copy()

    if not isinstance(content, dict):
        raise ValidationError("website.labels must be a mapping.")

    for key in OLD_LABELS:
        if key in content:
            print(
                f"Note: website.labels.{key} in landing/data/website.yml is no "
                "longer used. You can delete it."
            )
    content = {key: value for key, value in content.items() if key not in OLD_LABELS}

    unknown_keys = sorted(set(content.keys()) - set(UI_DEFAULTS.keys()))
    if unknown_keys:
        unknown_fmt = ", ".join(repr(key) for key in unknown_keys)
        raise ValidationError(
            "website.labels contains unknown key(s): "
            f"{unknown_fmt}. Allowed keys: {', '.join(UI_DEFAULTS.keys())}."
        )

    labels = UI_DEFAULTS.copy()
    for key, default in UI_DEFAULTS.items():
        value = content.get(key, default)
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(
                f"website.labels.{key} must be a non-empty string when provided."
            )
        labels[key] = value

    return labels


def _is_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _is_relative_url(value: str) -> bool:
    return value.startswith("./") or (
        value.startswith("/") and not value.startswith("//")
    )


# ---------------------------------------------------------
# The current training instance, for the hero buttons
# ---------------------------------------------------------

def load_instance_website() -> dict[str, Any]:
    """
    Return website in data/website.yml of the training instance in the
    main folder: its instance id and its registration.
    """

    return _load_section(INSTANCE_WEBSITE_FILE, "website")


def current_instance(instance_website: dict[str, Any], today: date | None = None) -> dict[str, str]:
    """
    Return the link to the website of the current training instance, and
    the link to its registration while registration is open.

    There is only one training instance: the one in the main folder. Its
    website is published in the folder named after its instance id, for
    example ./202706/.
    """

    instance = str(instance_website.get("instance") or "").strip()

    if not re.fullmatch(r"\d{6}", instance):
        raise ValidationError(
            "website.instance in data/website.yml must be the year and month "
            'of the training instance as YYYYMM, for example "202706".'
        )

    registration = instance_website.get("registration") or {}
    registration_url = str(registration.get("url") or "").strip()

    if registration.get("enabled") is not True or not registration_url:
        registration_url = ""
    elif registration_url.startswith("//") or not (
        _is_http_url(registration_url) or _is_relative_url(registration_url)
    ):
        raise ValidationError(
            "website.registration.url in data/website.yml must be a web "
            'address, for example "https://example.org/register".'
        )
    else:
        # The landing page is only updated when it is published, so the
        # button shows whether registration was open at that moment.
        today = today or date.today()
        opening = str(registration.get("opening_date") or "").strip()
        closing = str(registration.get("closing_date") or "").strip()
        if (opening and today.isoformat() < opening) or (
            closing and today.isoformat() > closing
        ):
            registration_url = ""

    return {
        "instance_url": f"./{instance}/",
        "registration_url": registration_url,
    }


def render_hero_actions(current: dict[str, str], ui_labels: dict[str, str]) -> str:
    actions = [
        "- "
        + format_link(
            ui_labels["hero_view_current_label"],
            current["instance_url"],
            ["hero-cta", "hero-cta--primary"],
        )
    ]

    if current["registration_url"]:
        actions.append(
            "- "
            + format_link(
                ui_labels["hero_registration_open_label"],
                current["registration_url"],
                ["hero-cta", "hero-cta--secondary"],
            )
        )

    return "\n".join(actions) + "\n"


# ---------------------------------------------------------
# Course, team and website data
# ---------------------------------------------------------

def _load_section(path: Path, key: str) -> dict[str, Any]:
    """Load the mapping under a top-level key, e.g. 'course'."""

    content = load_yaml_dict(path)
    section = content.get(key)

    if not isinstance(section, dict):
        raise ValidationError(
            f"{path.name} must contain a '{key}' mapping."
        )

    return section


def _check_list(value: Any, field: str, required: bool = False) -> None:
    if value in (None, "") and not required:
        return
    if not isinstance(value, list):
        raise ValidationError(f"{field} must be a list.")
    if required and not [item for item in value if str(item or "").strip()]:
        raise ValidationError(f"{field} must contain at least one item.")


EDAM_SHORT_CODE = re.compile(r"^(topic|operation|data|format)_\d{4}$")


def _check_subjects(value: Any, field: str) -> None:
    """
    Check course.reuse.subjects: an optional list of terms from a controlled
    vocabulary, such as EDAM, each with a name and the web address of
    the term.
    """

    if value in (None, ""):
        return
    if not isinstance(value, list):
        raise ValidationError(
            f"{field} must be a list. Start each subject with - and give it a name and a url."
        )

    for number, entry in enumerate(value, start=1):
        if not isinstance(entry, dict):
            raise ValidationError(
                f"{field}, subject {number}: give it a name and a url, "
                'for example name: "Data visualisation" and '
                'url: "http://edamontology.org/topic_0092".'
            )

        name = str(entry.get("name") or "").strip()
        url = str(entry.get("url") or "").strip()

        if not name:
            raise ValidationError(f"{field}, subject {number}: the name is missing.")
        if not url:
            raise ValidationError(f'{field}, subject {number} ("{name}"): the url is missing.')
        if EDAM_SHORT_CODE.match(url):
            raise ValidationError(
                f'{field}, subject {number} ("{name}"): write the full web address, '
                f'"http://edamontology.org/{url}", not only "{url}".'
            )
        if not re.match(r"^https?://\S+$", url):
            raise ValidationError(
                f'{field}, subject {number} ("{name}"): the url must be a web address '
                f"starting with http:// or https://, not '{url}'."
            )


def validate_course(course: dict[str, Any]) -> dict[str, Any]:
    """Check landing/data/course.yml (the training as a whole)."""

    for field in ("title", "description"):
        if not str(course.get(field) or "").strip():
            raise ValidationError(f"course.{field} is required.")

    _check_list(course.get("learning_outcomes"), "course.learning_outcomes", True)
    _check_list(course.get("keywords"), "course.keywords", True)
    _check_list(course.get("topics"), "course.topics")
    _check_list(course.get("organizers"), "course.organizers")
    _check_list(course.get("funding"), "course.funding")

    reuse = course.get("reuse") or {}
    if not isinstance(reuse, dict):
        raise ValidationError("course.reuse must be a mapping.")

    _check_subjects(reuse.get("subjects"), "course.reuse.subjects")

    # A licence is needed for the citation, Zenodo and Bioschemas, and must
    # be one fair.py recognises, or be given as an SPDX code in licence_id.
    if not str(reuse.get("licence") or reuse.get("licence_id") or "").strip():
        raise ValidationError(
            'course.reuse.licence is required, for example "CC BY 4.0".'
        )

    if not licence_id(course):
        raise ValidationError(
            f"course.reuse.licence {reuse.get('licence')!r} is not recognised. "
            "Add its short code from https://spdx.org/licenses/ to "
            "course.reuse.licence_id."
        )
    
    for field in ("doi", "version_doi"):
        value = str(reuse.get(field) or "").strip()
        if value and not re.match(DOI_PATTERN, value, re.IGNORECASE):
            raise ValidationError(
                f"course.reuse.{field} is not a valid DOI: {value!r}. "
                'Write it like "10.5281/zenodo.1234567".'
            )

    release_date = str(reuse.get("release_date") or "").strip()
    if release_date:
        try:
            date.fromisoformat(release_date)
        except ValueError:
            raise ValidationError(
                f"course.reuse.release_date is not a valid date: "
                f"{release_date!r}. Write it as YYYY-MM-DD."
            ) from None

    return course


def complete_names(team: dict[str, Any]) -> dict[str, Any]:
    """Build each member's display name from given_names and family_names."""

    for member in team.get("members") or []:
        if not isinstance(member, dict) or str(member.get("name") or "").strip():
            continue
        parts = [
            str(member.get("given_names") or "").strip(),
            str(member.get("family_names") or "").strip(),
        ]
        member["name"] = " ".join(part for part in parts if part)

    return team


def validate_team(team: dict[str, Any]) -> dict[str, Any]:
    """Check landing/data/team.yml (Founders and Contributors)."""

    members = team.get("members")

    if not isinstance(members, list) or not members:
        raise ValidationError("team.members must contain at least one member.")

    for index, member in enumerate(members):
        if not isinstance(member, dict):
            raise ValidationError(f"team.members[{index}] must be a mapping.")

        name = str(member.get("name") or "").strip()
        if not name:
            raise ValidationError(
                "A team member is missing a name: fill in "
                "'given_names' and 'family_names'."
            )

        roles = member.get("roles")
        if not isinstance(roles, list) or not roles:
            raise ValidationError(
                f"Team member '{name}' must have a list of roles."
            )

        invalid = sorted(set(roles) - set(ALLOWED_ROLES))
        if invalid:
            raise ValidationError(
                f"Team member '{name}' has invalid role(s): "
                f"{', '.join(map(str, invalid))}. "
                f"Allowed roles are: {', '.join(ALLOWED_ROLES)}."
            )

        if not str(member.get("affiliation") or "").strip():
            raise ValidationError(f"Team member '{name}' is missing 'affiliation'.")

        orcid = str(member.get("orcid") or "").strip()
        if orcid and not re.match(ORCID_PATTERN, orcid):
            raise ValidationError(
                f"Team member '{name}' has an invalid ORCID: {orcid!r}. "
                'Write it like "https://orcid.org/0000-0002-1825-0097".'
            )

        if member.get("course_contact") is True and not member.get("email"):
            raise ValidationError(
                f"Team member '{name}' is marked as course_contact "
                "but has no email address."
            )

    # CITATION.cff and Zenodo need at least one author.
    if all(member.get("citation_author") is False for member in members):
        raise ValidationError(
            "At least one team member must be a citation author: remove "
            "'citation_author: false' from at least one member."
        )
    
    return team


def validate_website(website: dict[str, Any]) -> dict[str, Any]:
    """Check landing/data/website.yml."""

    if not isinstance(website.get("template", False), bool):
        raise ValidationError("website.template must be true or false.")

    logos = (website.get("hero") or {}).get("logos") or []
    _check_list(logos, "website.hero.logos")
    for index, logo in enumerate(logos):
        if not isinstance(logo, dict) or not str(logo.get("src") or "").strip():
            raise ValidationError(f"website.hero.logos[{index}] needs a 'src'.")
        if not isinstance(logo.get("primary", False), bool):
            raise ValidationError(
                f"website.hero.logos[{index}].primary must be true or false."
            )
        height = logo.get("height")
        if height not in (None, "") and (
            isinstance(height, bool)
            or not isinstance(height, (int, float))
            or height <= 0
        ):
            raise ValidationError(
                f"website.hero.logos[{index}].height must be a positive "
                f"number of pixels, for example 56. Got: {height!r}"
            )

    if sum(1 for logo in logos if logo.get("primary") is True) > 1:
        raise ValidationError(
            "Only one logo in website.hero.logos can have 'primary: true'."
        )

    footer = website.get("footer") or {}
    explicit = str((footer.get("repository") or {}).get("url") or "").strip()

    if explicit and not re.match(GITHUB_REPOSITORY_PATTERN, explicit):
        raise ValidationError(
            "website.footer.repository.url must be the GitHub address of "
            "this repository, for example "
            '"https://github.com/organisation/repository". '
            "You can also leave it out: it is then worked out automatically."
        )

    if not re.match(GITHUB_REPOSITORY_PATTERN, fair.repository_url(website)):
        raise ValidationError(
            "Could not work out the GitHub address of this repository. "
            "Add it to landing/data/website.yml as footer.repository.url, for "
            'example "https://github.com/organisation/repository".'
        )

    for old_key in ("organisation", "licence"):
        if old_key in footer:
            print(
                f"Note: footer.{old_key} in landing/data/website.yml is no longer "
                "used. The footer now takes it from landing/data/course.yml "
                "(organizers and reuse.licence). You can delete it."
            )

    if "instances_band" in website:
        print(
            "Note: instances_band in landing/data/website.yml is no longer "
            "used: the landing page has no list of training instances any "
            "more. You can delete it."
        )

    website["labels"] = validate_labels(website.get("labels"))

    return website


def load_landing_data() -> tuple[dict, dict, dict]:
    """Load and check course.yml, team.yml and website.yml."""

    course = validate_course(_load_section(COURSE_FILE, "course"))
    team = validate_team(complete_names(_load_section(TEAM_FILE, "team")))
    website = validate_website(_load_section(WEBSITE_FILE, "website"))

    return course, team, website


def load_citation_data(
    course: dict[str, Any], team: dict[str, Any], website: dict[str, Any]
) -> tuple[dict, dict]:
    """
    Return the course and team that the footer describes.

    In template mode these are the template's own metadata in
    _template/, otherwise the training's data files.
    """

    if website.get("template") is not True:
        return course, team

    template_course = validate_course_metadata(
        _load_section(TEMPLATE_DIR / "course.yml", "course")
    )
    template_team = validate_team(
        complete_names(_load_section(TEMPLATE_DIR / "team.yml", "team"))
    )

    return template_course, template_team


def validate_course_metadata(course: dict[str, Any]) -> dict[str, Any]:
    """Check _template/course.yml: a title and description are enough."""

    for field in ("title", "description"):
        if not str(course.get(field) or "").strip():
            raise ValidationError(f"_template/course.yml: course.{field} is required.")

    return course


# ---------------------------------------------------------
# Writing the landing page
# ---------------------------------------------------------

def write_landing_sections(
    course: dict[str, Any],
    team: dict[str, Any],
    website: dict[str, Any],
    citation_course: dict[str, Any] | None = None,
) -> None:
    """
    Write the data-driven landing page sections to _generated/.

    citation_course is the course the website describes in the footer:
    the training, or the template itself in template mode. Defaults to
    course.
    """

    citation_course = citation_course or course

    sections = {
        "template-banner.qmd": render_template_banner(website),
        "hero-brand.qmd": render_hero_brand(website),
        "hero-copy.qmd": render_hero_copy(course),
        "top-cards.qmd": render_top_cards(course),
        "bottom-cards.qmd": render_bottom_cards(team),
        "footer.qmd": render_footer(website, citation_course),
        # Page metadata for index.qmd: the browser tab title and the
        # description used by search engines and link previews.
        "page-metadata.yml": yaml.safe_dump(
            {
                "pagetitle": " ".join(str(course.get("title")).split()),
                "description-meta": " ".join(
                    str(course.get("subtitle") or course.get("description")).split()
                ),
            },
            allow_unicode=True,
            sort_keys=False,
            width=1000,
        ),
        
        # No Bioschemas in template mode: the page then shows an
        # example training, which should not be listed as a real course.
        "bioschemas.html": (
            ""
            if website.get("template") is True
            else render_bioschemas(course, team, website, scope="course") + "\n"
        ),
    }

    for name, content in sections.items():
        (GENERATED_DIR / name).write_text(content, encoding="utf-8")


def main() -> None:
    course, team, website = load_landing_data()
    current = current_instance(load_instance_website())

    # Start every render with a clean generated directory.
    if GENERATED_DIR.exists():
        shutil.rmtree(GENERATED_DIR)

    citation_course, _ = load_citation_data(course, team, website)

    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    HERO_ACTIONS_FILE.write_text(
        render_hero_actions(current, website["labels"]), encoding="utf-8"
    )
    write_landing_sections(course, team, website, citation_course)
    print("Generated the landing page sections in", GENERATED_DIR.relative_to(REPOSITORY_ROOT))


ISSUES_URL = "https://github.com/richelbilderbeek/scilifelab-training-template/issues"


if __name__ == "__main__":
    try:
        main()
    except ValidationError as exc:
        # A problem in one of the data files: show only the message,
        # which names the file and explains what to fix.
        print(f"\nError in the data files: {exc}\n")
        raise SystemExit(1) from None
    except Exception:
        # Not a mistake in the data files, but in the template's own
        # scripts: show the full error, with the script and the line.
        print(
            "\nSomething went wrong in the template's own scripts, not in your "
            "data files. Please report it, with the message below, at:\n"
            f"{ISSUES_URL}\n"
        )
        raise
