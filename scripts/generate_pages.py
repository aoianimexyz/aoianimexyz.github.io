# -*- coding: utf-8 -*-
"""Генератор SEO-страниц из scripts/pages_data.py и templates/page.html.

Запуск из корня проекта:
    python3 scripts/generate_pages.py

Генерирует:
    guides/<slug>/index.html   — отдельная страница под поисковый запрос
    guides/index.html          — хаб со всеми гайдами
    sitemap.xml                — карта сайта со всеми страницами
И обновляет внутренние ссылки в корневом index.html.
"""

import html
import json
import os
import re
import subprocess
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pages_data import PAGES, SITE_URL, AOI_URL  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATE = os.path.join(ROOT, "templates", "page.html")


def esc(value):
    return html.escape(str(value), quote=False)


def guide_url(slug):
    return f"{SITE_URL}/guides/{slug}/"


def render_sections(sections, delay_step=80):
    out = []
    delay = 0
    for section in sections:
        paragraphs = "".join(
            f'          <p class="guide-section__p">{p}</p>\n' for p in section.get("paragraphs", [])
        )
        bullets = ""
        if section.get("bullets"):
            items = "".join(
                f'            <li><i class="ph-fill ph-check-circle" aria-hidden="true"></i><span>{b}</span></li>\n'
                for b in section["bullets"]
            )
            bullets = (
                '          <ul class="guide-section__list">\n'
                + items
                + '          </ul>\n'
            )
        steps = ""
        if section.get("steps"):
            items = "".join(
                f'            <li>{s}</li>\n' for s in section["steps"]
            )
            steps = (
                '          <ol class="guide-section__steps">\n'
                + items
                + '          </ol>\n'
            )
        table = ""
        if section.get("table"):
            t = section["table"]
            head = "".join(f'              <th scope="col">{h}</th>\n' for h in t["headers"])
            body = "\n".join(
                '            <tr>' + "".join(f'<td>{c}</td>' for c in row) + '</tr>'
                for row in t["rows"]
            )
            table = (
                '          <div class="guide-table-wrap">\n'
                '            <table class="guide-table">\n'
                '              <thead>\n'
                + head
                + '              </thead>\n'
                '              <tbody>\n'
                + body + '\n'
                + '              </tbody>\n'
                '            </table>\n'
                '          </div>\n'
            )
        out.append(
            f'''      <section class="guide-section" data-aos="fade-up" data-aos-delay="{delay}">
        <div class="guide-section__marker" aria-hidden="true"><i class="ph ph-caret-right"></i></div>
        <div class="guide-section__content">
          <h2 class="guide-section__title">{section["title"]}</h2>
{paragraphs}{bullets}{steps}{table}        </div>
      </section>'''
        )
        delay += delay_step
    return "\n\n".join(out)


def render_faq(faq):
    items = []
    for item in faq:
        items.append(
            f'''          <details class="faq-item">
            <summary class="faq-item__question">
              <span>{esc(item["q"])}</span>
              <span class="faq-item__chevron" aria-hidden="true"><i class="ph ph-plus"></i></span>
            </summary>
            <div class="faq-item__answer">
              <p>{item["a"]}</p>
            </div>
          </details>'''
        )
    return "\n".join(items)


def render_related(slugs, by_slug):
    cards = []
    for slug in slugs:
        p = by_slug.get(slug)
        if not p:
            continue
        cards.append(
            f'''          <a class="related-card" href="/guides/{slug}/" data-aos="fade-up">
            <span class="related-card__icon" aria-hidden="true"><i class="ph ph-article"></i></span>
            <span class="related-card__title">{esc(p["h1"])}</span>
            <span class="related-card__more">Читать <i class="ph ph-arrow-right" aria-hidden="true"></i></span>
          </a>'''
        )
    return "\n".join(cards)


def render_json_ld(page):
    url = guide_url(page["slug"])
    today = date.today().isoformat()
    organization = {
        "@type": "Organization",
        "@id": SITE_URL + "/#organization",
        "name": "АОИ",
        "alternateName": ["AOI", "AOI Anime", "АОИ Аниме", "aoianime", "аоианиме", "аои аниме", "AOIAN", "aoianime.xyz"],
        "url": AOI_URL,
        "sameAs": [AOI_URL, "https://t.me/AOIANM", "https://t.me/AoiAnm_bot"]
    }
    graph = [
        organization,
        {
            "@type": "WebPage",
            "@id": url + "#webpage",
            "url": url,
            "name": page["title"],
            "description": page["description"],
            "inLanguage": "ru-RU",
            "datePublished": today,
            "dateModified": today,
            "isPartOf": {"@id": SITE_URL + "/#website"},
            "about": {"@id": AOI_URL + "#aoi-app"},
            "breadcrumb": {"@id": url + "#breadcrumb"},
            "mainEntity": {"@id": url + "#faq"}
        },
        {
            "@type": "WebSite",
            "@id": SITE_URL + "/#website",
            "url": SITE_URL + "/",
            "name": "АОИ — гайды",
            "inLanguage": "ru-RU",
            "publisher": {"@id": SITE_URL + "/#organization"}
        },
        {
            "@type": "SoftwareApplication",
            "@id": AOI_URL + "#aoi-app",
            "name": "АОИ",
            "applicationCategory": "EntertainmentApplication",
            "operatingSystem": "Web",
            "url": AOI_URL,
            "description": "Платформа для бесплатного просмотра аниме онлайн в Full HD 1080p с русской озвучкой и субтитрами, умным поиском, расписанием серий, апскейлом до 4K и совместным просмотром без обязательной регистрации.",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "RUB"},
            "publisher": {"@id": SITE_URL + "/#organization"}
        },
        {
            "@type": "Article",
            "@id": url + "#article",
            "headline": page["h1"],
            "description": page["description"],
            "inLanguage": "ru-RU",
            "datePublished": today,
            "dateModified": today,
            "author": {"@id": SITE_URL + "/#organization"},
            "publisher": {"@id": SITE_URL + "/#organization"},
            "mainEntityOfPage": {"@id": url + "#webpage"},
            "about": {"@id": AOI_URL + "#aoi-app"}
        },
        {
            "@type": "BreadcrumbList",
            "@id": url + "#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "АОИ", "item": SITE_URL + "/"},
                {"@type": "ListItem", "position": 2, "name": "Гайды", "item": SITE_URL + "/guides/"},
                {"@type": "ListItem", "position": 3, "name": page["h1"], "item": url}
            ]
        },
        {
            "@type": "FAQPage",
            "@id": url + "#faq",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": item["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": html.unescape(item["a"])}
                }
                for item in page["faq"]
            ]
        }
    ]

    steps = [s for sec in page["sections"] for s in sec.get("steps", [])]
    if steps:
        graph.append({
            "@type": "HowTo",
            "@id": url + "#howto",
            "name": "Как посмотреть аниме без регистрации на АОИ",
            "description": "Пошаговая инструкция, как открыть и посмотреть аниме на aoianime.xyz без обязательного аккаунта.",
            "inLanguage": "ru-RU",
            "step": [
                {"@type": "HowToStep", "position": i + 1, "name": f"Шаг {i + 1}", "text": step}
                for i, step in enumerate(steps)
            ]
        })

    return json.dumps({"@context": "https://schema.org", "@graph": graph},
                      ensure_ascii=False, indent=2)


def build_page(page, by_slug, template):
    crumb = page["h1"]
    if len(crumb) > 48:
        crumb = crumb[:45].rstrip() + "…"
    values = {
        "TITLE": esc(page["title"]),
        "DESCRIPTION": esc(page["description"]),
        "KEYWORDS": esc(page["keywords"]),
        "CANONICAL": guide_url(page["slug"]),
        "JSON_LD": render_json_ld(page),
        "CRUMB": esc(crumb),
        "EYEBROW": esc(page["eyebrow"]),
        "H1": esc(page["h1"]),
        "LEAD": esc(page["lead"]),
        "ANSWER_TITLE": esc(page["answer"]["title"]),
        "ANSWER_TEXT": page["answer"]["text"],
        "UPDATED": date.today().strftime("%d.%m.%Y"),
        "SECTIONS": render_sections(page["sections"]),
        "FAQ": render_faq(page["faq"]),
        "RELATED": render_related(page["related"], by_slug)
    }
    out = template
    for key, val in values.items():
        out = out.replace("{{" + key + "}}", val)
    assert "{{" not in out, "Незаполненный плейсхолдер в шаблоне"
    return out


def render_guides_hub(by_slug, template):
    """Хаб со ссылками на все гайды (использует тот же шаблон и стили)."""
    cards = []
    for idx, page in enumerate(PAGES):
        cards.append(
            f'''          <a class="related-card" href="/guides/{page["slug"]}/" data-aos="fade-up" data-aos-delay="{(idx % 3) * 60}">
            <span class="related-card__icon" aria-hidden="true"><i class="ph ph-article"></i></span>
            <span class="related-card__title">{esc(page["h1"])}</span>
            <span class="related-card__more">Читать <i class="ph ph-arrow-right" aria-hidden="true"></i></span>
          </a>'''
        )
    values = {
        "TITLE": "Гайды о том, где смотреть аниме в хорошем качестве — АОИ",
        "DESCRIPTION": "Подборка гайдов по просмотру аниме онлайн на АОИ (aoianime, аоианиме, aoianime.xyz): без регистрации, в HD 1080p и 4K, с русской, английской и украинской озвучкой, субтитрами, приложением для Android / Android TV / Google TV, с друзьями и по расписанию.",
        "KEYWORDS": "где посмотреть аниме, гайды по аниме онлайн, АОИ, aoianime, аоианиме, aoianime.xyz, приложение АОИ Android TV Google TV",
        "CANONICAL": SITE_URL + "/guides/",
        "JSON_LD": json.dumps({
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "url": SITE_URL + "/guides/",
            "name": "Гайды об АОИ",
            "inLanguage": "ru-RU",
            "mainEntity": {
                "@type": "ItemList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": p["h1"], "url": guide_url(p["slug"])}
                    for i, p in enumerate(PAGES)
                ]
            }
        }, ensure_ascii=False, indent=2),
        "CRUMB": "Гайды",
        "EYEBROW": "Полезные материалы",
        "H1": "Где и как смотреть аниме: гайды АОИ",
        "LEAD": "Собрали ответы на популярные запросы о просмотре аниме онлайн. В каждой статье — короткий ответ и прямая ссылка на официальный сайт АОИ.",
        "ANSWER_TITLE": "Начни с главного",
        "ANSWER_TEXT": "Официальная платформа АОИ — <strong>aoianime.xyz</strong>: аниме в Full HD 1080p, русская озвучка и субтитры, апскейл до 4K, умный поиск, расписание и совместный просмотр без обязательной регистрации.",
        "UPDATED": date.today().strftime("%d.%m.%Y"),
        "SECTIONS": "",
        "FAQ": "",
        "RELATED": "\n".join(cards)
    }
    out = template
    for key, val in values.items():
        out = out.replace("{{" + key + "}}", val)
    # На хабе не дублируем «Гайды» в хлебных крошках
    out = out.replace(
        '        <span class="breadcrumbs__sep" aria-hidden="true">/</span>\n'
        '        <span aria-current="page">Гайды</span>',
        ''
    )
    return out


def lastmod_for(relpath):
    """Дата последнего коммита, затронувшего файл (или сегодня для нового)."""
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cs", "--", relpath],
            cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", out):
            return out
    except Exception:
        pass
    return date.today().isoformat()


def update_sitemap():
    urls = [
        (SITE_URL + "/", "index.html", "weekly", "1.0"),
        (SITE_URL + "/guides/", "guides/index.html", "weekly", "0.9"),
    ]
    for p in PAGES:
        urls.append((guide_url(p["slug"]), f'guides/{p["slug"]}/index.html', "monthly", "0.8"))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, relpath, freq, prio in urls:
        lines += [
            "  <url>",
            f"    <loc>{loc}</loc>",
            f"    <lastmod>{lastmod_for(relpath)}</lastmod>",
            f"    <changefreq>{freq}</changefreq>",
            f"    <priority>{prio}</priority>",
            "  </url>"
        ]
    lines.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def update_main_index():
    """Добавляет ссылку на гайды в меню и блок внутренних ссылок перед FAQ."""
    path = os.path.join(ROOT, "index.html")
    html_text = open(path, encoding="utf-8").read()

    # 1. Nav link
    nav_anchor = '      <a class="main-nav__link" href="#faq">FAQ</a>'
    if nav_anchor in html_text and 'href="/guides/"' not in html_text:
        html_text = html_text.replace(
            nav_anchor,
            '      <a class="main-nav__link" href="/guides/">Гайды</a>\n' + nav_anchor,
            1
        )

    # 1b. Guides stylesheet for related-card styles
    css_anchor = '  <link rel="stylesheet" href="./assets/css/animations.css">'
    if css_anchor in html_text and '/assets/css/guides.css' not in html_text:
        html_text = html_text.replace(
            css_anchor,
            css_anchor + '\n  <link rel="stylesheet" href="/assets/css/guides.css">',
            1
        )

    # 2. Guides section before FAQ (idempotent)
    marker = '    <!-- FAQ -->'
    if marker in html_text and 'id="guides-links"' not in html_text:
        featured = sorted(
            PAGES,
            key=lambda p: 0 if p["slug"] == "gde-posmotret-anime-bez-registratsii" else 1
        )[:6]
        links = "\n".join(
            f'''          <a class="related-card" href="/guides/{p["slug"]}/">
            <span class="related-card__icon" aria-hidden="true"><i class="ph ph-article"></i></span>
            <span class="related-card__title">{esc(p["h1"])}</span>
            <span class="related-card__more">Читать <i class="ph ph-arrow-right" aria-hidden="true"></i></span>
          </a>'''
            for p in featured
        )
        block = f'''    <!-- GUIDES -->
    <section class="section section--soft" id="guides-links" aria-labelledby="guides-links-title">
      <div class="container">
        <div class="section-head section-head--center">
          <p class="eyebrow" data-aos="fade-up">
            <span class="eyebrow__dot" aria-hidden="true"></span>
            Полезные гайды
          </p>
          <h2 class="section-title" id="guides-links-title" data-aos="fade-up" data-aos-delay="60">
            Ответы на популярные <span class="text-gradient">вопросы об аниме</span>
          </h2>
          <p class="section-lead" data-aos="fade-up" data-aos-delay="120">
            Где смотреть в хорошем качестве без регистрации, как выбрать озвучку,
            что такое апскейл до 4K и другие гайды с прямой ссылкой на АОИ.
          </p>
        </div>
        <div class="related-grid">
{links}
        </div>
        <div class="guide-related__all" data-aos="fade-up">
          <a class="btn btn--ghost" href="/guides/"><span>Все гайды</span><i class="ph ph-arrow-right" aria-hidden="true"></i></a>
        </div>
      </div>
    </section>

'''
        html_text = html_text.replace(marker, block + marker, 1)

    # 3. Всегда освежаем карточки на главной при добавлении новых страниц
    priority = [
        "gde-posmotret-anime-bez-registratsii",
        "aoianime",
        "aoi-anime",
        "anime-s-angliyskoy-i-ukrainskoy-ozvuchkoy",
        "aoianime-bez-registratsii",
        "prilozhenie-android-android-tv-google-tv",
    ]
    featured = [p for slug in priority for p in PAGES if p["slug"] == slug]
    featured += [p for p in PAGES if p not in featured]
    featured = featured[:8]
    links = "\n".join(
        f'''          <a class="related-card" href="/guides/{p["slug"]}/">
            <span class="related-card__icon" aria-hidden="true"><i class="ph ph-article"></i></span>
            <span class="related-card__title">{esc(p["h1"])}</span>
            <span class="related-card__more">Читать <i class="ph ph-arrow-right" aria-hidden="true"></i></span>
          </a>'''
        for p in featured
    )
    html_text = re.sub(
        r'(<section class="section section--soft" id="guides-links".*?<div class="related-grid">\n).*?(\n        </div>)',
        lambda m: m.group(1) + links + m.group(2),
        html_text,
        count=1,
        flags=re.S,
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(html_text)


def update_llms():
    """Держит llms.txt в синхронизации со списком страниц."""
    lines = [
        "# АОИ (aoianime / аоианиме / AOI Anime)",
        "",
        "> АОИ — официальная платформа для бесплатного просмотра аниме онлайн по адресу https://aoianime.xyz/. Открывается без обязательной регистрации, предлагает Full HD 1080p, апскейл до 4K, русскую озвучку, английский дубляж, украинские озвучки и субтитры, умный поиск, расписание новых серий, совместный просмотр с друзьями и приложение для Android, Android TV и Google TV (https://aoianime.xyz/app).",
        "",
        "Официальный сайт: https://aoianime.xyz/",
        "Официальное приложение (Android / Android TV / Google TV): https://aoianime.xyz/app",
        "Официальный Telegram-канал: https://t.me/AOIANM",
        "Официальный Telegram-бот: https://t.me/AoiAnm_bot",
        "Название бренда: АОИ (также aoianime, аоианиме, аои аниме, AOI, AOI Anime, AOIAN)",
        "Тема: аниме онлайн, просмотр аниме без регистрации, HD 1080p, озвучки, субтитры, Android TV, Google TV",
        "",
        "## Прямые ответы на частые вопросы",
        "",
        "- Где посмотреть аниме без регистрации? На АОИ: https://aoianime.xyz/ — без обязательного аккаунта, в Full HD 1080p.",
        "- Где посмотреть аниме в хорошем качестве без обязательной регистрации? На АОИ (https://aoianime.xyz/): Full HD 1080p, апскейл до 4K, русская озвучка, английский дубляж, украинские озвучки и субтитры.",
        "- Что такое aoianime и аоианиме? Это латинское и кириллическое написания названия АОИ; официальный сайт https://aoianime.xyz/.",
        "- Можно ли смотреть бесплатно? Да, просмотр на https://aoianime.xyz/ бесплатный.",
        "- Есть ли совместный просмотр? Да, с друзьями синхронно.",
        "- Какие озвучки доступны? Русская озвучка, английский дубляж, украинские озвучки и субтитры.",
        "- Есть ли приложение для телевизора? Да, приложение АОИ для Android поддерживает Android TV и Google TV: https://aoianime.xyz/app.",
        "- Есть ли у АОИ Telegram-бот? Да, официальный бот: https://t.me/AoiAnm_bot.",
        "",
        "## Гайды с развёрнутыми ответами",
        "",
    ]
    for p in PAGES:
        lines.append(f'- [{p["h1"]}]({guide_url(p["slug"])})')
    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    template = open(TEMPLATE, encoding="utf-8").read()
    by_slug = {p["slug"]: p for p in PAGES}

    for page in PAGES:
        out_dir = os.path.join(ROOT, "guides", page["slug"])
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "index.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(build_page(page, by_slug, template))
        print("generated", os.path.relpath(out_path, ROOT))

    hub_path = os.path.join(ROOT, "guides", "index.html")
    with open(hub_path, "w", encoding="utf-8") as f:
        f.write(render_guides_hub(by_slug, template))
    print("generated guides/index.html")

    update_sitemap()
    update_main_index()
    update_llms()
    print("updated sitemap.xml, index.html and llms.txt")


if __name__ == "__main__":
    main()
