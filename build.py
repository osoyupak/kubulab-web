"""Build the Kubulab site from content files using Python's standard library."""
from datetime import date
from html import escape
from os import environ
from pathlib import Path
from shutil import copytree, rmtree
from xml.etree.ElementTree import Element, ElementTree, SubElement, indent
import json
import re

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / 'content'
DIST = ROOT / 'dist'
SITE_BASE_PATH = environ.get('SITE_BASE_PATH', '').rstrip('/')
SITE_ORIGIN = environ.get('SITE_ORIGIN', '').rstrip('/')
INDEXABLE = SITE_ORIGIN == 'https://kubulab.com' and not SITE_BASE_PATH
NAV = [('home', '/'), ('about', '/about-us/'), ('works', '/works/'), ('publishing', '/publishing/'), ('blog', '/blog/'), ('contact', '/contact/')]
PREFIX = {'en': '', 'tr': '/tr'}
MONTHS = {
    'en': 'January February March April May June July August September October November December'.split(),
    'tr': 'Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split(),
}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def records(section, language):
    entries = []
    for file in (CONTENT / section).glob('*/index.json'):
        entry = read_json(file)
        if file.parent.name != entry['slug']:
            raise ValueError(f'Slug must match folder name: {file}')
        entry['url'] = ('/portfolio/' if section == 'projects' else '/') + entry['slug'] + '/'
        suffix = '.tr' if language == 'tr' else ''
        if suffix:
            entry.update(read_json(file.with_name(f'index{suffix}.json')))
        entry['body'] = file.with_name(f'body{suffix}.html').read_text(encoding='utf-8')
        entries.append(entry)
    return entries


TRANSLATIONS = read_json(CONTENT / 'interface.json')
pages = {}


def local_path(route, language):
    return PREFIX[language] + route


def language_url(route, language):
    path = local_path(route, language)
    return SITE_ORIGIN + SITE_BASE_PATH + path if SITE_ORIGIN else path


def format_date(value, language, abbreviated=False):
    day = date.fromisoformat(value)
    month = MONTHS[language][day.month - 1]
    return f'{day.day} {month[:3] if abbreviated else month} {day.year}'


def project_date(value, language):
    month, space, remaining = value.partition(' ')
    if month not in MONTHS['en']:
        return value
    return MONTHS[language][MONTHS['en'].index(month)] + space + remaining


def esc(value):
    return escape(str(value), quote=True)


def img(src, alt='', eager=False, css=''):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    css_class = f' class="{css}"' if css else ''
    return f'<img{css_class} src="{esc(src)}" alt="{esc(alt)}" {loading} decoding="async">'


def link(label, url, css=''):
    return f'<a class="{css}" href="{esc(url)}">{esc(label)}</a>'




def page_intro(title, intro=''):
    description = f'<p>{esc(intro)}</p>' if intro else ''
    return f'<header class="frame page-intro"><h1>{esc(title)}</h1>{description}</header>'


def project_card(p):
    cats = esc(', '.join(p['categories']))
    return f'''<article class="work-card" data-genres="{esc('|'.join(p['categories']))}">
  <a href="{p['url']}"><div class="work-image">{img(p['image'])}</div>
  <div class="work-caption"><h3>{esc(p['title'])}</h3><p>{cats}</p></div></a>
</article>'''


def render_edition(language):
    alternate = 'tr' if language == 'en' else 'en'
    suffix = '.tr' if language == 'tr' else ''
    site = read_json(CONTENT / 'site.json')
    if suffix:
        translated = read_json(CONTENT / f'site{suffix}.json')
        site.update({key: value for key, value in translated.items() if key not in {'homeFeatures', 'playkubu'}})
        site['playkubu'].update(translated['playkubu'])
        site['homeFeatures'] = [
            {**feature, **labels}
            for feature, labels in zip(site['homeFeatures'], translated['homeFeatures'], strict=True)
        ]
    projects = sorted(records('projects', language), key=lambda item: item['order'])
    posts = sorted(records('posts', language), key=lambda item: item['date'], reverse=True)
    content_routes = {'/404.html', *(url for _, url in NAV)} | {item['url'] for item in [*projects, *posts]}
    t = TRANSLATIONS[language].__getitem__

    def nav(active):
        return ''.join(
            f'<a href="{url}"' + (' aria-current="page"' if url == active else '') + f'>{esc(t(label))}</a>'
            for label, url in NAV
        )


    def write(route, title, markup, *, active='', description=None):
        localized_route = local_path(route, language)
        alternate_route = local_path(route, alternate)
        if localized_route in pages:
            raise ValueError(f'Duplicate route {route}')
        title = f'{title} | Kubulab' if title else f'Kubulab | {t("tagline")}'
        def localize_link(match):
            url = match[1]
            path = url.split('#', 1)[0].split('?', 1)[0]
            return f'href="{local_path(url, language) if path in content_routes else url}"'

        markup = re.sub(r'href="(/[^"]*)"', localize_link, markup)
        navigation = re.sub(r'href="(/[^"]*)"', localize_link, nav(active))
        home_url = local_path('/', language)
        if INDEXABLE and route != '/404.html':
            indexing = f'<link rel="canonical" href="{esc(language_url(route, language))}">'
        else:
            indexing = '<meta name="robots" content="noindex">'
        pages[localized_route] = f'''<!doctype html>
<html lang="{language}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{esc(description or site['intro'])}">
  {indexing}
  <link rel="alternate" hreflang="en" href="{language_url(route, 'en')}">
  <link rel="alternate" hreflang="tr" href="{language_url(route, 'tr')}">
  <link rel="icon" href="{esc(site['favicon'])}">
  <link rel="stylesheet" href="/style.css">
  <link rel="stylesheet" href="/studio.css">
  <script src="/site.js" defer></script>
  <title>{esc(title)}</title>
</head>
<body class="{"home-page" if route == "/" else "inside-page"}">
  <a class="skip" href="#main">{esc(t("skip"))}</a>
  <header class="masthead"><div class="frame bar">
    <a class="brand" href="{home_url}">{img(site['logo'], '', True)}<span>Kubulab</span></a>
    <nav aria-label="{esc(t('navigation'))}">{navigation}</nav>
    <div class="header-actions">
      <a class="language-switch" href="{alternate_route}" lang="{alternate}" hreflang="{alternate}"
         aria-label="{esc(TRANSLATIONS[alternate]['languageName'])}">{alternate.upper()}</a>
    </div>
  </div></header>
  <main id="main">{markup}</main>
  <footer><div class="frame footer-main">
    <div><a class="brand" href="{home_url}">{img(site['logo'])}<span>Kubulab</span></a><p>{esc(t("tagline"))} · {esc(t("city"))}</p></div>
    <div class="footer-links">
      {link(t('email'), 'mailto:' + site['email'])}
      {link('Instagram', site['instagram'])}
      {link(t('publishing'), local_path('/publishing/', language))}
    </div>
  </div><div class="frame copyright">© Kubulab</div></footer>
</body>
</html>'''


    def post_card(post, summary=False):
        when = format_date(post['date'], language, abbreviated=True)
        intro = f'<p>{esc(post["summary"])}</p>' if summary else ''
        return f'''<article class="blog-card">
      <a href="{post['url']}"><div class="blog-image">{img(post['image'])}</div>
      <div class="blog-caption"><p class="meta"><time datetime="{post['date']}">{when}</time> · {esc(', '.join(post['categories']))}</p>
      <h3>{esc(post['title'])}</h3>{intro}</div></a>
    </article>'''


    projects_by_slug = {project['slug']: project for project in projects}
    headline, headline_accent = site["headline"]
    featured = [site['playkubu'], *(projects_by_slug[slug] for slug in site['heroProjects'])]
    def hero_slide(project, index):
        description = project.get('description', ', '.join(project.get('categories', [])))
        action = project.get('action', t('viewProject'))
        css = 'hero-media hero-promo' if 'action' in project else 'hero-media'
        character = ''
        if 'character' in project:
            character = f'<span class="hero-character">{img(project["character"], eager=index == 0)}</span>'
        return f'''<a href="{esc(project['url'])}" class="{css}"{'' if index == 0 else ' hidden'}>
      {img(project['cover'], eager=index == 0, css='visual-main')}
      {character}
      <span class="hero-caption"><strong>{esc(project['title'])}</strong><span>{esc(description)}</span><span class="hero-promo-action">{esc(action)}</span></span>
    </a>'''

    slides = ''.join(hero_slide(project, index) for index, project in enumerate(featured))
    indicators = '<span data-active></span>' + '<span></span>' * (len(featured) - 1)
    home_projects = [projects_by_slug[slug] for slug in site['homeProjects']]
    services = ''.join(f'<article><h3>{esc(item["title"])}</h3><p>{esc(item["description"])}</p></article>' for item in site['services'])
    features = ''.join(
        f'<article class="feature"><div class="feature-image">{img(item["image"])}</div><div class="feature-copy">'
        f'<h3>{esc(item["title"])}</h3><p>{esc(item["description"])}</p>{link(item["label"], item["url"], "text-link")}</div></article>'
        for item in site['homeFeatures']
    )
    write('/', '', f'''
<section class="hero"><div class="frame hero-grid">
  <div class="hero-copy">
    <div><p class="eyebrow">{esc(t("tagline"))} · {esc(t("city"))}</p>
      <h1>{esc(headline)} <span>{esc(headline_accent)}</span></h1>
    </div>
    <div class="hero-aside"><p class="hero-intro">{esc(site['intro'])}</p>
      <div class="actions">{link(t("explore"), '/works/', 'button')}{link(t("aboutKubulab"), '/about-us/', 'text-link')}</div>
    </div>
  </div>
  <div class="hero-slider" role="region" aria-label="{esc(t("featured"))}" aria-roledescription="{esc(t("carousel"))}">
    <div class="hero-slides">{slides}</div>
    <div class="hero-controls" hidden>
      <button type="button" class="hero-step" data-step="-1" aria-label="{esc(t("previous"))}"></button>
      <div class="hero-dots" aria-hidden="true">{indicators}</div>
      <button type="button" class="hero-step" data-step="1" aria-label="{esc(t("next"))}"></button>
    </div>
    <p class="sr-only hero-status" aria-live="polite" aria-atomic="true"></p>
  </div>
</div></section>
<section class="frame section home-works">
  <header class="section-head"><h2>{esc(t("selected"))}</h2>{link(t("allProjects"), '/works/', 'text-link')}</header>
  <div class="work-grid">{''.join(map(project_card, home_projects))}</div>
</section>
<section class="services"><div class="frame section">
  <header class="section-head"><h2>{esc(t("services"))}</h2></header>
  <div class="service-grid">{services}</div>
</div></section>
<section class="frame section home-features"><header class="section-head"><h2>{esc(t("publishingPlay"))}</h2></header>
  <div class="feature-grid">{features}</div>
</section>
<section class="frame section latest">
  <header class="section-head"><h2>{esc(t("latest"))}</h2>{link(t("allPosts"), '/blog/', 'text-link')}</header>
  <div class="blog-grid">{''.join(map(post_card, posts[:3]))}</div>
</section>''', active='/')

    filters = sorted(set(c for item in projects for c in item['categories']))
    buttons = ''.join(f'<button type="button" data-filter="{esc(c)}" aria-pressed="false">{esc(c)}</button>' for c in filters)
    write('/works/', t("works"), page_intro(t("ourWork"), t("worksIntro")) + f'''
<section class="frame section listing">
  <h2 class="sr-only">{esc(t("projectArchive"))}</h2>
  <div class="filters" aria-label="{esc(t("filter"))}" hidden>
    <button type="button" data-filter="" aria-pressed="true">{esc(t("allProjects"))}</button>{buttons}
  </div><p id="filter-status" class="sr-only" aria-live="polite"
     data-single="{esc(t('singleProject'))}" data-many="{esc(t('manyProjects'))}"></p>
  <div class="work-grid">{''.join(map(project_card, projects))}</div>
</section>''', active='/works/')

    write('/about-us/', t("about"), page_intro(t("aboutKubulab"), site['aboutIntro']) + f'''
<section class="frame about-grid">
  <div class="prose"><h2>{esc(t("history"))}</h2>{(CONTENT / f'pages/about{suffix}.html').read_text(encoding='utf-8')}</div>
  <div class="about-image">{img(site['aboutImage'], t("aboutAlt"))}</div>
</section>''', active='/about-us/')

    publishing = read_json(CONTENT / 'publishing.json')

    def book_card(book):
        details = [t('printedLanguage'), t('pageCount').format(pages=book['pages'])]
        if 'isbn' in book:
            details.append(f"ISBN {book['isbn']}")
        project = link(t('bookProject'), book['project'], 'text-link') if 'project' in book else ''
        return f'''<article class="book-card">
      <div class="book-cover">{img(book['image'], book['title'])}</div>
      <div class="book-info">
        <p class="meta">{esc(book['author'])}</p>
        <h3>{esc(book['title'])}</h3>
        <p>{esc(book['description'][language])}</p>
        <p class="meta">{esc(' · '.join(details))}</p>
        <div class="book-links">{link(t('bookstore'), book['url'], 'button')}{project}</div>
      </div>
    </article>'''

    publishing_title = publishing['title'][language]
    publishing_intro = publishing['intro'][language]
    write('/publishing/', publishing_title, page_intro(publishing_title, publishing_intro) + f'''
<section class="frame section listing">
  <header class="section-head"><h2>{esc(t('books'))}</h2></header>
  <div class="book-grid">{''.join(map(book_card, publishing['books']))}</div>
</section>''', active='/publishing/', description=publishing_intro)

    address = '<br>'.join(map(esc, site['address']))
    write('/contact/', t("contact"), page_intro(t("getInTouch")) + f'''
<section class="frame contact-grid">
  <div><h2>{esc(t("email"))}</h2><a href="mailto:{esc(site['email'])}">{esc(site['email'])}</a></div>
  <div><h2>{esc(t("findUs"))}</h2><address>{address}</address>{link(t("directions"), site['map'], 'text-link')}</div>
</section>''', active='/contact/')

    write('/blog/', t("blog"), page_intro(t("blog"), t("blogIntro")) + f'''
<section class="frame section listing"><h2 class="sr-only">{esc(t("allPosts"))}</h2>
  <div class="blog-grid">{''.join(post_card(post, True) for post in posts)}</div>
</section>''', active='/blog/')

    for project in projects:
        gallery = ''.join(
            f'<a class="gallery-image" href="{esc(src)}">{img(src, t("projectImage").format(title=project["title"], number=i))}</a>'
            for i, src in enumerate(project['gallery'], 1)
        )
        client = (
            f'<p class="project-client"><strong>{esc(t("client"))}</strong> {esc(project["client"])}</p>'
            if project.get("client", "").strip("–- ") else ""
        )
        video = ''
        if project.get('video'):
            video = link(t("watchVideo"), project['video'].split('?')[0].replace('www.youtube-nocookie.com/embed/', 'www.youtube.com/watch?v='), 'button')
        write(project['url'], project['title'], f'''
<article>
  <header class="frame detail-head">
    {link(t("allProjects"), '/works/', 'text-link')}
    <h1>{esc(project['title'])}</h1>
    <p class="meta">{esc(', '.join(project['categories']))} · {esc(project_date(project['date'], language))}</p>
  </header>
  <div class="frame detail-cover">{img(project['cover'], project['title'], True)}</div>
  <div class="frame detail-grid">
    <div class="prose">{client}{project['body']}<div class="detail-actions">{video}</div></div>
    <div class="gallery" aria-label="{esc(t("gallery"))}">{gallery}</div>
  </div>
</article>''', active='/works/')

    for post in posts:
        when = format_date(post['date'], language)
        write(post['url'], post['title'], f'''
<article>
  <header class="frame detail-head article-head">
    {link(t("allPosts"), '/blog/', 'text-link')}
    <p class="meta"><time datetime="{post['date']}">{when}</time> · {esc(', '.join(post['categories']))}</p>
    <h1>{esc(post['title'])}</h1>
  </header>
  <div class="frame detail-cover post-cover">{img(post['image'], post['imageAlt'], True)}</div>
  <div class="frame prose story">{post['body']}</div>
</article>''', active='/blog/', description=post['summary'])

    write('/404.html', t("notFound"), page_intro(t("notFound")) + f'<div class="frame section">{link(t("backHome"), "/", "button")}</div>')


for language in PREFIX:
    render_edition(language)

if DIST.exists():
    rmtree(DIST)
copytree(ROOT / 'public', DIST)
for route, markup in pages.items():
    path = DIST / route.strip('/')
    path = path if route.endswith('.html') else path / 'index.html'
    path.parent.mkdir(parents=True, exist_ok=True)
    if SITE_BASE_PATH:
        markup = re.sub(r'\b(href|src)="/(?!/)', lambda m: f'{m[1]}="{SITE_BASE_PATH}/', markup)
    path.write_text(markup, encoding='utf-8')
if INDEXABLE:
    sitemap = Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for route in sorted(pages):
        if not route.endswith('/404.html'):
            SubElement(SubElement(sitemap, 'url'), 'loc').text = SITE_ORIGIN + route
    indent(sitemap, space='  ')
    ElementTree(sitemap).write(DIST / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    (DIST / 'robots.txt').write_text(
        f'User-agent: *\nDisallow:\nSitemap: {SITE_ORIGIN}/sitemap.xml\n',
        encoding='utf-8',
    )

print(f'Built {len(pages)} pages in {DIST}')
