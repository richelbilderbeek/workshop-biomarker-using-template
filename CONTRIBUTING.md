# Contributing

Thank you for helping to improve this training. This guide explains how to
suggest changes to the training website and the training materials.

## How this repository is organised

Everything is on the `main` branch, and what is on `main` is what is online:
every change to `main` is published automatically. The website shows the
current training instance: the current time the training is given.

## Reporting a problem or suggesting an improvement

Open an issue in this repository. Describe what you found or what you would
like to change, and on which page, for example Module 2.

## Making a change

1. Fork the repository, or create a branch if you have write access.
2. Make your change.
3. Preview the website locally with `python scripts/preview.py`, and check
   the result in your browser.
4. Open a pull request against `main`, with a short description of the
   change.

Once your pull request is merged into `main`, your change is published
automatically.

## What to edit

- **Training information**, such as the title, description, dates,
  schedule, learning outcomes, team and licence: the data files in `data/`.
- **Training materials**: the `.qmd` pages in `content/`. They are plain
  Markdown, so no knowledge of the website code is needed.
- **Images, logos and photos**: the files in `img/`.
- **Layout and styling**: the scripts and the CSS. Changes here affect
  every page, so please describe them clearly in the pull request.

Do not edit the generated files: `CITATION.cff`, `.zenodo.json`, the parts of
`README.md` between `<!-- generated:... -->` markers, and anything in
`_generated/`. They are recreated from the data files every time the website
is rendered, so changes to them are lost. Edit the data files instead.

## Credit

The people behind the training are listed in `data/team.yml`, with their
roles: founders, training leads, instructors and contributors. Everyone
listed there is included as an author in the citation and in the Zenodo
record, unless `citation_author: false` is set for them.

If you contribute and would like to be credited, add yourself as a
`Contributor` in your pull request, or ask a training lead to add you.

## Licence

By contributing, you agree that your contributions are made available under
the licence of this repository. See [LICENSE](LICENSE.md).
