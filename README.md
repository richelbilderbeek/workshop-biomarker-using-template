# SciLifeLab Training Webpage Template

The SciLifeLab Training Webpage Template is a Quarto-based template for
creating, publishing and maintaining FAIR, reusable training websites
with GitHub Pages.

> [!NOTE]
> **This is a derived work.** This repository is a fork of the
> [SciLifeLab Training Webpage Template](https://github.com/SciLifeLab-Training/scilifelab-training-template)
> by **Ineke Luijten, Nina Norgren and Dimitris Panouris** of the
> SciLifeLab Training Hub. They designed and built the template: its
> landing page and training instance websites, data files, scripts,
> FAIR metadata, workflows and documentation. **By far the most work in
> this repository is theirs.**
>
> This fork, by Richèl Bilderbeek with the help of Claude (an AI
> assistant by Anthropic), only simplifies how training instances are
> published: there are no `release-YYMM` branches, only the current
> training instance on `main` is online, and the landing page is moved
> into the `landing/` folder. See the commit history for the exact
> changes. Please cite the original template, as described under
> [Citation](#citation).

The published template is available at:

**[SciLifeLab Training Webpage Template](https://richelbilderbeek.github.io/scilifelab-training-template/)**

The template provides:

- a **landing page** with general information about a training, in the
  `landing/` folder;
- the **training instance**: the current time the training is given,
  with its overview, schedule, content and information pages, in the
  main folder of the repository;
- citation, archiving and discovery metadata (`CITATION.cff`,
  `.zenodo.json` and Bioschemas) generated from the same data files.

Everything is on the `main` branch, and what is on `main` is what is
online. There is only one training instance at a time: the current
one. When you give the training again, you update the training instance
on `main`, and its website replaces the previous one.

> [!IMPORTANT]
> **You only edit a few things:**
>
> 1. **`README.md`**: a few short sections, after replacing this README
>    with the [README template](docs/_template-README.md).
> 2. **`data/`**: the information about the training instance, such as
>    the description, dates, team and schedule.
> 3. **`content/`**: the training materials, one folder per module.
> 4. **`instructors/`**: notes for instructors: timing, preparation and
>    teaching notes for each module.
> 5. **`landing/data/`**: the information about the training as a
>    whole, for the landing page.
>
> Everything else (the website layout, styling and scripts) works as it
> is. `CITATION.cff` and `.zenodo.json` are generated automatically from
> the data files: do not edit them by hand.

## User Guide

New to the template? See the **[SciLifeLab Training Webpage Template User Guide](https://richelbilderbeek.github.io/scilifelab-training-template-user-guide/)**.

The User Guide provides step-by-step instructions for:

- creating your own copy of the template and previewing it on your computer;
- setting up the landing page;
- setting up the training instance and adding your materials;
- preparing your training materials for publication, citation, and reuse following FAIR principles.

## How publishing works

Every push to `main` publishes the website, usually within a few
minutes:

| What | Where in the repository | Published at |
|---|---|---|
| Landing page | `landing/` | the root of the website |
| Training instance | the main folder | the folder named after `website.instance` in `data/website.yml`, for example `/202706/` |

`website.instance` is the year and month of the training instance, as
YYYYMM. The landing page links to the training instance at that
address by itself. When you change `website.instance` for the next
training instance, the website of the previous one is removed.

Tags play no part in publishing. Use them only to give a version a
release number, for example to make a release on Zenodo.

## Setting up your training

When you start using the template for your own training:

1. In `landing/data/website.yml` and in `data/website.yml`, set
   `template: false`. This removes the template banners, and makes
   `CITATION.cff` and `.zenodo.json` describe your training instead of
   the template.
2. In `data/website.yml`, set `instance` to the year and month of your
   training instance as YYYYMM, for example `"202706"` for June 2027.
3. Replace this README with the [README template](docs/_template-README.md):
   copy the contents of `docs/_template-README.md` over `README.md`, and
   fill in the parts marked "Write this yourself". The other parts are
   filled in automatically from your data files.
4. Fill in the data files in `landing/data/` and `data/`, the content
   pages in `content/` and the instructor notes in `instructors/`.
5. Push to `main`. GitHub Actions publishes the landing page and the
   training instance, and updates the generated files.

You can then delete the `_template/` folder: it contains the citation
information of the template itself, which is only used while
`template` is `true`.

## The next training instance

When you give the training again, keep working on `main`:

1. In `data/website.yml`, set `instance` to the new year and month,
   for example `"202711"`.
2. In `data/course.yml`, under `reuse`, empty `version_doi` and
   `release_date`: they belong to the earlier training instance.
3. Update the data files, materials and instructor notes.
4. Push to `main`. The website of the new training instance replaces
   the previous one, and the landing page links to it.

## FAIRification: DOIs and Zenodo

Each training has one concept DOI, and every training instance you
archive on Zenodo is a new version of it, with its own version DOI.

1. **One-time setup:** a repository owner switches the repository on in
   the GitHub section of their Zenodo account.
2. Push your latest changes to `main`, and wait until GitHub Actions has
   updated the generated files.
3. On GitHub, create a release from `main`, with a new tag as its
   release number, for example `v2027.06.1`. Zenodo archives it and
   assigns a version DOI.
4. Add the DOIs and release date to `reuse` in `data/course.yml`:
   `doi` (the "Cite all versions" DOI, after the first release only),
   `version_doi` and `release_date`. Add `doi` and `release_date` to
   `landing/data/course.yml` too.

Never create a release while `website.instance` is the template's
example training instance, `"000000"`.

## Working locally

The website is built with [Quarto](https://quarto.org/).

After cloning the repository, create and activate the Python virtual
environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Preview the training instance with:

```bash
python scripts/preview.py
```

Preview the landing page with:

```bash
python scripts/preview_landing.py
```

Each builds the generated files, starts the preview, and updates it
whenever you save a data file. Stop it with Ctrl+C.

## Development and maintenance

Technical documentation for developers and maintainers of the template
is available in [`docs/_developer-SPEC.md`](docs/_developer-SPEC.md)
(the training instance) and [`docs/developer/`](docs/developer/) (the
landing page). This includes the architecture, validation, generated
files and deployment.

<!-- generated:contributors -->
## Contributors

| Name | Role | Author | ORCID | Affiliation |
|------|------|--------|-------|-------------|
| Ineke Luijten | Founder | Yes | [0000-0001-5768-275X](https://orcid.org/0000-0001-5768-275X) | SciLifeLab Training Hub |
| Nina Norgren | Founder | Yes | [0000-0002-3823-1555](https://orcid.org/0000-0002-3823-1555) | SciLifeLab Training Hub |
| Dimitris Panouris | Founder | Yes | [0009-0005-2282-2982](https://orcid.org/0009-0005-2282-2982) | SciLifeLab Training Hub |

Only authors are credited in the [citation](#citation), and as creators on Zenodo.
<!-- /generated:contributors -->

## Contributing to the template

We welcome feedback and contributions to the template itself, such as
bug reports, ideas for new features, and improvements to the layout,
scripts or documentation.

- **Report a problem or suggest an improvement:** open an issue in the
  [template repository](https://github.com/richelbilderbeek/scilifelab-training-template/issues).
- **Propose a change:** fork the
  [template repository](https://github.com/richelbilderbeek/scilifelab-training-template)
  and open a pull request against `main`.

The [CONTRIBUTING.md](CONTRIBUTING.md) file in this repository is part
of the template: it explains how to contribute to a **training** made
with the template, not to the template itself.

<!-- generated:citation -->
## Citation

If you use this software, please cite it as:

> Luijten, I.; Norgren, N.; Panouris, D. SciLifeLab Training Webpage Template. Version 1.0.0-alpha. https://richelbilderbeek.github.io/scilifelab-training-template/

Citation metadata is available in [CITATION.cff](CITATION.cff).
<!-- /generated:citation -->

## Licence

Unless otherwise stated, the SciLifeLab Training Webpage Template is
licensed under the
[Creative Commons Attribution 4.0 International (CC BY 4.0) licence](https://creativecommons.org/licenses/by/4.0/).
