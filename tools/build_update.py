#!/usr/bin/env python3
# Applies the SEO fixes and adds the new blog posts to a copy of the live site.
# Usage: python3 -I build_update.py <backup_dir> <out_dir>
import sys, os, re, json, shutil, html, importlib.util

SRC, OUT = sys.argv[1], sys.argv[2]
TODAY, TODAY_TXT = '2026-12-12', 'December 12, 2026'
SITE = 'https://pierceautodetailing.com'
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT)
spec = importlib.util.spec_from_file_location('pc', os.path.join(os.path.dirname(__file__), 'posts_content.py'))
pc = importlib.util.module_from_spec(spec); spec.loader.exec_module(pc)
changed = set()

def rd(p): return open(os.path.join(OUT, p), encoding='utf-8').read()
def wr(p, s):
    full = os.path.join(OUT, p); os.makedirs(os.path.dirname(full) or '.', exist_ok=True)
    open(full, 'w', encoding='utf-8').write(s); changed.add(p)
def must(s, old, new, count=None):
    n = s.count(old)
    assert n and (count is None or n == count), (old[:80], n)
    return s.replace(old, new)
def page_path(url_path): return 'index.html' if url_path == '/' else url_path.strip('/') + '/index.html'

# ---------------------------------------------------------------- 1. titles and descriptions
TITLES = {
    '/': 'Auto Detailing in Sutherlin & Roseburg, OR | Pierce',
    '/blog/how-often-to-detail-your-car-in-oregon/': 'How Often to Detail a Car in Oregon | Pierce Auto Detailing',
}
DESCS = {
    '/': 'Owner-run auto detailing in Sutherlin, near Roseburg. Interior, exterior, full details and ceramic coating. Call or text (541) 580-4873.',
    '/services/': 'Full, interior and exterior detailing, paint correction and ceramic coating, done by hand in our Sutherlin shop. Honest quotes per vehicle.',
    '/services/exterior-detailing/': 'Two-bucket hand wash, iron and tar removal, wheels, tires, glass and jambs at our Sutherlin shop near Roseburg. Paint sealant add-on.',
    '/services/interior-detailing/': 'Interior detailing near Roseburg: deep vacuum, steam and leather care at our Sutherlin shop. Shampoo and pet hair removal add-ons.',
    '/services/full-detail/': 'Full car detail in Sutherlin, OR: hand wash, decontamination, wheels, full interior and leather care. Drop off in the morning.',
    '/services/paint-correction/': 'Paint correction near Roseburg: machine polishing that removes swirl marks, oxidation and light scratches. Measured and tested first.',
    '/services/ceramic-coating/': 'Ceramic coating applied and cured indoors in Sutherlin, a short drive from Roseburg. Proper prep for years of gloss and easier washes.',
    '/services/headlight-restoration/': 'Foggy, yellow headlights wet-sanded, polished and UV-sealed at our Sutherlin shop. Brighter at night and done in about an hour.',
    '/gallery/': 'Before and after detailing photos from our Sutherlin shop. Drag the sliders to compare real interiors, exteriors and paint work.',
    '/about/': 'Meet Caleb Pierce, owner of Pierce Auto Detailing in Sutherlin, OR. A one-man shop built on honest quotes and careful work.',
    '/service-area/': 'One shop just off I-5 in Sutherlin serving Roseburg, Oakland, Winston and Douglas County. Drive times and how drop-off works.',
    '/service-area/roseburg/': 'Roseburg drivers: our Sutherlin detail shop is about 20 minutes up I-5. Full, interior and exterior details. Call or text to book.',
    '/blog/': 'Straight car care answers from a working detail shop in Sutherlin, OR: how often to detail, washes vs. details and more.',
    '/blog/how-often-to-detail-your-car-in-oregon/': 'Rain, pollen, dust and wildfire ash all take a toll. A realistic, season-by-season detailing schedule for Oregon drivers.',
    '/blog/interior-vs-exterior-detailing/': 'Interior detail, exterior detail or both? How to tell what your vehicle needs and what each one actually includes.',
    '/blog/car-wash-vs-detail/': 'A car wash removes loose dirt. A detail deep-cleans and protects every surface. What each does and when a detail is worth it.',
    '/blog/keep-your-car-looking-new-between-details/': 'Simple habits that keep paint glossy and interiors clean between details: safe washing, the right products, mistakes to avoid.',
    '/blog/ceramic-coating-vs-wax/': 'Wax, sealant or ceramic coating? An honest comparison of how long each lasts, what each costs over time and who each suits.',
    '/contact/': 'Book a detail in Sutherlin, OR: call or text (541) 580-4873, or send a quote request with your vehicle and the service you need.',
}
for url, new in DESCS.items():
    p = page_path(url); s = rd(p)
    old = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
    for form in {old, html.escape(old, quote=True), html.escape(old, quote=False)}:
        s = s.replace(form, html.escape(new, quote=False) if '&' in form and form != old else new)
    if url in TITLES:
        oldt = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1))
        s = must(s, f'<title>{html.escape(oldt, quote=False)}</title>', f'<title>{html.escape(TITLES[url], quote=False)}</title>', 1)
        s = s.replace(f'"name":"{oldt}"', f'"name":"{TITLES[url]}"')
    wr(p, s)

# ---------------------------------------------------------------- 2. every page: Google profile in sameAs, review count 79
OLD_SAME = '"sameAs":["https://www.facebook.com/profile.php?id=100077238283389","https://www.instagram.com/pierce_auto_detailing/"]'
NEW_SAME = '"sameAs":["https://www.facebook.com/profile.php?id=100077238283389","https://www.instagram.com/pierce_auto_detailing/","https://maps.google.com/?cid=15246067079387775954"]'
REVIEW_SUBS = [('"reviewCount":77', '"reviewCount":79'), ('from 77 Google reviews', 'from 79 Google reviews'),
               ('77 customer reviews', '79 customer reviews'), ('77 reviews on Google', '79 reviews on Google'),
               ('>77</span> reviews', '>79</span> reviews')]
for root, _, files in os.walk(OUT):
    for f in files:
        if not f.endswith('.html'): continue
        p = os.path.relpath(os.path.join(root, f), OUT); s0 = s = rd(p)
        s = s.replace(OLD_SAME, NEW_SAME)
        for a, b in REVIEW_SUBS: s = s.replace(a, b)
        if s != s0: wr(p, s)

# ---------------------------------------------------------------- 3. homepage H1: spaces between the lines so the text reads correctly
s = rd('index.html')
s = must(s, '<span class="line"><span>One car a day.</span></span><span class="line accent"><span>Done right.</span></span><span class="sub">',
         '<span class="line"><span>One car a day.</span></span> <span class="line accent"><span>Done right.</span></span> <span class="sub">', 1)
wr('index.html', s)

# ---------------------------------------------------------------- 4. .htaccess: HSTS to one year, charset on every text response
s = rd('.htaccess')
s = must(s, '''  # HSTS starts at 5 minutes for launch, so an SSL problem can't lock visitors out for a year.
  # RAISE TO max-age=31536000 after one week of clean HTTPS (cert renews, no mixed-content or redirect issues).
  Header always set Strict-Transport-Security "max-age=300"''',
'''  # HSTS: one year. Raised on 2026-12-12 after seven weeks of clean HTTPS since launch on 2026-10-22.
  Header always set Strict-Transport-Security "max-age=31536000"''', 1)
s = must(s, 'Options -Indexes\n', 'Options -Indexes\nAddDefaultCharset UTF-8\n', 1)
wr('.htaccess', s)

# ---------------------------------------------------------------- 5. new blog posts, built on an existing post's template
pictures = {}
for root, _, files in os.walk(SRC):
    for f in files:
        if f.endswith('.html'):
            for m in re.finditer(r'<picture>.*?</picture>', open(os.path.join(root, f), encoding='utf-8').read(), re.S):
                n = re.search(r'/img/([a-z0-9-]+?)-\d+\.[0-9a-f]+\.avif', m.group(0))
                if n: pictures.setdefault(n.group(1), m.group(0))

def hero_picture(name, alt, sizes='(min-width: 1000px) 960px, 100vw', eager=True):
    p = pictures[name]
    p = re.sub(r'sizes="[^"]*"', f'sizes="{sizes}"', p)
    p = re.sub(r' alt="[^"]*"', f' alt="{html.escape(alt)}"', p)
    p = re.sub(r' (fetchpriority="high"|loading="lazy") decoding="async"', ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"', p)
    return p
def srcset(p, fmt): return re.search(rf'type="image/{fmt}" srcset="([^"]*)"', p).group(1)
def biggest_jpg(p): return re.search(r'<img src="([^"]+)"', p).group(1)
def jpg_800(p):
    for part in re.search(r'<img [^>]*srcset="([^"]*)"', p).group(1).split(', '):
        if '-800.' in part: return part.split(' ')[0]
    return biggest_jpg(p)

tpl = open(os.path.join(SRC, 'blog/car-wash-vs-detail/index.html'), encoding='utf-8').read()
biz = next(n for n in json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl, re.S).group(1))['@graph'] if n['@type'] == 'AutomotiveBusiness')
biz['sameAs'] = json.loads('{' + NEW_SAME + '}')['sameAs']
site_node = next(n for n in json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl, re.S).group(1))['@graph'] if n['@type'] == 'WebSite')
related_tpl = re.search(r'<aside class="article__related".*?</aside>', tpl, re.S).group(0)
related_items = {}
for src_page in ['blog/car-wash-vs-detail/index.html', 'blog/interior-vs-exterior-detailing/index.html', 'blog/ceramic-coating-vs-wax/index.html',
                 'blog/how-often-to-detail-your-car-in-oregon/index.html', 'blog/keep-your-car-looking-new-between-details/index.html']:
    for li in re.findall(r'<li><a href="/services/([a-z-]+)/">.*?</a></li>', open(os.path.join(SRC, src_page), encoding='utf-8').read(), re.S):
        pass
    for m in re.finditer(r'<li><a href="/services/([a-z-]+)/">.*?</a></li>', open(os.path.join(SRC, src_page), encoding='utf-8').read(), re.S):
        related_items.setdefault(m.group(1), m.group(0))
svc_short = {}
for m in re.finditer(r'"name":"([^"]+)","url":"https://pierceautodetailing.com/services/([a-z-]+)/"', tpl):
    svc_short[m.group(2)] = m.group(1)

def words(h): return len(re.sub(r'<[^>]+>', ' ', h).split())
new_cards = []
for post in pc.POSTS:
    url = f'{SITE}/blog/{post["slug"]}/'
    pic = hero_picture(post['image'], post['alt'])
    img_url = SITE + biggest_jpg(pic)
    faq_html = '<h2>Common questions</h2>\n' + '\n'.join(f'<h3>{html.escape(q, quote=False)}</h3>\n<p>{html.escape(a, quote=False)}</p>' for q, a in post['faqs'])
    body = post['body'].strip() + '\n\n' + faq_html
    wc = words(body); mins = max(2, round(wc / 230))
    for slug in post['related']:
        if slug not in related_items:
            raise SystemExit(f'no related card for {slug}: {sorted(related_items)}')
    related = re.sub(r'<ul>.*?</ul>', '<ul>' + ''.join(related_items[s] for s in post['related']) + '</ul>', related_tpl, flags=re.S)
    graph = {'@context': 'https://schema.org', '@graph': [
        biz, site_node,
        {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': post['meta_title'], 'description': post['description'],
         'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/#business'}, 'inLanguage': 'en-US',
         'primaryImageOfPage': {'@type': 'ImageObject', 'url': img_url}},
        {'@type': 'BlogPosting', '@id': url + '#article', 'headline': post['title'], 'description': post['description'], 'image': img_url,
         'datePublished': TODAY, 'dateModified': TODAY, 'wordCount': wc, 'author': {'@id': SITE + '/#business'},
         'publisher': {'@id': SITE + '/#business'}, 'mainEntityOfPage': {'@id': url + '#webpage'},
         'isPartOf': {'@type': 'Blog', '@id': SITE + '/blog/#blog', 'name': 'Pierce Auto Detailing Blog', 'url': SITE + '/blog/'}, 'inLanguage': 'en-US'},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': SITE + '/blog/'},
            {'@type': 'ListItem', 'position': 3, 'name': post['title'], 'item': url}]},
        {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in post['faqs']]},
    ]}
    ld = json.dumps(graph, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    s = tpl
    head_title = html.escape(post['meta_title'], quote=False)
    s = re.sub(r'<title>.*?</title>', f'<title>{head_title}</title>', s, count=1, flags=re.S)
    for attr, val in [('name="description"', post['description']), ('property="og:title"', post['title']), ('property="og:description"', post['description']),
                      ('name="twitter:title"', post['title']), ('name="twitter:description"', post['description']), ('property="og:url"', url)]:
        s, n = re.subn(rf'<meta {attr} content="[^"]*">', f'<meta {attr} content="{html.escape(val)}">', s); assert n == 1, attr
    s, n = re.subn(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', s); assert n == 1
    s, n = re.subn(r'<link rel="preload" as="image" type="image/avif" imagesrcset="[^"]*"',
                   f'<link rel="preload" as="image" type="image/avif" imagesrcset="{srcset(pic, "avif")}"', s); assert n == 1
    s, n = re.subn(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{ld}</script>', s, count=1, flags=re.S); assert n == 1
    t = html.escape(post['title'], quote=False)
    s, n = re.subn(r'<li aria-current="page">[^<]*</li></ol></nav>\s*<h1 id="post-title">[^<]*</h1>\s*<p class="post-meta">.*?</p>',
                   f'<li aria-current="page">{t}</li></ol></nav>\n    <h1 id="post-title">{t}</h1>\n    <p class="post-meta">By Pierce Auto Detailing · <time datetime="{TODAY}">{TODAY_TXT}</time> · {mins} min read</p>',
                   s, count=1, flags=re.S); assert n == 1
    s, n = re.subn(r'<figure class="article__hero wrap">.*?</figure>', lambda m: f'<figure class="article__hero wrap">{pic}</figure>', s, count=1, flags=re.S); assert n == 1
    s, n = re.subn(r'(<div class="article__body wrap">).*?(<aside class="article__related")', lambda m: f'{m.group(1)}\n    \n{body}\n\n    {m.group(2)}', s, count=1, flags=re.S); assert n == 1
    s, n = re.subn(r'<aside class="article__related".*?</aside>', lambda m: related, s, count=1, flags=re.S); assert n == 1
    assert '—' not in s.replace(tpl, '') and '—' not in body
    wr(f'blog/{post["slug"]}/index.html', s)
    card_pic = hero_picture(post['image'], post['alt'], sizes='(min-width: 1040px) 400px, (min-width: 640px) 50vw, 100vw', eager=False)
    new_cards.append((post, mins, card_pic, SITE + jpg_800(card_pic)))
    print(f'post {post["slug"]}: {wc} words, {mins} min, title {len(post["meta_title"])}, desc {len(post["description"])}')

# ---------------------------------------------------------------- 6. blog index: new cards first, schema with author on every post
s = rd('blog/index.html')
arrow = re.search(r'<span class="link-arrow">Read the article (<svg.*?</svg>)</span>', s, re.S).group(1)
cards = ''.join(f'''<a class="post-card" href="/blog/{p["slug"]}/">
  <div class="post-card__media">{pic}</div>
  <div class="post-card__body">
    <p class="post-meta"><time datetime="{TODAY}">{TODAY_TXT}</time> · {m} min read</p>
    <h2 class="post-card__title">{html.escape(p["title"], quote=False)}</h2>
    <p>{html.escape(p["excerpt"], quote=False)}</p>
    <span class="link-arrow">Read the article {arrow}</span>
  </div>
</a>''' for p, m, pic, _ in new_cards)
s = must(s, '<div class="post-cards reveal-stagger">', '<div class="post-cards reveal-stagger">' + cards, 1)
# existing first card kept its eager image; make it lazy now that it's no longer first
first_old = s.index('href="/blog/how-often-to-detail-your-car-in-oregon/"')
seg_end = s.index('</a>', first_old)
s = s[:first_old] + s[first_old:seg_end].replace('fetchpriority="high" decoding="async"', 'loading="lazy" decoding="async"') + s[seg_end:]
# new first card is the LCP image
s = s.replace(f'href="/blog/{new_cards[0][0]["slug"]}/">\n  <div class="post-card__media">{new_cards[0][2]}',
              f'href="/blog/{new_cards[0][0]["slug"]}/">\n  <div class="post-card__media">{new_cards[0][2].replace("loading=\"lazy\" decoding", "fetchpriority=\"high\" decoding")}', 1)
m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
g = json.loads(m.group(1))
for n in g['@graph']:
    if n['@type'] == 'Blog':
        n['blogPost'] = [{'@type': 'BlogPosting', 'headline': p['title'], 'url': f'{SITE}/blog/{p["slug"]}/', 'datePublished': TODAY, 'image': img}
                         for p, _, _, img in new_cards] + n['blogPost']
        for bp in n['blogPost']: bp['author'] = {'@id': SITE + '/#business'}
ld = json.dumps(g, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
s = s[:m.start(1)] + ld + s[m.end(1):]
# preload hint for the new first card image
s, n = re.subn(r'<link rel="preload" as="image" type="image/avif" imagesrcset="[^"]*" imagesizes="[^"]*"',
               f'<link rel="preload" as="image" type="image/avif" imagesrcset="{srcset(new_cards[0][2], "avif")}" imagesizes="(min-width: 1040px) 400px, (min-width: 640px) 50vw, 100vw"', s)
print('blog index preload replaced:', n)
wr('blog/index.html', s)

# ---------------------------------------------------------------- 7. sitemap: new posts, fresh lastmod on changed pages
s = rd('sitemap.xml')
for p in pc.POSTS:
    s = must(s, '  <url><loc>https://pierceautodetailing.com/contact/</loc>',
             f'  <url><loc>{SITE}/blog/{p["slug"]}/</loc><lastmod>{TODAY}</lastmod></url>\n  <url><loc>https://pierceautodetailing.com/contact/</loc>', 1)
for url in DESCS:
    s = s.replace(f'<loc>{SITE}{url}</loc><lastmod>2026-10-22</lastmod>', f'<loc>{SITE}{url}</loc><lastmod>{TODAY}</lastmod>')
wr('sitemap.xml', s)

print('changed files:', len(changed))
for c in sorted(changed): print('  ', c)
