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
        + '<section class="state"><div class="w rv"><small>Our mission</small><h2>Be happier. Do nothing.</h2></div></section>\n'
        + tiles('Our principles.', [
            ('Restraint', 'We ship only what is needed.'),
            ('Privacy', 'We do not collect what we do not need.'),
            ('Time', 'We design for less time on screen.'),
            ('Access', 'Every product. Every person. $0.')])
        + table('Leadership.', [(r, '<a class="lk" href="careers.html">Applications open</a>') for r in
            ('Chief Executive Officer', 'Chief Operating Officer', 'Chief Financial Officer', 'Chief Technology Officer', 'Chief People Officer')], 'leadership')
        + table('Company facts.', [('Founded', '2026'), ('Headquarters', 'Remote, United States'), ('Products', '6'), ('Ownership', 'Private'), ('Revenue', '$0'), ('Hiring', 'All levels')], 'facts'))

    arts = ''.join(f'<article id="{i}">\n<p class="meta"><time datetime="{iso}">{d}</time> &middot; {k}</p>\n<h2>{t}</h2>\n' + ''.join(f'<p>{p}</p>\n' for p in ps) + f'<a class="lk" href="{h}">{l}</a>\n</article>\n' for i, iso, d, k, t, ps, h, l in NEWS)
    shell.page('newsroom', 'Newsroom', 'News from Reisdork Industries.',
        hero('Newsroom.', 'News from Reisdork Industries.') + f'<div class="news">\n{arts}</div>\n'
        + '<section class="state"><div class="w"><small>Media inquiries</small><h2><a class="lk" href="support.html#contact">Contact us</a></h2></div></section>')

    shell.page('investors', 'Investors', 'Consistent results. Long-term focus.',
        hero('Investors.', 'Consistent results. Long-term focus.')
        + cards([('$0', 'Revenue.', 'Fiscal year 2026.'), ('0%', 'Growth.', 'In line with guidance.'), ('$0', 'Debt.', 'A resilient balance sheet.')])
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
        + shell.faq([('Is Reisdork Industries publicly traded?', 'No. Reisdork Industries is privately held.'),
                     ('Can I invest?', 'Reisdork Industries does not offer securities or accept investment.'),
                     ('When are results reported?', 'Annually.')], 'Investor questions.'))

    shell.page('impact', 'Impact', 'A lighter footprint, by design.',
        hero('Impact.', 'A lighter footprint, by design.')
        + cards([('0', 'Units manufactured.', 'Fiscal year 2026.'), ('0', 'Shipments.', 'Across all regions.'), ('0', 'Stores.', 'No retail footprint.')])
        + tiles('People.', [('One pay band', 'The same base compensation at every level.'), ('Self-selected titles', 'Every role is open to every applicant.'), ('Flexible schedules', 'Set by each team member.'), ('Rest', 'Time off is not capped.')])
        + tiles('Society.', [('Attention', 'No engagement targets.'), ('Data', 'No advertising profiles.'), ('Price', '$0 across the lineup.'), ('Growth', 'Sufficiency over scale.')]))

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

    rows = [('Purpose', 'Work', 'Intelligence', 'Storage', 'News', 'Membership', 'Presence'),
            ('Price', '$0', '$0 per token', '$0', '$0', '$0 per month', '$0'),
            ('Platforms', 'Web, desktop, mobile', 'Web, desktop, API', 'Web, desktop, mobile', 'Web, mobile', 'All DORK products', 'DORK Spatial headset'),
            ('Customer data', 'None collected', 'None retained', '0 B stored', 'None collected', 'None collected', 'None uploaded'),
            ('Highlight', 'Unified workspace', '128K context', '2 TB capacity', '15 min daily limit', 'Entire lineup', '90 Hz micro-OLED'),
            ('Included in Premium', 'Yes', 'Yes', 'Yes', 'Yes', '&mdash;', 'Yes')]
    th = ''.join(f'<th scope="col"><a href="{s}.html">{n}</a></th>' for s, n, _ in shell.PRODUCTS)
    tr = ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(f'<td>{c}</td>' for c in r[1:]) + '</tr>\n' for r in rows)
    shell.page('compare', 'Compare DORK products', 'Find the right DORK product.',
        hero('Compare products.', 'Find the right DORK product.')
        + f'<div class="w wide"><div class="tb-x" role="region" aria-label="Product comparison" tabindex="0"><table class="cmp-t">\n<thead><tr><td></td>{th}</tr></thead>\n<tbody>\n{tr}</tbody></table></div></div>\n')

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
        hero('Page not found.', 'This page is not available.', '<div class="ctas in d2"><a class="pb" href="index.html">Return home</a><a class="pb o" href="support.html">Get support</a></div>\n'), base=True)


CAREERS_MORE = tiles('How we hire.', [('1. Apply', 'Select your title and submit the form.'), ('2. Review', 'Applications are reviewed individually.'), ('3. Offer', 'One pay band. No negotiation.')]) \
    + tiles('Benefits.', [('Remote', 'Work from anywhere.'), ('Flexible', 'Set your own schedule.'), ('Uncapped time off', 'Available from day one.'), ('Title of choice', 'Any function. Any level.')]) \
    + shell.faq([('What is the base compensation?', '$0, at every level.'), ('Can I apply for an executive role?', 'Yes. All titles are open.'), ('Is experience required?', 'All backgrounds are welcome.'), ('How is my information used?', 'See the <a href="privacy.html">Privacy Policy</a>.')])
