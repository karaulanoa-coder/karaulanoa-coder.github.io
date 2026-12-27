# Сборка CSS

Стили сайта собираются Tailwind 3 в `assets/css/site.css`. Папка `_build` не публикуется (GitHub Pages пропускает папки с `_`).

После правок классов в HTML пересобрать из корня репозитория:

```
npx tailwindcss@3 -c _build/tailwind.config.js -i _build/input.css -o assets/css/site.css --minify
```

Иконки — встроенные SVG из Font Awesome Free 6 (лицензия CC BY 4.0), класс `fa-i`.

# Страницы из _build/content

Статьи (`blog/`), новости (`novosti/`) и страницы услуг (`uslugi/`) лежат в `_build/content/` как HTML-фрагменты с метаданными в первом комментарии `<!--meta {...} -->`. Разделы `/blog/`, `/novosti/` и `sitemap.xml` собираются сами.

Добавить новость или статью: положить файл в нужную папку и выполнить из корня

```
python3 _build/build.py
npx tailwindcss@3 -c _build/tailwind.config.js -i _build/input.css -o assets/css/site.css --minify
```

Поля meta: type (article | news | service), url, date (YYYY-MM-DD), title (до 60 знаков), h1, description (140–160), crumb, excerpt, tag, faq [[вопрос, ответ]], sources [[название, url]]. Для услуг ещё lead, price, price_value.
