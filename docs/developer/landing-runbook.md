# Landing Page Maintenance Runbook

This document describes the technical architecture, data model, validation, generated files, FAIR metadata, deployment and recovery procedures for the landing page, in the `landing/` folder on `main`.

It is intended for developers and maintainers of the SciLifeLab Training Webpage Template. Instructions for training organisers are provided in the [User Guide](https://richelbilderbeek.github.io/scilifelab-training-template-user-guide/). The training instance, in the main folder, is documented in `docs/_developer-SPEC.md`.

## 1. Architecture overview

The published website consists of two layers:

- the **landing page**, built from `landing/` on `main` and published at the root of the website;
- the **training instance**, built from the main folder of `main` and published in its own subdirectory, `/YYYYMM/`. There is only one training instance: the current one.

| Source | Purpose | Published location |
|---|---|---|
| `main`, `landing/` | Landing page source | `/` |
| `main`, main folder | The training instance (`website.instance` in `data/website.yml`) | `/YYYYMM/` |
| Branch `gh-pages` | Machine-managed published output | Entire published website |

The landing page and training instances are deployed independently but share the same `gh-pages` branch.

> [!IMPORTANT]
> Do not edit `gh-pages` directly during normal development. It contains machine-managed published output. Manual changes should only be made as part of a targeted recovery procedure.

### 1.1 Design principles

The landing page follows the same principles as the training instance:

1. **One source of truth.** All landing page content lives in `landing/data/*.yml`. Training organisers do not edit `.qmd` files.
2. **Separate data from presentation.** YAML describes information, Python renders it, Quarto composes the page, and `landing/styles.css` styles it.
3. **FAIR by default.** The Bioschemas markup is generated from the same data as the page. `CITATION.cff`, `.zenodo.json` and the README blocks describe the training instance, and are generated from `data/` in the main folder (see [section 9](#9-fair-metadata)).
4. **One shared FAIR module.** The landing page and the training instance use the same `scripts/renderers/fair.py` and `scripts/renderers/footer.py`.

### 1.2 What training organisers edit

| What | Where |
|---|---|
| Training information: title, description, learning outcomes, keywords, topics, licence, DOI | `landing/data/course.yml` |
| Founders and contributors | `landing/data/team.yml` |
| Logos, button labels, footer, template mode | `landing/data/website.yml` |
| Images | `landing/img/` |

## 2. Repository structure

Only the files that matter for the landing page are shown; the training instance in the main folder is described in `docs/_developer-SPEC.md`.

```text
main/
├── .github/workflows/
│   ├── deploy-landing.yml        # Landing deployment
│   ├── deploy-instance.yml       # Training instance deployment
│   └── validate-landing.yml      # Pull request checks
├── _template/                    # Metadata of the template itself (template mode)
│   ├── course.yml
│   └── team.yml
├── landing/                      # The landing page: a separate Quarto project
│   ├── _generated/               # Generated fragments (build output)
│   ├── _sections/                # Page section shells; include _generated/
│   ├── _site/                    # Rendered landing page (build output)
│   ├── data/
│   │   ├── course.yml
│   │   ├── team.yml
│   │   └── website.yml
│   ├── img/
│   ├── index.qmd
│   ├── _quarto.yml
│   └── styles.css
├── docs/
│   └── developer/                # This runbook and the migration map
├── scripts/
│   ├── generate_landing.py       # Landing pre-render entry point and validation
│   ├── preview_landing.py        # Live preview of the landing page
│   └── renderers/
│       ├── fair.py               # FAIR metadata (shared with the instance)
│       ├── footer.py             # Footer (shared with the instance)
│       └── landing.py            # Template banner, hero, cards
├── tests/
├── requirements.txt              # Build dependencies
└── requirements-dev.txt          # Build and test dependencies
```

Only `index.qmd` is in the `render` list of `landing/_quarto.yml`. Files and folders starting with `_` or `.` are never rendered by Quarto. The instance's `_quarto.yml` excludes `landing/` from its resources, so the landing page is never copied into an instance website.

## 3. Render flow

1. `quarto render` in `landing/` starts and runs `../scripts/generate_landing.py` as a pre-render step.
2. The generator loads and validates `landing/data/course.yml`, `team.yml` and `website.yml`, and reads `instance` and `registration` from `data/website.yml` of the training instance. Invalid data stops the render with an explanatory error.
3. Team members get a display `name` built from `given_names` and `family_names`.
4. `landing/_generated/` is deleted and recreated.
5. The page fragments, the page metadata and the Bioschemas markup are written to `landing/_generated/`.
6. `landing/index.qmd` includes the section shells in `landing/_sections/`, which include the generated fragments.
7. Quarto renders the page to `landing/_site/`.

```text
landing/data/*.yml ──> generate_landing.py ──┬──> renderers/landing.py, footer.py ──> _generated/*.qmd ──┐
  (validation)                               │                                                         ├──> index.qmd ──> _site/
                                             └──> renderers/fair.py ──> _generated/bioschemas.html ────┘
_template/*.yml (template mode) ──> footer
```

The landing page does not write `CITATION.cff`, `.zenodo.json` or `README.md`: these describe the training instance, and are written by `scripts/render_course.py`.

### 3.1 Generated fragments

| Fragment | Source | Included by |
|---|---|---|
| `template-banner.qmd` | `website.template` | `_sections/template-banner.qmd` |
| `hero-brand.qmd` | `website.hero.logos` | `_sections/hero.qmd` |
| `hero-copy.qmd` | `course.title`, `course.subtitle` | `_sections/hero.qmd` |
| `hero-actions.qmd` | `website.instance` and `website.registration` in `data/website.yml`, `website.labels` | `_sections/hero.qmd` |
| `top-cards.qmd` | `course.description`, `learning_outcomes`, `keywords`, `topics` | `_sections/top-cards.qmd` |
| `bottom-cards.qmd` | `team.yml` | `_sections/bottom-cards.qmd` |
| `footer.qmd` | `website.footer` | `_sections/footer.qmd` |
| `page-metadata.yml` | `course.title`, `course.subtitle` | `index.qmd` (`metadata-files`): browser tab title and meta description |
| `bioschemas.html` | `course.yml`, `team.yml`, `website.yml` | `index.qmd` (`include-in-header`) |

Do not edit files in `landing/_generated/`. They are overwritten on every render.

The generated HTML uses the same classes as the original hand-written sections, so `styles.css` needs no changes. A card without content is left out: for example, the "Topics covered" card is not shown when `course.topics` is empty.

## 4. Data files

### 4.1 `landing/data/course.yml`

| Field | Required | Used for |
|---|---|---|
| `title` | Yes | Hero, page title, README, citation, Zenodo, Bioschemas |
| `subtitle` | No | Hero, meta description, README |
| `description` | Yes | "Training content" card (Markdown), README, citation abstract, Zenodo, Bioschemas |
| `learning_outcomes` | Yes, non-empty list | "Learning outcomes" card, README, Bioschemas `teaches` |
| `keywords` | Yes, non-empty list | "Keywords" card, citation, Zenodo, Bioschemas (required by Bioschemas) |
| `topics` | No, list | "Topics covered" card |
| `language` | No | Zenodo (ISO 639-3), Bioschemas `inLanguage`, README |
| `target_audience`, `expertise_level` | No | README, Bioschemas |
| `organizers` | No, list | Bioschemas `provider` |
| `funding` | No, list | README, Zenodo, Bioschemas `funder` |
| `reuse.licence` | Yes | README, citation, Zenodo, Bioschemas. Must be recognised, or have an SPDX code in `reuse.licence_id` |
| `reuse.licence_url`, `reuse.licence_id` | No | README, citation, Zenodo, Bioschemas |
| `reuse.doi` | No | The concept DOI of the training: README, citation, Bioschemas `identifier` |
| `reuse.release_date` | No | The date of the first Zenodo release; its year is used in the citation |
| `reuse.website_url`, `reuse.zenodo_communities`, `reuse.preferred_citation` | No | See [section 9](#9-fair-metadata) |

The README, citation and Zenodo columns above only apply to `data/course.yml` of the training instance, which has the same fields. Use the same title, description, keywords and learning outcomes in both files, so the landing page and the instances describe the same training.

### 4.2 `landing/data/team.yml`

| Field | Required | Notes |
|---|---|---|
| `given_names`, `family_names` | Yes | The display name is built from them |
| `roles` | Yes, non-empty list | `Founder` and/or `Contributor` |
| `affiliation` | Yes | |
| `orcid` | No | Full URL or bare ORCID; validated |
| `email`, `course_contact` | No | A course contact needs an email; listed as `contact` in `CITATION.cff` |
| `citation_author` | No | `false` leaves the person out of the citation; they become a Zenodo contributor instead |

Founders and contributors are shown in the two bottom cards. The instance roles (`Training lead`, `Instructor`) are not allowed here. The citation and Zenodo authors come from `data/team.yml` of the training instance.

### 4.3 `landing/data/website.yml`

| Field | Notes |
|---|---|
| `template` | `true` in the template repository, `false` for a training (see [section 9.2](#92-template-mode)) |
| `hero.logos` | List of `src` and `alt` |
| `labels` | `hero_view_current_label`, `hero_registration_open_label`. Unknown keys are an error, except `instances_band_title` of earlier versions, which is ignored; a missing label gets its default |
| `footer` | Same structure as in `data/website.yml` of the training instance: `organisation`, `licence`, `built_with`, `repository` |
| `footer.repository.url` | Required; must be the GitHub address of the repository. Used to work out the website address |

### 4.4 The hero buttons

The landing page links to the one training instance, in the main folder. It reads `data/website.yml` of the training instance:

- **Take me to the current instance** links to `./YYYYMM/`, from `website.instance`, which must be six digits.
- **Register now** links to `website.registration.url`, and is only shown when `registration.enabled` is `true`, the URL is set, and the render date is between `opening_date` and `closing_date` (each optional). The landing page is only rendered when it is published, so the button can lag behind the dates until the next push to `main`; the registration banner on the instance overview page switches in the browser.

## 5. Prerequisites and local setup

Local development requires Python 3.12 and Quarto 1.3.340 (matching the CI pin).

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

In later terminal sessions, reactivate the environment with `source .venv/bin/activate`.

## 6. Local validation and rendering

Before pushing changes to `main`, run:

```bash
python -m pytest -q
quarto render landing
```

`quarto render landing` runs the generator and renders `landing/_site/`. To inspect the page while editing the data files, run `python scripts/preview_landing.py`.

## 7. Validation

The generator stops the render with a message that explains how to fix the data:

- **`course.yml`:** `title` and `description` are required; `learning_outcomes` and `keywords` must be non-empty lists; `topics`, `organizers` and `funding` must be lists when given; `reuse.doi` and `reuse.version_doi` must be valid DOIs when given; `reuse.release_date` must be a valid `YYYY-MM-DD` date when given; `reuse.licence` is required and must be recognised (or have `reuse.licence_id`).
- **`team.yml`:** at least one member; every member needs a name, a non-empty list of allowed roles (`Founder`, `Contributor`) and an `affiliation`; `orcid` must be valid when given; a `course_contact` needs an email; at least one member must be a citation author.
- **`website.yml`:** `template` must be `true` or `false`; each logo needs a `src`; `footer.repository.url` must be a GitHub repository address; `labels` may only contain the documented keys.
- **`data/website.yml`** (of the training instance): `instance` must be six digits, and `registration.url` must be an `http(s)` or relative address; see [section 4.4](#44-the-hero-buttons).
- **`_template/`** (template mode only): `course.title` and `course.description` are required, and `team.yml` follows the same rules as `landing/data/team.yml`.

## 8. Relationship between the instance and the landing page

The landing page links to the training instance by itself, from `website.instance` in `data/website.yml`. `deploy-landing.yml` runs when `data/website.yml` changes, so when `website.instance` changes for the next training instance, the landing page links to the new address in the same push that publishes the new instance and removes the previous one.

## 9. FAIR metadata

The landing page generates one FAIR output: the Bioschemas markup, with `scripts/renderers/fair.py` called with `scope="course"`. The training instance calls the same file with the default `scope="instance"`.

| Output | Location | Written by | Purpose |
|---|---|---|---|
| Bioschemas JSON-LD | `landing/_generated/bioschemas.html`, in the `<head>` | The landing page | Discovery by training registries such as ELIXIR TeSS |
| `CITATION.cff` | Repository root | The training instance | Citation metadata. GitHub's "Cite this repository" reads it from `main` |
| `.zenodo.json` | Repository root | The training instance | Zenodo metadata, used when a GitHub release is created |
| Generated README blocks | `README.md` | The training instance | Training information for people browsing the repository |

There is one repository root, and a GitHub release archives the training instance, so the root files describe the instance, not the training as a whole.

### 9.1 Course scope

Compared with a training instance:

| | `scope="course"` (landing page) | `scope="instance"` (training instance) |
|---|---|---|
| Website | The landing page, `https://<owner>.github.io/<repo>/` | The instance website, `.../YYYYMM/` |
| Version | `reuse.version`, only when given | `reuse.version`, or the instance id |
| DOI | `reuse.version_doi`, or the concept DOI `reuse.doi` | The same |
| Bioschemas | The Course only, with `inLanguage` and `funder` | The Course with this CourseInstance |

The Course `@id` is always the landing page address with `#course`. It is the same on the landing page and on every instance page, so registries recognise all instances as runs of one training. It never changes, also not when a DOI is added: the concept DOI is given as `identifier`.

### 9.2 Template mode

In the template repository, `main` is both the template and an example training. `website.template` in `landing/data/website.yml` and in `data/website.yml` decides what the landing page and the FAIR files describe:

| | `template: true` | `template: false` |
|---|---|---|
| Template banner on the landing page (`landing/data/website.yml`) | Shown | Hidden |
| Landing page footer (`landing/data/website.yml`) | The template, from `_template/course.yml` | The training, from `landing/data/course.yml` |
| `CITATION.cff`, `.zenodo.json`, README blocks (`data/website.yml`) | The template, from `_template/course.yml` and `_template/team.yml` | The training instance, from `data/course.yml` and `data/team.yml` |
| Bioschemas markup on the landing page | None | The training, from `landing/data/` |

`_template/course.yml` sets `reuse.upload_type: software`, so the template is archived on Zenodo as software and `CITATION.cff` uses the software citation message. Update `reuse.version` and `reuse.release_date` there before each template release.

A training that adopts the template sets `template: false` in both files, copies `docs/_template-README.md` over `README.md`, and can delete `_template/`.

## 10. GitHub Actions

### Landing validation: `.github/workflows/validate-landing.yml`

- runs on pull requests to `main` that change the landing page, the scripts or the tests;
- runs the tests;
- renders the landing page and the training instance;
- validates the generated `CITATION.cff` with `cffconvert`;
- checks that raw YAML configuration does not leak into `landing/_site`.

### Landing deployment: `.github/workflows/deploy-landing.yml`

- runs on pushes to `main` that change `landing/`, `_template/` or the scripts the landing page uses;
- renders the landing page in `landing/`;
- creates the `gh-pages` branch with one empty commit if it doesn't exist yet;
- publishes only landing-owned files and directories to `gh-pages`.

### Training instance deployment: `.github/workflows/deploy-instance.yml`

On pushes to `main`, this workflow builds the training instance, commits the updated generated files (`CITATION.cff`, `.zenodo.json`, `README.md`) back to `main`, and publishes the instance to `gh-pages/YYYYMM/`, removing any other instance directory. Tags don't trigger it. See `docs/_developer-SPEC.md`, section 14.

> [!IMPORTANT]
> If `main` is protected with a rule that blocks direct pushes, the instance's "Commit generated metadata files" step fails. Either allow GitHub Actions to push to `main`, or remove the step and commit the generated files after rendering locally.

## 11. Deployment safety contract

The landing page and training instances share the same `gh-pages` branch. The landing deployment must:

- copy only landing-owned root files, including `index.html` and `styles.css`;
- mirror only landing-owned directories such as `site_libs/`, `index_files/` and `img/`, using per-directory deletion where required;
- never perform a root-level destructive sync such as `rsync -a --delete _site/ gh-pages/`;
- preserve `.nojekyll` on `gh-pages`;
- prevent raw configuration files from being published, and remove leaked configuration such as `gh-pages/data` or root YAML files;
- retry its push to `gh-pages` after a rebase, because an instance may be published at the same time.

## 12. Important maintenance rules

1. Treat `gh-pages` as machine-managed output.
2. Do not edit `landing/_generated/*`, `CITATION.cff` or `.zenodo.json` manually.
3. Remember that `scripts/renderers/fair.py` and `scripts/renderers/footer.py` are shared by the landing page and the training instance: check both after changing them.
4. Keep raw YAML configuration out of the published site.
5. Preserve `.nojekyll` on `gh-pages`, and do not introduce a root-level destructive deployment sync.
6. Keep landing and instance deployments isolated.
7. Keep validation rules, the data file comments and this runbook aligned.

## 13. Deployment recovery

If a deployment assertion fails:

1. Identify and fix the workflow or configuration problem on `main`.
2. Re-run the failed validation or deployment.
3. If an incorrect artifact has already been written to `gh-pages`, remove only the affected artifact using a targeted cleanup commit.
4. Re-run the deployment from `main` to restore the expected landing page output.

Do not add a permanent assertion bypass to a workflow in order to make a failed deployment pass. If instance content has been affected, verify that the corresponding `gh-pages/YYYYMM/` directory remains intact before performing additional deployment operations.

## 14. Related documentation

- [User Guide](https://richelbilderbeek.github.io/scilifelab-training-template-user-guide/): instructions for training organisers.
- [`landing-migration-map.md`](landing-migration-map.md): how the earlier landing page models map to the current data files.
- [`docs/_developer-SPEC.md`](../_developer-SPEC.md): the training instance, and how it is published.
