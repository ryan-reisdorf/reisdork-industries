"""Shared page shell: head, nav, footer, FAQ and lineup blocks.
Everything site-wide is edited here. Run: python3 tools/build.py"""
import re

ORIGIN = 'https://ryan-reisdorf.github.io'
ROOT = '/reisdork-industries/'  # change both for the custom domain
BASE = ORIGIN + ROOT

PRODUCTS = [
    ('one', 'DORK One', 'Our most advanced platform yet.'),
    ('ai', 'DORK AI', 'Intelligence, responsibly scaled.'),
    ('cloud', 'DORK Cloud', 'Enterprise-grade storage, reimagined.'),
    ('feed', 'DORK Feed', 'A calmer way to stay informed.'),
    ('premium', 'DORK Premium', 'The complete experience.'),
    ('spatial', 'DORK Spatial', 'The next dimension of presence.'),
]
COLUMNS = [
    ('Products', [(f'{s}.html', n) for s, n, _ in PRODUCTS] + [('compare.html', 'Compare products')]),
    ('Company', [('about.html', 'About Reisdork'), ('newsroom.html', 'Newsroom'), ('investors.html', 'Investors'), ('impact.html', 'Impact')]),
    ('Careers', [('careers.html', 'Working at Reisdork'), ('careers.html#apply', 'Apply')]),
    ('Support', [('support.html', 'Get support'), ('support.html#contact', 'Contact')]),
    ('Trust', [('security.html', 'Security'), ('privacy.html', 'Privacy'), ('terms.html', 'Terms'), ('accessibility.html', 'Accessibility')]),
]
FAQS = {
    'one': [('What is included?', 'Projects, inbox, calendar and insights in a single workspace.'),
            ('What does it cost?', '$0 for every team, at every size.'),
            ('Does it send notifications?', 'Notifications are off by default.'),
            ('Which platforms are supported?', 'Web, desktop and mobile.')],
    'ai': [('Which models are available?', 'Large, Medium, Small and Vision.'),
           ('Is customer data used for training?', 'Never.'),
           ('What does it cost?', '$0 per token, on every model.'),
           ('Are conversations stored?', 'Prompts and responses are not retained.')],
    'cloud': [('How much storage is included?', '2 TB for every account.'),
              ('How are files protected?', 'AES-256 encryption, end to end.'),
              ('What does it cost?', '$0.'),
              ('Can files be shared?', 'Shared links are off by default.')],
    'feed': [('How are posts ordered?', 'Chronologically, from the people you follow.'),
             ('What is the daily limit?', '15 minutes, on by default.'),
             ('Does it show ads?', 'DORK Feed is free of advertising.'),
             ('What does it cost?', '$0.')],
    'premium': [('What is included?', 'DORK One, AI, Cloud, Feed and Spatial.'),
                ('What does it cost?', '$0 per month.'),
                ('Is a payment method required?', 'No payment method is required.'),
                ('Can membership be cancelled?', 'Anytime.')],
    'spatial': [('What are the display specifications?', 'Dual micro-OLED at 90 Hz.'),
                ('Are room scans uploaded?', 'Room data stays on the device.'),
                ('How is it controlled?', 'Hands and eyes, with inside-out tracking.'),
                ('What does it cost?', '$0.')],
}


def head(slug, title, desc, css=(), base=False):
    url = BASE + ('' if slug == 'index' else slug + '.html')
    links = ''.join(f'<link rel="stylesheet" href="{c}.css">\n' for c in ('style', *css))
    b = f'<base href="{ROOT}">\n<meta name="robots" content="noindex">\n' if base else ''
    canon = '' if base else f'''<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Reisdork Industries">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}media/share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Reisdork Industries">
<meta name="twitter:card" content="summary_large_image">
'''
    return f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{b}<title>{title}</title>
<meta name="description" content="{desc}">
{canon}<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<link rel="icon" href="media/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="media/touch-icon.png">
{links}<script src="motion.js" defer></script>
</head>'''


def _a(href, text, slug):
    cur = ' aria-current="page"' if href == f'{slug}.html' else ''
    return f'<a href="{href}"{cur}>{text}</a>'


def nav(slug):
    top = [(f'{s}.html', n) for s, n, _ in PRODUCTS] + [('support.html', 'Support'), ('careers.html', 'Careers')]
    desk = ''.join(f'<li class="d">{_a(h, t, slug)}</li>\n' for h, t in top)
    groups = ''.join(f'<div><b>{g}</b>' + ''.join(_a(h, t, slug) for h, t in ls) + '</div>\n' for g, ls in COLUMNS)
    home = ' aria-current="page"' if slug == 'index' else ''
    skip = ('' if slug == 'index' else f'{slug}.html') + '#main'
    return f'''<nav class="gn" aria-label="Global">
<a class="skip" href="{skip}">Skip to content</a>
<ul>
<li><a href="index.html" aria-label="Reisdork Industries home"{home}><span class="mark"></span></a></li>
{desk}<li class="mob"><a href="index.html">Reisdork</a></li>
<li class="mob"><details class="menu"><summary aria-label="Menu"><i></i><i></i></summary>
<div class="sheet-nav">
{groups}</div></details></li>
</ul>
</nav>'''


def foot(slug):
    cols = ''.join(f'<div><h2>{g}</h2><ul>' + ''.join(f'<li>{_a(h, t, slug)}</li>' for h, t in ls) + '</ul></div>\n' for g, ls in COLUMNS)
    return f'''<footer>
<div class="w">
<div class="fn"><p>Features, specifications and availability are subject to change and may vary by region.</p><p>This site does not use cookies or analytics.</p></div>
<div class="fd">
{cols}</div>
<div class="fl"><span>Copyright &copy; 2026 Reisdork Industries. All rights reserved.</span><span>United States</span></div>
</div>
</footer>'''


def faq(items, title='Questions. Answered.', id='faq'):
    rows = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>\n' for q, a in items)
    return f'<section class="faq" id="{id}">\n<div class="w">\n<h2>{title}</h2>\n{rows}</div>\n</section>'


def bar(slug, name):
    p = f'{slug}.html'
    return (f'<div class="pn"><div class="w"><b>{name}</b><div class="pl-nav"><a class="ov" href="{p}#main">Overview</a>'
            f'<a href="{p}#specs">Specs</a><a href="{p}#faq">FAQ</a><a class="pb" href="careers.html">Join the team</a></div></div></div>')


def extras(slug):
    """FAQ and cross-links closing every product page."""
    cards = ''.join(f'<a href="{s}.html"><h3>{n}</h3><p>{t}</p><span class="lk">Learn more</span></a>\n' for s, n, t in PRODUCTS if s != slug)
    return f'''{faq(FAQS[slug])}
<section class="more" id="lineup">
<div class="w"><h2>Explore the lineup.</h2><a class="lk" href="compare.html">Compare all products</a></div>
<div class="more-row">
{cards}</div>
</section>'''


# DORK Spatial is always shown in its own script (Unified Canadian Aboriginal Syllabics, in every system font set).
GLYPHS = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'ᐊᑲᒋᐅᓭᖸᘜᕠᐁᒐᖽᒪᓇᐆᑭᖅᕿᔑᑕᐱᐯᐎᕽᔦᘔᙀ'))


def alien(s):
    return ''.join(GLYPHS.get(c.upper(), c) for c in s)


def alienize(html):
    for k in ('The next dimension of presence.', 'DORK Spatial'):
        html = html.replace(k, alien(k))
    return re.sub(r'\bSpatial\b', alien('Spatial'), html)


def page(slug, title, desc, main, css=(), body='', before='', base=False):
    html = f'''<!DOCTYPE html>
<html lang="en">
{head(slug, title, desc, css, base)}
<body{f' class="{body}"' if body else ''}>

{nav(slug)}

{before}<main id="main">
{main}
</main>

{foot(slug)}

</body>
</html>
'''
    open(f'{slug}.html', 'w').write(alienize(html))


def sync(slug, title, desc, css=(), blocks=None):
    """Refresh the shared parts of a hand-written page."""
    f = f'{slug}.html'
    s = open(f).read()
    parts = [(r'<head>.*?</head>', head(slug, title, desc, css)), (r'<nav class="gn".*?</nav>', nav(slug)), (r'<footer>.*?</footer>', foot(slug))]
    for k, v in (blocks or {}).items():
        parts.append((rf'<!-- {k} -->.*?<!-- /{k} -->', f'<!-- {k} -->\n{v}\n<!-- /{k} -->'))
    for pat, new in parts:
        s, n = re.subn(pat, lambda _: new, s, flags=re.S)
        assert n == 1, (f, pat, n)
    open(f, 'w').write(alienize(s))
