#!/usr/bin/env python3
# Adds blog posts to a copy of the live site: post pages, blog index cards + schema, sitemap, llms.txt.
# Usage: python3 -I add_posts.py <site_dir> <posts_module.py> <YYYY-MM-DD> "<Month D, YYYY>"
import sys, os, re, json, html, importlib.util

SITE_DIR, MOD, TODAY, TODAY_TXT = sys.argv[1:5]
SITE = 'https://pierceautodetailing.com'
spec = importlib.util.spec_from_file_location('m', MOD); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
POSTS = m.POSTS
def rd(p): return open(os.path.join(SITE_DIR, p), encoding='utf-8').read()
def wr(p, s):
    f = os.path.join(SITE_DIR, p); os.makedirs(os.path.dirname(f) or '.', exist_ok=True); open(f, 'w', encoding='utf-8').write(s)

pictures = {}
for root, _, files in os.walk(SITE_DIR):
    for f in files:
        if f.endswith('.html'):
            for mm in re.finditer(r'<picture>.*?</picture>', open(os.path.join(root, f), encoding='utf-8').read(), re.S):
                n = re.search(r'/img/([a-z0-9-]+?)-\d+\.[0-9a-f]+\.avif', mm.group(0))
                if n: pictures.setdefault(n.group(1), mm.group(0))
def picture(name, alt, sizes, eager):
    p = pictures[name]
    p = re.sub(r'sizes="[^"]*"', f'sizes="{sizes}"', p)
    p = re.sub(r' alt="[^"]*"', f' alt="{html.escape(alt)}"', p)
    return re.sub(r' (fetchpriority="high"|loading="lazy") decoding="async"', ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"', p)
def srcset(p, fmt): return re.search(rf'type="image/{fmt}" srcset="([^"]*)"', p).group(1)
def img_src(p): return re.search(r'<img src="([^"]+)"', p).group(1)
def img_800(p):
    for part in re.search(r'<img [^>]*srcset="([^"]*)"', p).group(1).split(', '):
        if '-800.' in part: return part.split(' ')[0]
    return img_src(p)

tpl = rd('blog/choosing-an-auto-detailer-roseburg/index.html')
g0 = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl, re.S).group(1))['@graph']
biz = next(n for n in g0 if n['@type'] == 'AutomotiveBusiness'); site_node = next(n for n in g0 if n['@type'] == 'WebSite')
assert any('cid=' in x for x in biz['sameAs'])
related_tpl = re.search(r'<aside class="article__related".*?</aside>', tpl, re.S).group(0)
related_items = {}
for root, _, files in os.walk(os.path.join(SITE_DIR, 'blog')):
    for f in files:
        if f.endswith('.html'):
            for mm in re.finditer(r'<li><a href="/services/([a-z-]+)/"><strong>.*?</a></li>', open(os.path.join(root, f), encoding='utf-8').read(), re.S):
                related_items.setdefault(mm.group(1), mm.group(0))
# Services no existing post links to get a card built from the service's short description (as on the services hub).
SHORT = {'paint-correction': ('Paint Correction', 'Machine polishing that removes swirls, haze and light scratches instead of hiding them.'),
         'headlight-restoration': ('Headlight Restoration', 'Yellow, hazy lenses sanded, polished and UV-sealed. Brighter at night, sharper by day.'),
         'ceramic-coating': ('Ceramic Coating', 'Multi-year protection with serious gloss and water that sheets right off.')}
for slug, (name, short) in SHORT.items():
    related_items.setdefault(slug, f'<li><a href="/services/{slug}/"><strong>{name}</strong><span>{short}</span></a></li>')
def words(h): return len(re.sub(r'<[^>]+>', ' ', h).split())

cards = []
for post in POSTS:
    assert len(post['meta_title']) <= 60 and len(post['description']) <= 150, (post['slug'], len(post['meta_title']), len(post['description']))
    assert '—' not in json.dumps(post, ensure_ascii=False)
    url = f'{SITE}/blog/{post["slug"]}/'
    pic = picture(post['image'], post['alt'], '(min-width: 1000px) 960px, 100vw', True)
    img_url = SITE + img_src(pic)
    body = post['body'].strip() + '\n\n<h2>Common questions</h2>\n' + '\n'.join(
        f'<h3>{html.escape(q, quote=False)}</h3>\n<p>{html.escape(a, quote=False)}</p>' for q, a in post['faqs'])
    wc = words(body); mins = max(2, round(wc / 230))
    related = re.sub(r'<ul>.*?</ul>', '<ul>' + ''.join(related_items[s] for s in post['related']) + '</ul>', related_tpl, flags=re.S)
    graph = {'@context': 'https://schema.org', '@graph': [biz, site_node,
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
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in post['faqs']]}]}
    ld = json.dumps(graph, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    s = tpl
    s = re.sub(r'<title>.*?</title>', f'<title>{html.escape(post["meta_title"], quote=False)}</title>', s, count=1, flags=re.S)
    for attr, val in [('name="description"', post['description']), ('property="og:title"', post['title']), ('property="og:description"', post['description']),
                      ('name="twitter:title"', post['title']), ('name="twitter:description"', post['description']), ('property="og:url"', url)]:
        s, n = re.subn(rf'<meta {attr} content="[^"]*">', f'<meta {attr} content="{html.escape(val)}">', s); assert n == 1, attr
    for pat, rep in [(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">'),
                     (r'<link rel="preload" as="image" type="image/avif" imagesrcset="[^"]*"', f'<link rel="preload" as="image" type="image/avif" imagesrcset="{srcset(pic, "avif")}"')]:
        s, n = re.subn(pat, rep, s); assert n == 1, pat
    t = html.escape(post['title'], quote=False)
    subs = [(r'<script type="application/ld\+json">.*?</script>', f'<script type="application/ld+json">{ld}</script>'),
            (r'<li aria-current="page">[^<]*</li></ol></nav>\s*<h1 id="post-title">[^<]*</h1>\s*<p class="post-meta">.*?</p>',
             f'<li aria-current="page">{t}</li></ol></nav>\n    <h1 id="post-title">{t}</h1>\n    <p class="post-meta">By Pierce Auto Detailing · <time datetime="{TODAY}">{TODAY_TXT}</time> · {mins} min read</p>'),
            (r'<figure class="article__hero wrap">.*?</figure>', f'<figure class="article__hero wrap">{pic}</figure>'),
            (r'(<div class="article__body wrap">).*?(<aside class="article__related")', None),
            (r'<aside class="article__related".*?</aside>', related)]
    for pat, rep in subs:
        if rep is None:
            s, n = re.subn(pat, lambda mm: f'{mm.group(1)}\n    \n{body}\n\n    {mm.group(2)}', s, count=1, flags=re.S)
        else:
            s, n = re.subn(pat, lambda mm, r=rep: r, s, count=1, flags=re.S)
        assert n == 1, pat
    wr(f'blog/{post["slug"]}/index.html', s)
    card_pic = picture(post['image'], post['alt'], '(min-width: 1040px) 400px, (min-width: 640px) 50vw, 100vw', False)
    cards.append((post, mins, card_pic, SITE + img_800(card_pic)))
    print(f'post {post["slug"]}: {wc} words, {mins} min, title {len(post["meta_title"])}, desc {len(post["description"])}')

# blog index
s = rd('blog/index.html')
arrow = re.search(r'<span class="link-arrow">Read the article (<svg.*?</svg>)</span>', s, re.S).group(1)
s = s.replace(' fetchpriority="high" decoding="async"', ' loading="lazy" decoding="async"')   # only the new first card is eager
new = ''.join(f'''<a class="post-card" href="/blog/{p["slug"]}/">
  <div class="post-card__media">{(pic.replace(' loading="lazy" decoding="async"', ' fetchpriority="high" decoding="async"') if i == 0 else pic)}</div>
  <div class="post-card__body">
    <p class="post-meta"><time datetime="{TODAY}">{TODAY_TXT}</time> · {mn} min read</p>
    <h2 class="post-card__title">{html.escape(p["title"], quote=False)}</h2>
    <p>{html.escape(p["excerpt"], quote=False)}</p>
    <span class="link-arrow">Read the article {arrow}</span>
  </div>
</a>''' for i, (p, mn, pic, _) in enumerate(cards))
assert s.count('<div class="post-cards reveal-stagger">') == 1
s = s.replace('<div class="post-cards reveal-stagger">', '<div class="post-cards reveal-stagger">' + new)
mm = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S); g = json.loads(mm.group(1))
for n in g['@graph']:
    if n['@type'] == 'Blog':
        n['blogPost'] = [{'@type': 'BlogPosting', 'headline': p['title'], 'url': f'{SITE}/blog/{p["slug"]}/', 'datePublished': TODAY, 'image': img,
                          'author': {'@id': SITE + '/#business'}} for p, _, _, img in cards] + n['blogPost']
s = s[:mm.start(1)] + json.dumps(g, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + s[mm.end(1):]
wr('blog/index.html', s)

# sitemap
s = rd('sitemap.xml'); anchor = f'  <url><loc>{SITE}/contact/</loc>'; assert s.count(anchor) == 1
s = s.replace(anchor, ''.join(f'  <url><loc>{SITE}/blog/{p["slug"]}/</loc><lastmod>{TODAY}</lastmod></url>\n' for p, *_ in cards) + anchor)
s = re.sub(rf'(<loc>{SITE}/blog/</loc><lastmod>)[^<]*', rf'\g<1>{TODAY}', s)
wr('sitemap.xml', s)

# llms.txt
s = rd('llms.txt'); anchor = '## Car care guides\n\n'; assert s.count(anchor) == 1
s = s.replace(anchor, anchor + ''.join(f'- [{p["title"]}]({SITE}/blog/{p["slug"]}/): {p["excerpt"]}\n' for p, *_ in cards))
wr('llms.txt', s)
print('blog cards now:', rd('blog/index.html').count('class="post-card"'))
