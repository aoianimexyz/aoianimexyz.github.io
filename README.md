# АОИ — Promo Landing

Статичный лендинг для SEO-продвижения сайта [aoianime.xyz](https://aoianime.xyz/).

## Что внутри
- Чистый статичный сайт (HTML/CSS/JS), готов к деплою на **GitHub Pages**
- Модульная архитектура:
  - `assets/css/` — `base.css`, `layout.css`, `components.css`, `animations.css`
  - `assets/js/` — `main.js` + модули в `assets/js/modules/`
- Тёмная тема в стиле **Material You**
- Анимации: AOS (scroll reveal), VanillaTilt (tilt карточек), кастомные canvas-частицы, typing-эффект
- SEO: meta/OG/Twitter, JSON-LD (WebPage/SoftwareApplication/BreadcrumbList), семантическая разметка, `robots.txt`, `sitemap.xml`, `site.webmanifest`, `404.html`

## Деплой на GitHub Pages
1. Создай репозиторий и залей содержимое папки в ветку `main` (корень репозитория).
2. В GitHub: **Settings → Pages → Build and deployment**.
3. Source: **Deploy from a branch**.
4. Branch: `main` / `/ (root)`.
5. Сохрани — через минуту сайт будет доступен.

> После публикации замени URL в `sitemap.xml` и (при желании) добавь `<link rel="canonical">` на адрес твоего GitHub Pages.

## Локальный просмотр
Просто открой `index.html` в браузере или подними любой статичный сервер:

```bash
python3 -m http.server 8080
```
