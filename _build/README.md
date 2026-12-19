# Сборка CSS

Стили сайта собираются Tailwind 3 в `assets/css/site.css`. Папка `_build` не публикуется (GitHub Pages пропускает папки с `_`).

После правок классов в HTML пересобрать из корня репозитория:

```
npx tailwindcss@3 -c _build/tailwind.config.js -i _build/input.css -o assets/css/site.css --minify
```

Иконки — встроенные SVG из Font Awesome Free 6 (лицензия CC BY 4.0), класс `fa-i`.
