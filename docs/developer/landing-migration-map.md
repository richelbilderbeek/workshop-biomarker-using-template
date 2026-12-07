# Landing Migration Map

This document records how earlier landing page models map to the current architecture, in which there is no separate landing page any more. The landing page has gone through these models:

1. **Legacy:** all content in `data/landing.yml`.
2. **Quarto-first:** static content written directly in `_sections/*.qmd`, with only the instance links generated from `data/instances.yml` and `data/ui.yml`.
3. **Data-driven:** all content in `data/*.yml`, with the same data model as the training instances. `_sections/*.qmd` are only shells that include generated fragments.
4. **One training instance on main:** the data-driven landing page moved to the `landing/` folder on `main`, the training instances moved from `release-YYMM` branches to the main folder of `main`, and only that one, current, training instance was published, at `/YYYYMM/`.
5. **No landing page (current):** the landing page is merged into the training instance, which is published at the root of the website.

It is retained as a reference for developers maintaining or migrating the template. For the current architecture, validation and deployment model, see [`docs/_developer-SPEC.md`](../_developer-SPEC.md).

## Landing page merged into the training website

The landing page only described the training as a whole and linked to the one training instance, so it is merged into the training instance. The website is the training instance, published at the root of the GitHub Pages address.

| Landing page | Training website | Notes |
|---|---|---|
| `landing/data/course.yml`: title, subtitle, description, learning outcomes, keywords | `data/course.yml`: the same fields | Shown on the overview and Syllabus pages |
| `landing/data/course.yml`: `topics` ("Topics covered" card) | `data/course.yml`: `topics` | Shown on the Syllabus page, under "Topics covered" |
| `landing/data/team.yml`: founders and contributors | `data/team.yml`: roles `Founder` and `Contributor` | Shown on the Team page; founders are listed first |
| `landing/data/website.yml`: hero logos, labels, footer | `data/website.yml`: navbar logos and footer | The hero buttons are gone: the overview page is the start page |
| `landing/` folder, `scripts/generate_landing.py`, `scripts/preview_landing.py`, `scripts/renderers/landing.py` | Removed | |
| `.github/workflows/deploy-landing.yml` and `deploy-instance.yml` | `.github/workflows/deploy.yml` | Publishes `_site/` to the root of `gh-pages`, removing the landing page and instance folders |
| `.github/workflows/validate-landing.yml` | `.github/workflows/validate.yml` | |
| Training instance at `/YYYYMM/` | The website at `/` | `website.instance` is only used as the version |

To migrate: copy `topics` and the founders from `landing/data/` into `data/course.yml` and `data/team.yml`, delete the `landing/` folder and the files listed above, and replace the workflows with those of the current template.

## Branches to one training instance on main

Earlier versions of the template kept the landing page on `main` and each training instance on its own `release-YYMM` branch, published on every push to that branch, with all instances online side by side. Now everything is on `main`, there is only one training instance, and what is on `main` is what is online.

| Branch model | Current model | Notes |
|---|---|---|
| Landing page in the root of `main` | `landing/` on `main` | `data/`, `img/`, `_sections/`, `index.qmd`, `styles.css` and `_quarto.yml` moved into `landing/`. The scripts stay in `scripts/` |
| `CITATION.cff`, `.zenodo.json`, README blocks generated from the landing page data | Generated from the training instance in `data/` | A GitHub release archives the training instance |
| One `release-YYMM` branch per training instance | The main folder of `main`: the one, current, training instance | Earlier training instances are not online; their history is in the commits of `main` |
| Instance id from the branch name `release-YYMM` | `website.instance` in `data/website.yml` | Required, six digits (`YYYYMM`). The instance is published at `/YYYYMM/` |
| Published on every push to `release-YYMM` | Published on every push to `main` | Publishing removes the directories of all other instances, including four-digit ones of the branch model |
| `landing/data/instances.yml` (earlier `data/instances.yml`) and the "All training instances" banner | Removed | The hero links to `./YYYYMM/` from `website.instance`, and to `website.registration.url` while registration is open. `website.instances_band` and `labels.instances_band_title` are ignored |
| Older instances show the banner "This is an older instance of this training", using `instances.json` | Removed | `website.previous_instance_banner` is no longer used |
| `.github/workflows/main.yml` on the instance branches | `.github/workflows/deploy-instance.yml` on `main` | |
| Release tag on a `release-YYMM` branch, for Zenodo | GitHub release from `main`, with a new tag as its release number | Tags play no part in publishing |

To migrate a training that uses the branch model:

1. On `main`, move the landing page files into `landing/` as in the table above, update `landing/_quarto.yml` to run `python ../scripts/generate_landing.py`, and delete `data/instances.yml`.
2. Copy the files of the latest training instance branch into the main folder of `main`, set `website.instance` in `data/website.yml`, and replace `.github/workflows/main.yml` with `deploy-instance.yml` and the other workflows from the current template.
3. Once everything works, delete the `release-YYMM` branches. To keep the materials of earlier training instances findable, you can tag the latest commit of each branch before you delete it.

## Quarto-first to data-driven

To migrate an existing landing page, copy the content of each authored section into the corresponding data field, then replace the `_sections/` files, `scripts/` and `index.qmd` with the current versions.

| Quarto-first source | Current source of truth | Notes |
|---|---|---|
| `_sections/hero.qmd` (`.hero__title`) | `data/course.yml` (`title`) | Also the page title and the title in all FAIR metadata |
| `_sections/hero.qmd` (`.hero__subtitle`) | `data/course.yml` (`subtitle`) | Also the meta description |
| `_sections/hero.qmd` (`.hero__brand` logo) | `data/website.yml` (`hero.logos`) | A list, so several logos are possible |
| `_sections/top-cards.qmd` (Training content) | `data/course.yml` (`description`) | Markdown; paragraphs separated by an empty line |
| `_sections/top-cards.qmd` (Learning outcomes) | `data/course.yml` (`learning_outcomes`) | Numbered automatically |
| `_sections/top-cards.qmd` (Keywords) | `data/course.yml` (`keywords`) | Required |
| `_sections/top-cards.qmd` (Topics covered) | `data/course.yml` (`topics`) | Optional; the card is left out when empty |
| `_sections/bottom-cards.qmd` (Founders) | `data/team.yml` (members with role `Founder`) | `given_names` and `family_names` |
| `_sections/bottom-cards.qmd` (Contributors) | `data/team.yml` (members with role `Contributor`) | |
| `_sections/instances-band.qmd` (decorative image) | `data/website.yml` (`instances_band.image`) | |
| `_sections/footer.qmd` | `data/website.yml` (`footer`) | Same structure as for the training instances |
| `_sections/template-banner.qmd` | `data/website.yml` (`template`) | Shown only when `template: true` |
| `data/ui.yml` | `data/website.yml` (`labels`) | Same three keys; `ui.yml` is removed |
| Hand-written `CITATION.cff` | Generated from `data/` or, in template mode, `_template/` | Also `.zenodo.json`, README blocks and Bioschemas |

## Legacy to Quarto-first

| Legacy field | Quarto-first source of truth | Notes |
|---|---|---|
| `course.title` | `_sections/hero.qmd` (`.hero__title`) | Static authored copy. |
| `course.subtitle` | `_sections/hero.qmd` (`.hero__subtitle`) | Static authored copy. |
| `course.logo` | `_sections/hero.qmd` (`.hero__brand`) | Static authored asset reference. |
| `hero_actions[0].label` | `data/ui.yml` (`hero_view_current_label`) | Label for the current course instance button. |
| `hero_actions[0].href` | `data/instances.yml` current `instance_url` | Derived dynamically from the current instance; button is displayed when `show_in_hero: true`. |
| `hero_actions[0].style` | `scripts/generate_landing.py` template class (`hero-cta--primary`) | Presentation class is fixed in generator output. |
| `hero_actions[1].label` | `data/ui.yml` (`hero_registration_open_label`) | Label for the registration button. |
| `hero_actions[1].href` | `data/instances.yml` current `registration_url` | Derived dynamically from the current instance; button is omitted when `registration_url` is empty. |
| `hero_actions[1].style` | `scripts/generate_landing.py` template class (`hero-cta--secondary`) | Presentation class is fixed in generator output. |
| `instances.title` | `data/ui.yml` (`instances_band_title`) | Controls the heading in the *All course instances* banner. |
| `cards[*]` content | `_sections/top-cards.qmd` | Course content, learning outcomes, topics covered, and keywords are now authored directly in the card structure. |
| `founders[*]` | `_sections/bottom-cards.qmd` | Course founders are now authored directly in the card structure. |
| `contributors[*]` | `_sections/bottom-cards.qmd` | Course contributors are now authored directly in the card structure. |
| `footer.license` | `_sections/footer.qmd` (`.landing-footer__meta`) | Licence text and URL are authored directly in the footer. |
| `footer.built_with` | `_sections/footer.qmd` (`.landing-footer__meta`) | Hosting and build information is authored directly in the footer. |
| `footer.github_url` | `_sections/footer.qmd` (`.landing-footer__actions`) | Repository URL is set directly in the GitHub image link (`href`). |

### Elements added in the Quarto-first model

The current landing-page model includes elements and configuration options that did not have equivalent explicit keys in the legacy `data/landing.yml`.

#### `_sections/template-banner.qmd`

The template repository includes an onboarding banner that links to the externally maintained SciLifeLab Course Page Template User Guide.

This banner is specific to the template and is intended to be removed when the template is adapted for an individual course.

#### `data/ui.yml`

- `instances_band_title` — controls the title displayed in the *All course instances* banner.

#### `data/instances.yml`

- `show_in_hero` — controls whether the current course instance is displayed as an action button in the hero.
- `registration_url` — controls the registration link. If the value is empty, the registration button is not generated.

#### `_sections/instances-band.qmd`

The *All course instances* banner is divided between authored and generated content.

- `_sections/instances-band.qmd` contains the static banner structure and decorative image.
- `_generated/instances-band.qmd` contains the dynamically generated heading and course-instance links.

The generated content is created by `scripts/generate_landing.py` from `data/ui.yml` and `data/instances.yml`.

### Removed legacy file

`data/landing.yml` has been intentionally removed from the current architecture.

Its responsibilities are now divided between:

- `_sections/*.qmd` for authored landing-page content;
- `data/instances.yml` for course-instance configuration;
- `data/ui.yml` for configurable interface labels;
- `scripts/generate_landing.py` for validation and dynamic generation;
- `_generated/*.qmd` for generated landing-page fragments.

Files in `_generated/` are generated automatically and should not be edited manually.

In the data-driven model these sections and `data/ui.yml` were replaced in turn; see [Quarto-first to data-driven](#quarto-first-to-data-driven).
