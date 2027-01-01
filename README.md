# АОИ — Promo Landing

Статичный лендинг и сеть SEO-страниц для продвижения [aoianime.xyz](https://aoianime.xyz/).

## Что внутри
- Чистый статичный сайт (HTML/CSS/JS), готов к деплою на **GitHub Pages**
- Главная страница + 21 отдельный гайд под поисковые запросы (включая написания бренда `aoianime` / `аоианиме` и приложение Android / Android TV / Google TV) и хаб `/guides/`
- Модульная архитектура:
  - `assets/css/` — `base.css`, `layout.css`, `components.css`, `guides.css`, `animations.css`
  - `assets/js/` — `main.js` + модули в `assets/js/modules/`
  - `scripts/pages_data.py` — тексты SEO-страниц (единственный источник данных)
  - `templates/page.html` — общий шаблон страницы
  - `scripts/generate_pages.py` — генератор страниц, `sitemap.xml`, `llms.txt` и внутренних ссылок
   - `scripts/make_icons.py` — генератор PNG-иконок PWA из `assets/img/favicon.svg`
- Тёмная тема в стиле **Material You**
- Анимации: AOS (scroll reveal), VanillaTilt, canvas-частицы, typing-эффект
- SEO/GEO: meta/OG/Twitter, canonical, JSON-LD (`Organization`/`WebSite`/`WebPage`/`SoftwareApplication`/`Article`/`FAQPage`/`BreadcrumbList`/`HowTo`), ответ-первый контент, таблицы и пошаговые инструкции, `robots.txt` с доступом ИИ-краулеров, `llms.txt`, `sitemap.xml`, `site.webmanifest`, `404.html`
- IndexNow: ключевой файл в корне, `scripts/indexnow.py` (глобальная точка + напрямую `yandex.com/indexnow`) и `.github/workflows/indexnow.yml` (автоотправка изменённых URL при пуше, без Яндекс Вебмастера)
- `promotion/` — инструкция по выводу `aoianime.xyz` в топы и ИИ-ответы, готовый HTML/JSON-LD блок для основного сайта, панель замеров запросов

## Добавление новой SEO-страницы
1. Добавь запись в `PAGES` в `scripts/pages_data.py` (slug, title, description, h1, секции, FAQ, related).
2. Запусти генератор из корня проекта:
   ```bash
   python3 scripts/generate_pages.py
   ```
3. Страница, хаб гайдов, внутренние ссылки, `sitemap.xml` и `llms.txt` обновятся автоматически.

## Деплой на GitHub Pages
Репозиторий `aoianimexyz/aoianimexyz.github.io`, Pages включён из `main / (root)`.
Любой пуш в `main` автоматически публикуется на https://aoianimexyz.github.io/.

## Локальный просмотр
```bash
python3 -m http.server 8080
```
Затем открой http://127.0.0.1:8080/
