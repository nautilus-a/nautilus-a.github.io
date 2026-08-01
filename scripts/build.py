#!/usr/bin/env python3
"""Build the website and printable CV from src/data/site.json."""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "src/data/site.json"
INDEX_TEMPLATE = ROOT / "src/templates/index.html"
CV_TEMPLATE = ROOT / "src/templates/cv.html"
INDEX_OUTPUT = ROOT / "index.html"
CV_OUTPUT = ROOT / "resources/cv/Sebin_Lee_CV.html"
PDF_OUTPUT = ROOT / "resources/cv/Sebin_Lee_CV.pdf"
OWN_NAME = "Sebin Lee"
TEMPLATE_NOTICE = "<!-- Layout template. Shared content is replaced from src/data/site.json by scripts/build.py. -->\n"


def e(value: object, *, quote: bool = True) -> str:
    return html.escape(str(value), quote=quote)


def authors_html(publication: dict, tag: str) -> str:
    equal = set(publication.get("equal_contribution", []))
    rendered = []
    for name in publication["authors"]:
        value = e(name)
        if name == OWN_NAME:
            value = f"<{tag}>{value}</{tag}>"
        if name in equal:
            value += "*"
        rendered.append(value)
    if len(rendered) == 1:
        return rendered[0]
    return ", ".join(rendered[:-1]) + ", and " + rendered[-1]


def render_index_home(data: dict) -> str:
    profile = data["profile"]
    interests = []
    for item in data["research_interests"]:
        interests.append(f'''                <li>
                  <i class="fa-li fas {e(item["icon"])}"></i>
                  <div class="description">
                    <p class="course">{e(item["name"])}</p>
                    <p class="institution">{e(item["detail"])}</p>
                  </div>
                </li>''')

    education = []
    for item in data["education"]:
        institution = e(item["institution"])
        if item.get("advisor"):
            institution += f', Advisor: <a href="{e(item["advisor_url"])}">{e(item["advisor"])}</a>'
        extra = ""
        if item.get("extra"):
            extra = f'\n                    <p class="institution">{e(item["extra"]).replace("–", "-")}</p>'
        education.append(f'''                <li>
                  <i class="fa-li fas fa-graduation-cap"></i>
                  <div class="description">
                    <p class="course">{e(item["degree"])}</p>
                    <p class="institution">{institution}</p>
                    <p class="institution">{e(item["start"])} - {e(item["end"])}</p>{extra}
                  </div>
                </li>''')

    return f'''  <section id="home" class="home-section wg-about" style="padding: 30px 0 20px 0;">
    <div class="container">
      <div class="row">
        <div class="col-12 col-lg-4">
          <div id="profile">
            <img class="avatar avatar-circle" src="{e(profile["photo"])}" alt="Avatar">
            <div class="portrait-title">
              <h2>{e(profile["name"])}</h2>
              <h3>{e(profile["role"])}</h3>
              <h3><a href="{e(profile["affiliation_url"])}" target="_blank" rel="noopener"><span>{e(profile["affiliation"])}</span></a></h3>
            </div>
            <div>
              <br>
              <a href="{e(profile["scholar"])}"><b>Google Scholar</b></a>
              | <a href="{e(profile["github"])}"><b>GitHub</b></a>
              | <a href="{e(profile["cv_pdf"])}" download><b>CV</b></a>
              <br><br>
            </div>
          </div>
        </div>
        <div class="col-12 col-lg-8">
          <br>
          <p>
            I am a Ph.D. candidate in <a href="{e(profile["lab_url"])}">{e(profile["lab"])}</a>
            at KAIST advised by Prof. <a href="{e(profile["advisor_url"])}">{e(profile["advisor"])}</a>.
            {e(profile["summary"])}
          </p>
          <div class="row">
            <div class="col-12 col-md-6">
              <h3>Research Interests</h3>
              <ul class="ul-edu fa-ul">
{chr(10).join(interests)}
              </ul>
              <h3>Contact</h3>
              <ul class="ul-contact fa-ul">
                <li><i class="fa-li fas fa-envelope"></i><div class="description"><p class="course">{e(profile["email_display"])}</p></div></li>
                <li><i class="fa-li fas fa-map-marker"></i><div class="description"><p class="course">{e(profile["address"])}</p></div></li>
              </ul>
            </div>
            <div class="col-12 col-md-6">
              <h3>Education</h3>
              <ul class="ul-edu fa-ul">
{chr(10).join(education)}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>'''


def render_index_publications(data: dict) -> str:
    items = []
    for publication in data["publications"]:
        equal_note = ""
        if publication.get("equal_contribution"):
            equal_note = '                <p class="resources">*Equal contribution</p>\n'
        note = publication.get("website_note", publication.get("note"))
        note_html = ""
        if note:
            note_html = f'                <p class="resources"><a style="color:red">{e(note)}</a></p>\n'
        links = " ".join(
            f'<a href="{e(url)}">[{e(label)}]</a>'
            for label, url in publication.get("links", {}).items()
        )
        items.append(f'''            <li>
              <div class="img">
                <img src="{e(publication["image"])}" class="img-responsive" alt="{e(publication.get("image_alt", ""))}">
              </div>
              <div class="description">
                <p class="title">{e(publication["title"])}</p>
                <p class="authors">{authors_html(publication, "b")}<br /></p>
                <p class="venue">{e(publication["venue"])} <br></p>
{equal_note}{note_html}                <p class="resources">{links}</p>
              </div>
            </li>''')
    return f'''  <section id="papers" class="home-section wg-blank" style="padding: 20px 0 20px 0;">
    <div class="container">
      <div class="row">
        <div class="col-lg-12"><h1>Publications</h1></div>
        <div class="row">
          <ul class="ul-papers">
{chr(10).join(items)}
          </ul>
        </div>
      </div>
    </div>
  </section>'''


def render_index_awards(data: dict) -> str:
    items = []
    for award in data["awards"]:
        title = award.get("website_title", award["title"])
        organization = award.get("website_organization", award["organization"])
        year = e(award["year"]).replace("–", "-")
        items.append(f'            <li style="line-height:150%"><b>{e(title)}</b>, {e(organization)}, {year}</li>')
    return f'''  <section id="awards" class="home-section wg-papers" style="padding: 20px 0 20px 0;">
    <div class="container">
      <div class="row">
        <div class="col-lg-12">
          <h1>Awards &amp; Honors</h1>
          <ul>
{chr(10).join(items)}
          </ul>
        </div>
      </div>
    </div>
  </section>'''


def cv_publication_item(publication: dict) -> str:
    equal_note = ""
    if publication.get("equal_contribution"):
        equal_note = '        <span class="contribution">*Equal contribution</span>\n'
    note = publication.get("cv_note", publication.get("note"))
    note_html = f'        <span class="note">{e(note)}</span>\n' if note else ""
    links = "\n".join(
        f'          <a href="{e(url)}">{e(label)}</a>'
        for label, url in publication.get("links", {}).items()
    )
    links_html = f'''        <span class="links">
{links}
        </span>\n''' if links else ""
    venue = publication.get("cv_venue", publication["venue"])
    return f'''      <li class="publication">
        <span class="paper-title">{e(publication["title"])}.</span>
        <span class="authors">{authors_html(publication, "strong")}.</span>
        <span class="venue">{e(venue)}</span>
{equal_note}{note_html}{links_html}      </li>'''


def render_cv_body(data: dict) -> str:
    profile = data["profile"]
    interests = "\n".join(
        f'''      <div class="interest">
        <strong>{e(item.get("cv_name", item["name"]))}</strong>
        <span>{e(item["detail"][:1].upper() + item["detail"][1:])}</span>
      </div>'''
        for item in data["research_interests"]
    )
    education = []
    for item in data["education"]:
        details = []
        if not item.get("hide_degree_in_cv"):
            details.append(item.get("cv_degree", item["degree"]))
        if item.get("advisor"):
            details.append(f'Advisor: {item["advisor"]}')
        if item.get("extra"):
            details.append(item["extra"])
        detail_html = ""
        if details:
            detail_html = f'\n        <div class="education-detail">{e(" · ".join(details))}</div>'
        education.append(f'''      <div class="education">
        <div class="education-top">
          <span>{e(item["institution"])}</span>
          <span class="education-date">{e(item["start"])} – {e(item["end"])}</span>
        </div>{detail_html}
      </div>''')

    split_at = data["cv"]["first_page_publications"]
    first_page = "\n".join(cv_publication_item(p) for p in data["publications"][:split_at])
    second_page = "\n".join(cv_publication_item(p) for p in data["publications"][split_at:])
    awards = "\n".join(
        f'''      <li class="award">
        <span><strong>{e(item["title"])}</strong>, {e(item["organization"])}</span>
        <span class="award-year">{e(item["year"])}</span>
      </li>'''
        for item in data["awards"]
    )

    return f'''<body>
  <header>
    <div>
      <h1>{e(profile["name"])}</h1>
      <div class="role">{e(profile["role"])} · {e(profile["affiliation"])}</div>
    </div>
    <div class="contact">
      <div><a href="mailto:{e(profile["email"])}">{e(profile["email"])}</a> · {e(profile["cv_location"])}</div>
      <div>
        <a href="{e(profile["website"])}">Website</a> ·
        <a href="{e(profile["scholar"])}">Google Scholar</a> ·
        <a href="{e(profile["github"])}">GitHub</a>
      </div>
    </div>
  </header>

  <p class="summary">
    I am a Ph.D. candidate in the {e(profile["lab"])} at KAIST, advised by
    Prof. {e(profile["advisor"])}. {e(profile["summary"])}
  </p>

  <section>
    <h2>Research Interests</h2>
    <div class="interest-grid">
{interests}
    </div>
  </section>

  <section>
    <h2>Education</h2>
    <div class="education-list">
{chr(10).join(education)}
    </div>
  </section>

  <section>
    <h2>Publications</h2>
    <ol class="publications">
{first_page}
    </ol>
  </section>

  <section class="publication-continuation">
    <h2>Publications <small>(continued)</small></h2>
    <ol class="publications publications-continued">
{second_page}
    </ol>
  </section>

  <section>
    <h2>Awards &amp; Honors</h2>
    <ul class="awards">
{awards}
    </ul>
  </section>

  <div class="service-note">Curriculum Vitae · Last updated {e(data["cv"]["last_updated"])}</div>
</body>'''


def replace_section(document: str, section_id: str, replacement: str) -> str:
    pattern = rf'  <section id="{re.escape(section_id)}".*?</section>'
    output, count = re.subn(pattern, replacement, document, count=1, flags=re.DOTALL)
    if count != 1:
        raise RuntimeError(f"Could not find #{section_id} in the index template")
    return output


def write_if_changed(path: Path, content: str) -> None:
    content = content.rstrip() + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_html(data: dict) -> None:
    index = INDEX_TEMPLATE.read_text(encoding="utf-8")
    index = index.replace(TEMPLATE_NOTICE, "", 1)
    index = replace_section(index, "home", render_index_home(data))
    index = replace_section(index, "papers", render_index_publications(data))
    index = replace_section(index, "awards", render_index_awards(data))
    index = "<!-- Generated by scripts/build.py; edit src/data or src/templates instead. -->\n" + index
    write_if_changed(INDEX_OUTPUT, index)

    cv = CV_TEMPLATE.read_text(encoding="utf-8")
    cv = cv.replace(TEMPLATE_NOTICE, "", 1)
    cv_body = render_cv_body(data)
    cv, count = re.subn(r"<body>.*?</body>", cv_body, cv, count=1, flags=re.DOTALL)
    if count != 1:
        raise RuntimeError("Could not find <body> in the CV template")
    cv = "<!-- Generated by scripts/build.py; edit src/data or src/templates instead. -->\n" + cv
    write_if_changed(CV_OUTPUT, cv)


def build_pdf() -> None:
    browser = next(
        (path for name in ("google-chrome", "chromium", "chromium-browser") if (path := shutil.which(name))),
        None,
    )
    if not browser:
        raise RuntimeError("Chrome/Chromium is required to build the PDF")
    PDF_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cv-chrome-") as user_data_dir:
        command = [
            browser,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--user-data-dir={user_data_dir}",
            f"--print-to-pdf={PDF_OUTPUT}",
            CV_OUTPUT.resolve().as_uri(),
        ]
        subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also regenerate the PDF with Chrome/Chromium")
    args = parser.parse_args()
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    build_html(data)
    if args.pdf:
        build_pdf()
    print(f"built {INDEX_OUTPUT.relative_to(ROOT)}")
    print(f"built {CV_OUTPUT.relative_to(ROOT)}")
    if args.pdf:
        print(f"built {PDF_OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
