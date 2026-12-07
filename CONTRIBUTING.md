# Contributing

Thank you for helping to improve this training. This guide explains how to
suggest changes to the landing page, training instance pages and training
materials.

## How this repository is organised

Everything is on the `main` branch:

| Folder | What it contains |
|---|---|
| `landing/` | The landing page: the general information about the training, and a link to the current training instance |
| the main folder | The current training instance: the website and materials for the current time the training is given |

What is on `main` is what is online: every change to `main` is published
automatically.

## Reporting a problem or suggesting an improvement

Open an issue in this repository. Describe what you found or what you would
like to change, and where:

- for the landing page, say so;
- for the training instance, give the page, for example Module 2.

## Making a change

1. Fork the repository, or create a branch if you have write access.
2. Make your change: in `landing/` for the landing page, or in the main
   folder for the training instance.
3. Preview the website locally, and check the result in your browser:
   `python scripts/preview.py` for the training instance, or
   `python scripts/preview_landing.py` for the landing page.
4. Open a pull request against `main`, with a short description of the
   change.

Once your pull request is merged into `main`, your change is published
automatically.

## What to edit

- **Training information**, such as the title, description, learning
  outcomes, team and licence: the data files. In `landing/data/`, these
  describe the training as a whole; in `data/`, the training instance,
  including its dates and schedule.
- **Training materials**: the `.qmd` pages in `content/`. They are plain
  Markdown, so no knowledge of the website code is needed.
- **Images and logos**: the files in `img/` and `landing/img/`.
- **Layout and styling**: the scripts and the CSS. Changes here affect
  every page, so please describe them clearly in the pull request.

Do not edit the generated files: `CITATION.cff`, `.zenodo.json`, the parts of
`README.md` between `<!-- generated:... -->` markers, and anything in
`_generated/` or `landing/_generated/`. They are recreated from the data
files every time the website is rendered, so changes to them are lost. Edit
the data files instead.

## Credit

The people behind the training are listed in two files:

- `landing/data/team.yml`: the founders and contributors of the training as
  a whole, shown on the landing page;
- `data/team.yml`: the team of the training instance. Everyone listed there
  is included as an author in the citation and in the Zenodo record, unless
  `citation_author: false` is set for them.

If you contribute and would like to be credited, add yourself as a
`Contributor` in your pull request, or ask a training lead to add you.

## Licence

By contributing, you agree that your contributions are made available under
the licence of this repository. See [LICENSE](LICENSE.md).
