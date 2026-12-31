"""Сборка страниц olegwald.com из _build/content/.

Каждый файл контента — HTML-фрагмент с метаданными в первом комментарии:
<!--meta {"type": "article", "url": "/blog/slug/", "title": "...", ...} -->

type: article | news | service. Разделы /blog/ и /novosti/ собираются сами.
Запуск из корня репозитория:  python3 _build/build.py
Потом пересобрать CSS (см. _build/README.md).
"""
import hashlib
import html
import json
import os
import re
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "_build" / "content"
SITE = "https://olegwald.com"
OG = f"{SITE}/assets/img/og-cover.png"
MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа",
          "сентября", "октября", "ноября", "декабря"]

TG_SVG = ('<svg class="fa-i" viewBox="0 0 496 512" aria-hidden="true"><path d="M248,8C111.033,8,0,119.033,0,256S111.033,504,'
          '248,504,496,392.967,496,256,384.967,8,248,8ZM362.952,176.66c-3.732,39.215-19.881,134.378-28.1,178.3-3.476,18.584-10.322,'
          '24.816-16.948,25.425-14.4,1.326-25.338-9.517-39.287-18.661-21.827-14.308-34.158-23.215-55.346-37.177-24.485-16.135-8.612-25,'
          '5.342-39.5,3.652-3.793,67.107-61.51,68.335-66.746.153-.655.3-3.1-1.154-4.384s-3.59-.849-5.135-.5q-3.283.746-104.608,69.142-'
          '14.845,10.194-26.894,9.934c-8.855-.191-25.888-5.006-38.551-9.123-15.531-5.048-27.875-7.717-26.8-16.291q.84-6.7,18.45-13.7,'
          '108.446-47.248,144.628-62.3c68.872-28.647,83.183-33.623,92.511-33.789,2.052-.034,6.639.474,9.61,2.885a10.452,10.452,0,0,1,'
          '3.53,6.716A43.765,43.765,0,0,1,362.952,176.66Z"/></svg>')

PERSON = {"@type": "Person", "@id": f"{SITE}/#person", "name": "Олег Вальд", "url": f"{SITE}/",
          "sameAs": ["https://t.me/olegwald"]}

NAV = [("Обо мне", "/#about", None), ("Услуги", "/uslugi/", "service"), ("Блог", "/blog/", "article"),
       ("Новости", "/novosti/", "news"), ("Контакты", "/#contact", None)]


def ru_date(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def esc(s):
    return html.escape(s, quote=True)


def header(active):
    links = "\n".join(
        f'                <a href="{u}" class="{"text-cyan-400" if k == active else "hover:text-cyan-400 transition-colors"}">{t}</a>'
        for t, u, k in NAV)
    mob = "\n".join(f'            <a href="{u}" class="block py-2 text-slate-300 hover:text-cyan-400">{t}</a>' for t, u, _ in NAV)
    return f'''    <header class="fixed top-0 left-0 right-0 z-50 glass-nav border-b border-slate-800/80">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between gap-4">
            <a href="/" class="flex items-center gap-3 group">
                <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 to-purple-600 flex items-center justify-center font-bold text-lg text-white shadow-lg shadow-cyan-500/20 group-hover:scale-105 transition-transform">О</div>
                <div>
                    <span class="font-extrabold text-lg tracking-tight bg-gradient-to-r from-white via-slate-200 to-cyan-400 bg-clip-text text-transparent">Олег Вальд</span>
                    <span class="block text-xs text-slate-400 font-medium">Copywriter &amp; Editor</span>
                </div>
            </a>
            <nav class="hidden md:flex items-center gap-7 text-sm font-medium text-slate-300">
{links}
            </nav>
            <div class="flex items-center gap-3">
                <a href="https://t.me/olegwald" target="_blank" rel="noopener" class="inline-flex items-center gap-2 bg-gradient-to-r from-cyan-500 to-blue-600 text-white px-5 py-2.5 rounded-xl font-semibold text-sm shadow-lg shadow-cyan-500/20 transition-all">{TG_SVG} <span class="hidden sm:inline">Telegram</span></a>
                <details class="md:hidden relative">
                    <summary class="list-none cursor-pointer px-3 py-2 rounded-lg border border-slate-700 text-slate-300 text-sm">Меню</summary>
                    <nav class="absolute right-0 mt-2 w-48 p-3 rounded-xl bg-cardBg border border-cardBorder shadow-xl">
{mob}
                    </nav>
                </details>
            </div>
        </div>
    </header>'''


FOOTER = f'''    <footer class="py-12 border-t border-slate-800/80 bg-darkBg text-slate-400 text-sm">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
            <span>Олег Вальд © 2026</span>
            <nav class="flex flex-wrap gap-5">
                <a href="/uslugi/" class="hover:text-cyan-400">Услуги</a>
                <a href="/blog/" class="hover:text-cyan-400">Блог</a>
                <a href="/novosti/" class="hover:text-cyan-400">Новости</a>
                <a href="/en/" class="hover:text-cyan-400">English</a>
                <a href="/politika/" class="hover:text-cyan-400">Конфиденциальность</a>
                <a href="https://t.me/olegwald" target="_blank" rel="noopener" class="hover:text-cyan-400">Telegram</a>
            </nav>
        </div>
    </footer>'''


def cta(text="Нужен текст, редактура или контент для сайта? Напишите — отвечу и назову цену."):
    return f'''            <section class="mt-16 p-8 sm:p-10 rounded-3xl bg-cardBg border border-cardBorder text-center">
                <h2 class="text-2xl sm:text-3xl font-extrabold text-white mb-3">Обсудим задачу</h2>
                <p class="text-slate-400 mb-6">{text}</p>
                <div class="flex flex-col sm:flex-row gap-4 justify-center">
                    <a href="https://t.me/olegwald" target="_blank" rel="noopener" class="inline-flex items-center justify-center gap-2 px-8 py-4 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-bold">{TG_SVG} Написать в Telegram</a>
                    <a href="/uslugi/" class="inline-flex items-center justify-center px-8 py-4 rounded-xl bg-darkBg border border-slate-700 hover:border-cyan-500/50 text-slate-200 font-semibold">Услуги и цены</a>
                </div>
            </section>'''


EN_NAV = [("Services", "/en/#main"), ("Contact", "https://t.me/olegwald"), ("Русский", "/")]


def to_en(h):
    """Шапка и подвал для английской страницы."""
    h = re.sub(r'(<nav class="hidden md:flex[^>]*>).*?(</nav>)', lambda m: m.group(1) + "".join(
        f'<a href="{u}" class="hover:text-cyan-400 transition-colors">{t}</a>' for t, u in EN_NAV) + m.group(2), h, flags=re.S)
    h = re.sub(r'(<nav class="absolute[^>]*>).*?(</nav>)', lambda m: m.group(1) + "".join(
        f'<a href="{u}" class="block py-2 text-slate-300 hover:text-cyan-400">{t}</a>' for t, u in EN_NAV) + m.group(2), h, flags=re.S)
    return h.replace(">О</div>", ">O</div>").replace("Олег Вальд", "Oleg Wald").replace("Меню", "Menu").replace('<a href="/" class="flex items-center gap-3 group">', '<a href="/en/" class="flex items-center gap-3 group">')


EN_FOOTER = '''    <footer class="py-12 border-t border-slate-800/80 bg-darkBg text-slate-400 text-sm">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
            <span>Oleg Wald © 2026</span>
            <nav class="flex flex-wrap gap-5">
                <a href="/" class="hover:text-cyan-400">Русская версия</a>
                <a href="/politika/" class="hover:text-cyan-400">Privacy</a>
                <a href="https://t.me/olegwald" target="_blank" rel="noopener" class="hover:text-cyan-400">Telegram</a>
            </nav>
        </div>
    </footer>'''


def page(meta, main, graph, active):
    en = meta.get("lang") == "en"
    url = SITE + meta["url"]
    og_type = "article" if meta["type"] in ("article", "news") else "website"
    extra = ""
    if og_type == "article":
        extra = f'\n    <meta property="article:published_time" content="{meta["date"]}">'
    head_extra = ""
    if en:
        head_extra += "".join(f'\n    <link rel="alternate" hreflang="{l}" href="{SITE}{u}">' for l, u in (("ru", "/"), ("en", "/en/"), ("x-default", "/")))
    if meta.get("noindex"):
        head_extra += '\n    <meta name="robots" content="noindex, follow">'
    ld = json.dumps({"@context": "https://schema.org", "@graph": [PERSON] + graph}, ensure_ascii=False, indent=2)
    return f'''<!DOCTYPE html>
<html lang="{'en' if en else 'ru'}" class="scroll-smooth">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{esc(meta["title"])}</title>
    <meta name="description" content="{esc(meta["description"])}">
    <link rel="canonical" href="{url}">{head_extra}
    <meta name="theme-color" content="#090d16">
    <link rel="icon" href="/favicon.ico" sizes="any">
    <link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png">
    <meta property="og:type" content="{og_type}">
    <meta property="og:site_name" content="{'Oleg Wald' if en else 'Олег Вальд'}">
    <meta property="og:locale" content="{'en_US' if en else 'ru_RU'}">
    <meta property="og:title" content="{esc(meta.get("og_title", meta["h1"]))}">
    <meta property="og:description" content="{esc(meta["description"])}">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{SITE + img_url(meta, "cover").replace("cover.webp", "og.jpg") if meta.get("slug_dir") and img_exists(meta, "cover") else OG}">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta name="twitter:card" content="summary_large_image">{extra}
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/assets/css/site.css">
    <script type="application/ld+json">
{ld}
    </script>
    <style>
        body {{ font-family: 'Inter', sans-serif; background-color: #090d16; color: #f8fafc; }}
        .glass-nav {{ background: rgba(9, 13, 22, 0.85); backdrop-filter: blur(12px); }}
    </style>
</head>
<body class="bg-darkBg text-slate-100 antialiased selection:bg-cyan-500 selection:text-black">
{to_en(header(active)) if en else header(active)}
    <main id="main" class="pt-32 pb-24 px-4 sm:px-6 lg:px-8">
{main}
    </main>
{EN_FOOTER if en else FOOTER}
<script defer src="/assets/js/site.js"></script>
</body>
</html>
'''


def crumbs(items):
    parts = []
    for i, (name, u) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<span class="text-slate-300">{esc(name)}</span>')
        else:
            parts.append(f'<a href="{u}" class="hover:text-cyan-400">{esc(name)}</a>')
    nav = ' <span class="mx-2">/</span> '.join(parts)
    ld = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}
    return f'            <nav class="text-sm text-slate-400 mb-6" aria-label="Хлебные крошки">{nav}</nav>', ld


def faq_block(faq):
    if not faq:
        return "", []
    items = "\n".join(
        f'''                    <details class="p-6 rounded-2xl bg-cardBg border border-cardBorder">
                        <summary class="font-bold text-white cursor-pointer">{esc(q)}</summary>
                        <p class="text-slate-400 mt-3">{a}</p>
                    </details>''' for q, a in faq)
    ld = {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}}
        for q, a in faq]}
    return f'''            <section class="mt-16">
                <h2 class="text-2xl sm:text-3xl font-extrabold tracking-tight mb-6">Частые вопросы</h2>
                <div class="space-y-4">
{items}
                </div>
            </section>''', [ld]


IMG_ROOT = ROOT / "assets" / "img" / "posts"


def img_file(meta, name):
    return IMG_ROOT / meta["slug_dir"] / f"{name}.webp"


def img_exists(meta, name):
    return bool(meta.get("slug_dir")) and img_file(meta, name).exists()


def img_url(meta, name):
    return f"/assets/img/posts/{meta['slug_dir']}/{name}.webp"


def add_images(meta):
    """Вставляет картинки 1 и 2 после подзаголовков, указанных в meta.images."""
    body = meta["body"]
    for i, im in enumerate(meta.get("images", []), start=1):
        if not img_exists(meta, str(i)):
            continue
        fig = (f'<figure class="post-figure"><img src="{img_url(meta, str(i))}" alt="{esc(im["alt"])}" loading="lazy" '
               f'width="1280" height="720"><figcaption>{esc(im.get("caption", ""))}</figcaption></figure>')
        m = re.search(r"(<h2>" + re.escape(im["after"]) + r".*?</h2>\s*<p>.*?</p>)", body, re.S)
        if m:
            body = body[:m.end()] + "\n" + fig + body[m.end():]
    return body


def read_all():
    out = []
    for p in sorted(CONTENT.rglob("*.html")):
        raw = p.read_text()
        m = re.match(r"\s*<!--meta\s+(\{.*?\})\s*-->\s*", raw, re.S)
        if not m:
            raise SystemExit(f"нет метаданных: {p}")
        meta = json.loads(m.group(1))
        meta["body"] = raw[m.end():]
        if meta["type"] in ("article", "news"):
            meta["slug_dir"] = meta["url"].strip("/").split("/")[-1].removesuffix(".html")
        out.append(meta)
    return out


def render_post(meta, section_name, section_url):
    c_html, c_ld = crumbs([("Главная", "/"), (section_name, section_url), (meta["crumb"], meta["url"])])
    f_html, f_ld = faq_block(meta.get("faq", []))
    label = "Новость" if meta["type"] == "news" else meta.get("tag", "Статья")
    upd = ""
    if meta.get("updated") and meta["updated"] != meta["date"]:
        upd = f' · обновлено <time datetime="{meta["updated"]}">{ru_date(meta["updated"])}</time>'
    sources = ""
    if meta.get("sources") and meta.get("show_sources"):
        lis = "\n".join(f'                    <li><a href="{esc(u)}" target="_blank" rel="noopener nofollow">{esc(t)}</a></li>'
                        for t, u in meta["sources"])
        sources = f'''            <section class="mt-10 text-sm text-slate-400">
                <h2 class="font-semibold text-slate-300 mb-2">Источники</h2>
                <ul class="list-disc pl-5 space-y-1 [&_a]:text-cyan-400 hover:[&_a]:text-cyan-300">
{lis}
                </ul>
            </section>'''
    body = add_images(meta)
    cover = ""
    if img_exists(meta, "cover"):
        cover = f'''            <figure class="mb-10 -mx-4 sm:mx-0"><img src="{img_url(meta, "cover")}" alt="{esc(meta.get("cover_alt", meta["h1"]))}" width="1280" height="720" class="w-full aspect-video object-cover sm:rounded-3xl border border-cardBorder" fetchpriority="high"></figure>'''
    main = f'''        <article class="max-w-3xl mx-auto">
{c_html}
            <span class="inline-block px-3 py-1 rounded-full bg-cyan-500/10 text-cyan-400 text-xs font-semibold uppercase tracking-wider mb-4">{esc(label)}</span>
            <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight mb-4">{esc(meta["h1"])}</h1>
            <p class="text-slate-400 text-sm mb-10">Олег Вальд · <time datetime="{meta["date"]}">{ru_date(meta["date"])}</time>{upd}</p>
{cover}
            <div class="prose-site">
{body}
            </div>
{sources}
{f_html}
{cta()}
        </article>'''
    art = {"@type": "NewsArticle" if meta["type"] == "news" else "Article", "headline": meta["h1"],
           "description": meta["description"], "image": SITE + img_url(meta, "cover").replace("cover.webp", "og.jpg") if img_exists(meta, "cover") else OG, "inLanguage": "ru", "datePublished": meta["date"],
           "dateModified": meta.get("updated", meta["date"]), "author": {"@id": f"{SITE}/#person"},
           "publisher": {"@id": f"{SITE}/#person"}, "mainEntityOfPage": SITE + meta["url"]}
    return page(meta, main, [art, c_ld] + f_ld, meta["type"])


def render_service(meta):
    en, bare = meta.get("lang") == "en", meta.get("bare")
    if en:
        c_html, c_ld = "", None
    elif bare:
        c_html, c_ld = crumbs([("Главная", "/"), (meta["crumb"], meta["url"])])
    else:
        c_html, c_ld = crumbs([("Главная", "/"), ("Услуги", "/uslugi/"), (meta["crumb"], meta["url"])])
    f_html, f_ld = faq_block(meta.get("faq", []))
    if en:
        f_html = f_html.replace("Частые вопросы", "Questions clients ask")
    cta_html = "" if bare else cta(meta.get("cta", "Расскажите о задаче в Telegram — отвечу и назову цену."))
    if en:
        cta_html = re.sub(r'\s*<a href="/uslugi/".*?</a>', "", cta_html, flags=re.S).replace("Обсудим задачу", "Tell me about the task").replace("Написать в Telegram", "Message me on Telegram")
    price = ""
    if meta.get("price"):
        price = f'''                <div class="inline-block px-6 py-4 rounded-2xl bg-cardBg border border-cyan-500/40 mb-10">
                    <div class="text-xs text-slate-400 uppercase tracking-wider font-semibold">{"Price" if en else "Стоимость"}</div>
                    <div class="text-2xl font-extrabold text-white">{esc(meta["price"])}</div>
                </div>'''
    main = f'''        <div class="max-w-4xl mx-auto">
{c_html}
            <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight mb-6">{esc(meta["h1"])}</h1>
            <p class="text-lg text-slate-300 leading-relaxed mb-8">{meta["lead"]}</p>
{price}
            <div class="prose-site">
{meta["body"]}
            </div>
{f_html}
{cta_html}
        </div>'''
    svc = {"@type": "Service", "name": meta["h1"], "url": SITE + meta["url"], "description": meta["description"],
           "provider": {"@id": f"{SITE}/#person"}, "inLanguage": "en" if en else "ru"}
    if meta.get("price_value"):
        svc["offers"] = {"@type": "Offer", "priceCurrency": "RUB", "priceSpecification": {
            "@type": "UnitPriceSpecification", "price": meta["price_value"], "priceCurrency": "RUB", "minPrice": meta["price_value"],
            "referenceQuantity": {"@type": "QuantitativeValue", "value": 1000, "unitText": "знаков"}}}
    return page(meta, main, ([] if bare else [svc]) + ([c_ld] if c_ld else []) + f_ld, None if en or bare else "service")


def render_index(kind, items):
    if kind == "article":
        meta = {"type": "index", "url": "/blog/", "title": "Блог о копирайтинге, SEO и iGaming-контенте | Олег Вальд",
                "h1": "Блог", "description": "Статьи о копирайтинге, SEO-текстах, редактуре и контенте для iGaming и арбитража трафика: практика без воды.",
                "lead": "Разборы о том, как писать, редактировать и заказывать тексты: для сайтов, продаж, iGaming и арбитража."}
        name = "Блог"
    else:
        meta = {"type": "index", "url": "/novosti/", "title": "Новости iGaming, арбитража и SEO для контента | Олег Вальд",
                "h1": "Новости", "description": "Короткие новости iGaming, арбитража трафика и поиска с выводом: что это значит для контента и SEO.",
                "lead": "Что меняется в iGaming, арбитраже и поиске — и что из этого следует для контента."}
        name = "Новости"
    c_html, c_ld = crumbs([("Главная", "/"), (name, meta["url"])])
    def thumb(m):
        if m.get("slug_dir") and img_exists(m, "cover"):
            return f'<img src="{img_url(m, "cover")}" alt="" loading="lazy" width="800" height="450" class="w-full aspect-video object-cover rounded-xl mb-5 border border-cardBorder">'
        return ""
    cards = "\n".join(f'''                <a href="{m["url"]}" class="block p-5 sm:p-6 rounded-2xl bg-cardBg border border-cardBorder hover:border-cyan-500/50 transition-all">
                    {thumb(m)}
                    <div class="text-xs text-slate-400 mb-3"><time datetime="{m["date"]}">{ru_date(m["date"])}</time>{" · " + esc(m["tag"]) if m.get("tag") else ""}</div>
                    <h2 class="text-xl font-bold text-white mb-3">{esc(m["h1"])}</h2>
                    <p class="text-slate-400 text-sm leading-relaxed">{esc(m["excerpt"])}</p>
                </a>''' for m in items)
    main = f'''        <div class="max-w-5xl mx-auto">
{c_html}
            <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight mb-4">{meta["h1"]}</h1>
            <p class="text-lg text-slate-400 mb-12">{meta["lead"]}</p>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
{cards}
            </div>
        </div>'''
    coll = {"@type": "CollectionPage", "name": meta["h1"], "url": SITE + meta["url"], "description": meta["description"],
            "hasPart": [{"@type": "Article", "headline": m["h1"], "url": SITE + m["url"]} for m in items]}
    return meta, page(meta, main, [coll, c_ld], kind)


# Страницы вне генератора, которые нужно показать в блоге (сейчас таких нет).
LEGACY = []


def write(url, text):
    # адреса вида /name.html (октябрьские статьи) сохраняются как есть
    out = ROOT / url.strip("/") if url.endswith(".html") else ROOT / url.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


def main():
    items = read_all()
    built = []
    for m in items:
        if m["type"] == "service":
            write(m["url"], render_service(m))
        elif m["type"] == "article":
            write(m["url"], render_post(m, "Блог", "/blog/"))
        elif m["type"] == "news":
            write(m["url"], render_post(m, "Новости", "/novosti/"))
        built.append(m)
    arts = sorted([m for m in items if m["type"] == "article"] + LEGACY, key=lambda m: m["date"], reverse=True)
    news = sorted([m for m in items if m["type"] == "news"], key=lambda m: m["date"], reverse=True)
    idx = []
    for kind, lst in (("article", arts), ("news", news)):
        meta, text = render_index(kind, lst)
        write(meta["url"], text)
        idx.append(meta["url"])
    # sitemap
    urls = [("/", "1.0"), ("/uslugi/", "0.9")] + [(u, "0.7") for u in idx]
    urls += [(m["url"], "0.9" if m["type"] == "service" else "0.8") for m in built if not m.get("noindex")]
    urls += [(m["url"], "0.8") for m in LEGACY]
    today = date.today().isoformat()
    lastmod = {m["url"]: m.get("updated", m.get("date", today)) for m in built + LEGACY}
    body = "\n".join(f"    <url><loc>{SITE}{u}</loc><lastmod>{lastmod.get(u, today)}</lastmod><priority>{p}</priority></url>"
                     for u, p in urls)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n')
    build_css_and_stamp()
    print("собрано:", len(built), "страниц +", idx)


def build_css_and_stamp():
    """Собирает CSS и ставит ?v=<хэш> во все ссылки на него, чтобы браузеры не держали старую версию."""
    tw = os.environ.get("TAILWIND", "npx --yes tailwindcss@3").split()
    subprocess.run(tw + ["-c", "_build/tailwind.config.js", "-i", "_build/input.css", "-o", "assets/css/site.css", "--minify"],
                   cwd=ROOT, check=True, capture_output=True)
    v = hashlib.md5((ROOT / "assets/css/site.css").read_bytes()).hexdigest()[:8]
    for f in ROOT.rglob("*.html"):
        if "_build" in f.parts or "node_modules" in f.parts:
            continue
        t = f.read_text()
        n = re.sub(r'href="/assets/css/site\.css(\?v=[0-9a-f]+)?"', f'href="/assets/css/site.css?v={v}"', t)
        if n != t:
            f.write_text(n)


if __name__ == "__main__":
    main()
