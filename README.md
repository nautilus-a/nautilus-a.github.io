# nautilus-a.github.io

Personal academic website for Sebin Lee.

## Project structure

```text
src/data/site.json                  Shared profile, publication, and award data
src/templates/index.html            Website layout template
src/templates/cv.html               Printable CV layout template
scripts/build.py                     Static HTML/PDF builder
index.html                           Generated GitHub Pages entry point
resources/cv/Sebin_Lee_CV.html      Generated printable CV
resources/cv/Sebin_Lee_CV.pdf       Generated downloadable CV
```

Edit `src/data/site.json` when content changes. Do not edit generated files
directly.

## Build

Generate the website and CV HTML:

```bash
python3 scripts/build.py
```

Generate the HTML files and PDF (requires Chrome or Chromium):

```bash
python3 scripts/build.py --pdf
```

## Local preview

Open the generated `index.html` directly in a browser. Local styles, scripts,
images, and the CV use paths relative to this file, so the same output works
with `file://` and GitHub Pages. Keep local asset paths in the template and
`src/data/site.json` relative to the generated root `index.html`.

External fonts, icons, and JavaScript libraries still require internet access.
The theme's search requires an HTTP server and a search index (`index.json`),
which this repository does not currently generate.
