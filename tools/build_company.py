"""Company, support, trust and legal pages. Run: python3 tools/build.py"""
import shell

FORM = 'https://formspree.io/f/mkjbzqnj'


def hero(title, sub, cta=''):
    return f'<section class="ch">\n<h1 class="in">{title}</h1>\n<p class="in d1">{sub}</p>\n{cta}</section>\n'


def cards(items):
    return '<div class="feat">' + ''.join(f'<div class="rv"><big>{a}</big><h2>{b}</h2><p>{c}</p></div>' for a, b, c in items) + '</div>\n'


def table(title, rows, id=''):
    i = f' id="{id}"' if id else ''
    return f'<section class="spec"{i}>\n<div class="w rv">\n<h2>{title}</h2>\n<dl>' + ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in rows) + '</dl>\n</div>\n</section>\n'


def tiles(title, items):
    return f'<section class="pr">\n<div class="w">\n<h2>{title}</h2>\n<div class="pr-g">' + ''.join(f'<div class="rv"><h3>{a}</h3><p>{b}</p></div>' for a, b in items) + '</div>\n</div>\n</section>\n'


# ---------- Renders and ink drawings (media/art, made by tools/render_art.py and tools/draw_art.py) ----------
def art(name, alt, w, h, eager=False):
    return f'<img src="media/art/{name}" alt="{alt}" width="{w}" height="{h}"' + ('' if eager else ' loading="lazy"') + ' decoding="async">'


def inks(title, items):
    """Tiles headed by a drawing: (drawing, alt, heading, text)."""
    li = ''.join(f'<li class="rv">{art(f"ink-{i}.svg", alt, 400, 300)}<h3>{a}</h3><p>{b}</p></li>\n' for i, alt, a, b in items)
    return f'<section class="inks">\n<div class="w">\n<h2>{title}</h2>\n<ul>\n{li}</ul>\n</div>\n</section>\n'


LEADERS = [('Chief Executive Officer', 'Wooden chair'), ('Chief Operating Officer', 'Steel cantilever chair'), ('Chief Financial Officer', 'Three-legged stool'),
           ('Chief Technology Officer', 'Task chair'), ('Chief People Officer', 'Upholstered armchair')]


def leadership():
    li = ''.join(f'<li><figure>{art(f"chair{i}.webp", f"{alt} in a photo studio", 960, 1200)}</figure><h3>{r}</h3><a class="lk" href="careers.html" aria-label="{r}: applications open">Applications open</a></li>\n' for i, (r, alt) in enumerate(LEADERS, 1))
    return f'<section class="lead" id="leadership">\n<div class="w">\n<h2>Leadership.</h2>\n<ul>\n{li}</ul>\n</div>\n</section>\n'


# ---------- Comparison thumbnails (120 x 80, drawn in the product's own materials) ----------
def _thumb(art, defs=''):
    return f'<svg viewBox="0 0 120 80" aria-hidden="true">{"<defs>" + defs + "</defs>" if defs else ""}{art}</svg>'


def _lin(id, a, b):
    return f'<linearGradient id="{id}" x2="1" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'


def _orb(id):
    return f'<radialGradient id="{id}" cx="36%" cy="30%" r="80%"><stop stop-color="#fff"/><stop offset=".45" stop-color="#9a9a9f"/><stop offset="1" stop-color="#1d1d1f"/></radialGradient>'


THUMBS = {
    'one': _thumb('<rect x="24" y="12" width="72" height="47" rx="4" fill="#1d1d1f" stroke="#6e6e73"/><rect x="26.5" y="14.5" width="67" height="42" rx="2" fill="#fff"/><path d="M26.5 16.5a2 2 0 0 1 2-2H42v42H28.5a2 2 0 0 1-2-2z" fill="#ececef"/><g fill="#d1d1d6"><rect x="46" y="19" width="13" height="9" rx="1.5"/><rect x="62" y="19" width="13" height="9" rx="1.5"/><rect x="78" y="19" width="12" height="9" rx="1.5"/></g><rect x="46" y="32" width="44" height="20" rx="1.5" fill="#f2f2f4"/><path d="M49 48h38" stroke="#1d1d1f" stroke-width="1.5"/><path d="M15 59h90c0 4-3 6-7 6H22c-4 0-7-2-7-6z" fill="url(#t1)"/>', _lin('t1', '#e0e1e5', '#a1a1a6')),
    'ai': _thumb('<circle cx="60" cy="40" r="31" fill="none" stroke="#8e8e93" stroke-opacity=".45"/><circle cx="60" cy="40" r="24" fill="none" stroke="#8e8e93" stroke-opacity=".8"/><circle cx="60" cy="40" r="15" fill="url(#t2)"/>', _orb('t2')),
    'cloud': _thumb('<path d="M28 20a5 5 0 0 1 5-5h16l6 7h32a5 5 0 0 1 5 5v33H28z" fill="#a1a1a6"/><rect x="28" y="28" width="64" height="38" rx="5" fill="url(#t3)"/>', _lin('t3', '#f0f0f2', '#c2c2c7')),
    'feed': _thumb('<rect x="42" y="6" width="36" height="68" rx="8" fill="#1d1d1f" stroke="#6e6e73"/><rect x="44.5" y="8.5" width="31" height="63" rx="5.5" fill="#fff"/><rect x="54" y="11" width="12" height="3.5" rx="1.75" fill="#1d1d1f"/><g fill="url(#t4)"><circle cx="50" cy="21" r="2.5"/><path d="M44.5 26h31v17h-31z"/><circle cx="50" cy="50" r="2.5"/><path d="M44.5 55h31v11a5.5 5.5 0 0 1-5.5 5.5H50a5.5 5.5 0 0 1-5.5-5.5z"/></g>', _lin('t4', '#e5e5ea', '#a1a1a6')),
    'premium': _thumb('<rect x="21.5" y="15.5" width="77" height="49" rx="6" fill="url(#t5)" stroke="#6e6e73" stroke-opacity=".5"/><circle cx="31" cy="25" r="3" fill="none" stroke="#f5f5f7" stroke-width="1.2"/><rect x="82" y="21.5" width="10" height="7.5" rx="1.5" fill="#c7c7cc"/><path d="M28 56h26" stroke="#8e8e93" stroke-width="1.5"/>', _lin('t5', '#48484c', '#0c0c0d')),
    'spatial': _thumb('<path d="M79.0 40.0L92.5 45.7L77.9 46.5L88.6 56.5L74.6 52.2L81.2 65.3L69.5 56.5L71.3 71.0L63.3 58.7L60.0 73.0L56.7 58.7L48.7 71.0L50.5 56.5L38.8 65.3L45.4 52.2L31.4 56.5L42.1 46.5L27.5 45.7L41.0 40.0L27.5 34.3L42.1 33.5L31.4 23.5L45.4 27.8L38.8 14.7L50.5 23.5L48.7 9.0L56.7 21.3L60.0 7.0L63.3 21.3L71.3 9.0L69.5 23.5L81.2 14.7L74.6 27.8L88.6 23.5L77.9 33.5L92.5 34.3Z" fill="url(#t6)" stroke="#6e6e73" stroke-opacity=".4" stroke-width=".6"/><circle cx="60" cy="40" r="19" fill="url(#t6)"/>', _orb('t6')),
}


def quarterly(title, kind, label):
    """One quarterly chart for FY 2026. Every value is $0, so marks sit on the baseline."""
    cols = ''.join(f'<div><i></i><span>Q{q} 2026<b>$0</b></span><small>Q{q}</small></div>' for q in range(1, 5))
    return (f'<figure class="fig rv"><figcaption><h3>{title}</h3><p>US dollars, by quarter</p></figcaption><p class="fig-v">$0<small>FY 2026</small></p>\n'
            f'<div class="fig-plot fig-{kind}" role="img" aria-label="{label}"><div class="fig-ax"><span>$2M</span><span>$1M</span><span>$0</span></div><div class="fig-qs">{cols}</div></div></figure>\n')


# ---------- Newsroom ----------
NEWS = [
    ('spatial-design', '2026-12-22', 'December 22, 2026', 'Product', shell.alien('A new design for DORK Spatial.'),
     [shell.alien('Reisdork Industries today introduced a new design for DORK Spatial, built around a single material in four states: solid, liquid, ferrofluid and flow.'),
      shell.alien('The updated DORK Spatial page is available now.')], 'spatial.html', 'DORK Spatial'),
    ('lineup', '2026-12-17', 'December 17, 2026', 'Product', 'Introducing the complete DORK lineup.',
     ['Reisdork Industries today introduced DORK One, AI, Cloud, Feed, Premium and Spatial.',
      'Every product is priced at $0. None collects customer data.'], 'compare.html', 'Compare products'),
    ('hiring', '2026-12-16', 'December 16, 2026', 'Company', 'Reisdork opens hiring across all levels.',
     ['Reisdork Industries today opened applications for every title, at every level.',
      'Applicants select their own title. Base compensation is $0.'], 'careers.html', 'Careers'),
    ('launch', '2026-12-16', 'December 16, 2026', 'Company', 'Reisdork Industries launches.',
     ['Reisdork Industries today launched with a single commitment: Building nothing today for a better tomorrow.',
      'The company mission: Be happier. Do nothing.'], 'about.html', 'About Reisdork'),
]


def news_strip():
    """Homepage block: the three latest releases."""
    items = ''.join(f'<a href="newsroom.html#{i}"><small>{k}</small><h3>{t}</h3><time datetime="{iso}">{d}</time></a>\n' for i, iso, d, k, t, *_ in NEWS[:3])
    return f'<section class="nw">\n<div class="w"><div class="nw-h"><h2>Latest news.</h2><a class="lk" href="newsroom.html">Newsroom</a></div>\n<div class="nw-g">\n{items}</div></div>\n</section>'


def build():
    shell.page('about', 'About Reisdork', 'Building nothing today for a better tomorrow.',
        hero('Building nothing today for a better tomorrow.', 'About Reisdork Industries')
        + '<figure class="bleed">' + art('table.webp', 'Meeting room with a long table, nine chairs and a clean whiteboard', 1600, 1200, True) + '</figure>\n'
        + '<section class="state"><div class="w rv"><small>Our mission</small><h2>Be happier. Do nothing.</h2></div></section>\n'
        + inks('Our principles.', [
            ('restraint', 'Drawing of one pear on a long table', 'Restraint', 'We ship only what is needed.'),
            ('privacy', 'Drawing of a closed front door', 'Privacy', 'We do not collect what we do not need.'),
            ('time', 'Drawing of a person resting under a tree', 'Time', 'We design for less time on screen.'),
            ('access', 'Drawing of an open garden gate', 'Access', 'Every product. Every person. $0.')])
        + leadership()
        + table('Company facts.', [('Founded', '2026'), ('Headquarters', 'Remote, United States'), ('Products', '6'), ('Ownership', 'Private'), ('Revenue', '$0'), ('Hiring', 'All levels')], 'facts'), css=('art',))

    arts = ''.join(f'<article id="{i}">\n<p class="meta"><time datetime="{iso}">{d}</time> &middot; {k}</p>\n<h2>{t}</h2>\n' + ''.join(f'<p>{p}</p>\n' for p in ps) + f'<a class="lk" href="{h}">{l}</a>\n</article>\n' for i, iso, d, k, t, ps, h, l in NEWS)
    shell.page('newsroom', 'Newsroom', 'News from Reisdork Industries.',
        hero('Newsroom.', 'News from Reisdork Industries.') + f'<div class="news">\n{arts}</div>\n'
        + '<section class="state"><div class="w"><small>Media inquiries</small><h2><a class="lk" href="support.html#contact">Contact us</a></h2></div></section>')

    shell.page('investors', 'Investors', 'Consistent results. Long-term focus.',
        hero('Investors.', 'Consistent results. Long-term focus.')
        + cards([('$0', 'Revenue.', 'Fiscal year 2026.'), ('0%', 'Growth.', 'In line with guidance.'), ('$0', 'Debt.', 'A resilient balance sheet.')])
        + '<section class="perf" id="performance">\n<div class="w">\n<h2>Performance.</h2>\n<div class="perf-g">\n'
        + quarterly('Revenue', 'line', 'Line chart. Revenue was $0 in each quarter of fiscal year 2026.')
        + quarterly('Operating expenses', 'bars', 'Bar chart. Operating expenses were $0 in each quarter of fiscal year 2026.')
        + '</div>\n</div>\n</section>\n'
        + '''<section class="spec" id="results">
<div class="w rv">
<h2>Financial summary.</h2>
<div class="tb-x" role="region" aria-label="Financial summary" tabindex="0"><table class="cmp-t num">
<thead><tr><th scope="col">US dollars</th><th scope="col">FY 2026</th><th scope="col">FY 2027 outlook</th></tr></thead>
<tbody>
<tr><th scope="row">Revenue</th><td>$0</td><td>$0</td></tr>
<tr><th scope="row">Operating income</th><td>$0</td><td>$0</td></tr>
<tr><th scope="row">Net income</th><td>$0</td><td>$0</td></tr>
<tr><th scope="row">Executive compensation</th><td>$0</td><td>$0</td></tr>
<tr><th scope="row">Dividends</th><td>$0</td><td>$0</td></tr>
</tbody></table></div>
</div>
</section>
'''
        + tiles('Governance.', [('Objective', 'Growth is not a target.'), ('Compensation', 'One pay band, from entry level to executive.'), ('Lobbying', '$0 in political spending.'), ('Advertising', '$0 in paid media.')])
        + table('Shareholder information.', [('Ownership', 'Private'), ('Listing', 'Not listed'), ('Securities offered', 'None'), ('Fiscal year end', 'December 31'), ('Reporting', 'Annual')], 'shareholders')
        + shell.faq([('Is Reisdork Industries publicly traded?', 'No. Reisdork Industries is privately held.'),
                     ('Can I invest?', 'Reisdork Industries does not offer securities or accept investment.'),
                     ('When are results reported?', 'Annually.')], 'Investor questions.')
        + '\n<section class="state"><div class="w"><small>Investor relations</small><h2><a class="lk" href="support.html#contact">Contact us</a></h2></div></section>')

    shell.page('impact', 'Impact', 'A lighter footprint, by design.',
        hero('Impact.', 'A lighter footprint, by design.')
        + '<figure class="wide-ink">' + art('ink-valley.svg', 'Drawing of an open valley with a stream', 1200, 420, True) + '</figure>\n'
        + cards([('0', 'Units manufactured.', 'Fiscal year 2026.'), ('0', 'Shipments.', 'Across all regions.'), ('0', 'Stores.', 'No retail footprint.')])
        + tiles('People.', [('One pay band', 'The same base compensation at every level.'), ('Self-selected titles', 'Every role is open to every applicant.'), ('Flexible schedules', 'Set by each team member.'), ('Rest', 'Time off is not capped.')])
        + tiles('Society.', [('Attention', 'No engagement targets.'), ('Data', 'No advertising profiles.'), ('Price', '$0 across the lineup.'), ('Growth', 'Sufficiency over scale.')]), css=('art',))

    shell.page('support', 'Support', 'How can we help?',
        hero('Support.', 'How can we help?')
        + '<nav class="tabs" aria-label="Topics"><a href="#products">Products</a><a href="#billing">Billing</a><a href="#careers">Careers</a><a href="#contact">Contact</a></nav>\n'
        + shell.faq([('Which product is right for me?', 'See the full lineup on the <a href="compare.html">comparison page</a>.'),
                     ('Is an account required?', 'No account is required to use this site.'),
                     ('Where are the tech specs?', 'On every product page, under Specs.')], 'Products.', 'products')
        + shell.faq([('What do DORK products cost?', '$0.'),
                     ('Which payment methods are accepted?', 'No payment method is required.'),
                     ('How do refunds work?', 'All charges are $0.00. No refund is required.')], 'Billing.', 'billing')
        + shell.faq([('How do I apply?', 'Submit the form on the <a href="careers.html#apply">careers page</a>.'),
                     ('Which titles are available?', 'All titles, at all levels.')], 'Careers.', 'careers')
        + f'''<section class="cf" id="contact">
<div class="w">
<h2>Contact us.</h2>
<form action="{FORM}" method="POST">
<label for="c-name">Full name<input id="c-name" name="name" autocomplete="name" required maxlength="120"></label>
<label for="c-email">Email<input id="c-email" name="email" type="email" autocomplete="email" required maxlength="200"></label>
<label for="c-topic">Topic<select id="c-topic" name="topic"><option>Products</option><option>Media</option><option>Privacy</option><option>Security</option><option>Accessibility</option><option>Other</option></select></label>
<label for="c-msg">Message<textarea id="c-msg" name="message" required maxlength="2000"></textarea></label>
<div class="hp" aria-hidden="true"><label for="c-hp">Leave blank<input id="c-hp" name="_gotcha" tabindex="-1" autocomplete="off"></label></div>
<input type="hidden" name="_subject" value="Reisdork contact">
<p class="note">See our <a href="privacy.html">Privacy Policy</a>.</p>
<button class="pb" type="submit">Send message</button>
</form>
</div>
</section>''')

    big = lambda n, t: f'<b>{n}</b>{t}'
    yes = '<span class="yes" role="img" aria-label="Yes"></span>'
    rows = [('Highlight', big('1', 'Unified workspace'), big('128K', 'Token context'), big('2&nbsp;TB', 'Capacity'), big('15&nbsp;min', 'Daily limit'), big('5', 'Products included'), big('90&nbsp;Hz', 'Micro-OLED')),
            ('Purpose', 'Work', 'Intelligence', 'Storage', 'News', 'Membership', 'Presence'),
            ('Price', '$0', '$0 per token', '$0', '$0', '$0 per month', '$0'),
            ('Platforms', 'Web, desktop, mobile', 'Web, desktop, API', 'Web, desktop, mobile', 'Web, mobile', 'All DORK products', 'DORK Spatial headset'),
            ('Customer data', 'None collected', 'None retained', '0 B stored', 'None collected', 'None collected', 'None uploaded'),
            ('Included in Premium', yes, yes, yes, yes, '&mdash;', yes)]
    # Explicit roles keep the table semantics where phones lay rows out as grids.
    th = ''.join(f'<th scope="col" role="columnheader"><a href="{s}.html">{THUMBS[s]}<span>{n}</span><em class="lk">Learn more</em></a></th>\n' for s, n, _ in shell.PRODUCTS)
    tr = ''.join(f'<tr role="row"{" class=big" if r[0] == "Highlight" else ""}><th scope="row" role="rowheader">{r[0]}</th>' + ''.join(f'<td role="cell">{c}</td>' for c in r[1:]) + '</tr>\n' for r in rows)
    shell.page('compare', 'Compare DORK products', 'Find the right DORK product.',
        hero('Compare products.', 'Find the right DORK product.')
        + f'<div class="w wide"><div class="tb-x" role="region" aria-label="Product comparison" tabindex="0"><table class="cmp-t cmp-p" role="table">\n<thead role="rowgroup"><tr role="row"><td role="cell"></td>{th}</tr></thead>\n<tbody role="rowgroup">\n{tr}</tbody></table></div></div>\n')

    # ---------- Trust and legal ----------
    def legal(slug, title, desc, secs, date=True):
        body = ''.join(f'<section>\n<h2>{h}</h2>\n' + ''.join(p if p.startswith('<ul') else f'<p>{p}</p>' for p in ps) + '\n</section>\n' for h, ps in secs)
        d = '<p class="meta">Effective December 22, 2026</p>\n' if date else ''
        shell.page(slug, title, desc, f'<div class="prose">\n<h1>{title}</h1>\n{d}{body}</div>')

    contact = '<a href="support.html#contact">Contact us</a>'
    legal('privacy', 'Privacy Policy', 'How this site handles information.', [
        ('Summary', ['This site sets no cookies and runs no scripts, analytics or advertising.']),
        ('Information you submit', ['The application form collects your name, email address, requested title, compensation confirmations and optional cover letter.', 'The contact form collects your name, email address, topic and message.']),
        ('How it is used', ['Applications are used to review candidates. Messages are used to respond to you.', 'Submitted information is not sold or used for advertising.']),
        ('Service providers', ['<ul><li><b>Formspree</b> receives, filters for spam, stores and delivers form submissions. Submitting a form takes you to formspree.io, where the <a href="https://formspree.io/legal/privacy-policy/">Formspree Privacy Policy</a> applies.</li><li><b>GitHub Pages</b> hosts this site and may log technical information, including IP addresses. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy Statement</a>.</li></ul>']),
        ('Your choices', [f'To request access to, correction of or deletion of information you submitted, select Privacy on the contact form. {contact}.']),
        ('Changes', ['Updates are posted on this page with a new effective date.'])])
    legal('terms', 'Terms of Use', 'Terms for using this site.', [
        ('Use of this site', ['By using this site, you agree to these terms.', 'Do not submit unlawful content, impersonate others or interfere with the operation of the site.']),
        ('Products', ['Product interfaces shown are illustrations. Features, specifications and availability are subject to change. Descriptions on this site are not an offer or a warranty.']),
        ('Applications', ['Submitting an application does not create an employment relationship. Base compensation is $0.']),
        ('Investors', ['Content on this site is not an offer to sell, or a solicitation to buy, any security.']),
        ('Content', ['Reisdork Industries names, designs and text belong to Reisdork Industries. Third-party material belongs to its owners.']),
        ('Disclaimer', ['This site is provided as is, without warranties of any kind, to the extent permitted by law.']),
        ('Contact', [f'{contact}.'])])
    legal('security', 'Security', 'Security, by design.', [
        ('Architecture', ['This site is static HTML and CSS. It has no accounts, no database and no scripts.']),
        ('Connections', ['Pages are served by GitHub Pages. Forms are submitted to Formspree over HTTPS.']),
        ('Third parties', ['Pages load no third-party resources.']),
        ('Report a vulnerability', [f'Select Security on the contact form and include steps to reproduce. {contact}.'])], date=False)
    legal('accessibility', 'Accessibility', 'Designed for everyone.', [
        ('Our goal', ['We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.2, Level AA.']),
        ('Built in', ['<ul><li>Keyboard navigation and visible focus</li><li>Skip links on every page</li><li>Light and dark appearance, matched to your device</li><li>Animation off when your device is set to reduce motion</li><li>Text that scales with browser settings</li></ul>']),
        ('Feedback', [f'Select Accessibility on the contact form. {contact}.'])], date=False)

    shell.page('404', 'Page not found', 'This page is not available.',
        hero('Page not found.', 'This page is not available.', '<div class="ctas in d2"><a class="pb" href="index.html">Return home</a><a class="pb o" href="support.html">Get support</a></div>\n')
        + '<figure class="wide-ink">' + art('ink-signpost.svg', 'Drawing of a signpost with blank signs', 1000, 460, True) + '</figure>\n', css=('art',), base=True)


CAREERS_HERO = '<figure class="cv in d3"><video src="media/art/lounge.mp4" poster="media/art/lounge.webp" autoplay muted loop playsinline preload="auto" aria-label="Daybed beside an open window, curtains moving"></video>' + art('lounge.webp', 'Daybed beside an open window', 1920, 1080).replace('<img', '<img class="still"') + '</figure>'
CAREERS_MORE = '<section class="spaces">\n<div class="w">\n<h2>Where we work.</h2>\n<div class="sp-g">\n' \
    + f'<figure class="rv">{art("desk.webp", "Oak desk with a closed laptop, a lamp and one mug", 1600, 1200)}<figcaption>Home office</figcaption></figure>\n' \
    + f'<figure class="rv">{art("notes.webp", "New notebook, pencil and coffee on an oak desk", 1600, 1200)}<figcaption>Planning</figcaption></figure>\n</div>\n</div>\n</section>\n' \
    + tiles('How we hire.', [('1. Apply', 'Select your title and submit the form.'), ('2. Review', 'Applications are reviewed individually.'), ('3. Offer', 'One pay band. No negotiation.')]) \
    + inks('Benefits.', [
        ('remote', 'Drawing of a cabin beside a lake', 'Remote', 'Work from anywhere.'),
        ('flexible', 'Drawing of a person in a hammock', 'Flexible', 'Set your own schedule.'),
        ('timeoff', 'Drawing of a deck chair and parasol by the sea', 'Uncapped time off', 'Available from day one.'),
        ('title', 'Drawing of a desk with a blank nameplate', 'Title of choice', 'Any function. Any level.')]) \
    + shell.faq([('What is the base compensation?', '$0, at every level.'), ('Can I apply for an executive role?', 'Yes. All titles are open.'), ('Is experience required?', 'All backgrounds are welcome.'), ('How is my information used?', 'See the <a href="privacy.html">Privacy Policy</a>.')])
