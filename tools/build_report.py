"""2026 Annual Report: web page and the print layout behind the PDF.
Page: python3 tools/build.py. PDF: python3 tools/render_report.py"""
import shell
from build_company import quarterly

SLUG = 'annual-report-2026'
PDF = 'media/reisdork-2026-annual-report.pdf'
Q = ['Q1', 'Q2', 'Q3', 'Q4', 'FY 2026']
ENDS = ['Mar 31', 'Jun 30', 'Sep 30', 'Dec 31']

# Numerals drawn as outlines so the cover is identical on every platform. The zero is the company mark.
TWO = 'M0 739H508V633H176V632L344 483C448 393 504 324 504 225C504 89 400 0 255 0C100 0 0 103 0 257H120C120 164 170 106 255 106C334 106 383 154 383 230C383 301 338 345 265 410L0 641Z'
SIX = 'M275 751C428 751 536 650 536 503C536 363 435 260 297 260C221 260 156 292 121 348H120C120 204 173 104 284 104C351 104 395 143 406 204H528C516 85 422 0 283 0C95 0 0 157 0 398C0 622 101 751 275 751ZM275 646C198 646 138 583 138 503C138 424 199 362 276 362C354 362 413 423 413 503C413 583 352 646 275 646Z'


def numerals(id):
    ring = (f'<defs><linearGradient id="{id}" x2="1" y2="1"><stop stop-color="#fff"/><stop offset=".3" stop-color="#8e8e93"/><stop offset=".5" stop-color="#f5f5f7"/>'
            f'<stop offset=".72" stop-color="#48484a"/><stop offset="1" stop-color="#d1d1d6"/></linearGradient></defs><circle class="ar-ring" cx="929" cy="375.5" r="321" fill="none" stroke="url(#{id})" stroke-width="109"/>')
    return (f'<span class="ar-n" aria-hidden="true"><svg viewBox="0 0 1305 751" fill="currentColor"><path d="{TWO}"/>{ring}</svg>'
            f'<svg viewBox="0 0 1089 751" fill="currentColor"><path d="{TWO}"/><path transform="translate(553)" d="{SIX}"/></svg></span>')


LETTER = [
    '2026 was our first year. We closed it on plan.',
    'In December, we introduced the DORK lineup: six products, at one price, for everyone. We opened hiring at every level, on a single pay band.',
    'Revenue was $0, in line with guidance. Operating expenses were $0. We carry no debt and enter 2027 with the balance sheet we set out to build.',
    'We hold ourselves to a different measure of performance. Our products are designed for less time on screen. We do not set engagement targets, and we do not set growth targets.',
    'Our priorities for 2027 are unchanged. So is our mission: Be happier. Do nothing.',
    'Thank you for your continued confidence.',
]
SIGN = ('Office of the Chief Executive Officer', 'December 31, 2026')

HIGHLIGHTS = [('$0', 'Revenue'), ('$0', 'Debt'), ('6', 'Products introduced'), ('1:1', 'CEO pay ratio')]

DAYS = [('Jan', 31), ('Feb', 28), ('Mar', 31), ('Apr', 30), ('May', 31), ('Jun', 30), ('Jul', 31), ('Aug', 31), ('Sep', 30), ('Oct', 31), ('Nov', 30), ('Dec', 31)]
EVENTS = [(16, 'Reisdork Industries launches.', 'launch'), (16, 'Hiring opens across all levels.', 'hiring'),
          (17, 'The complete DORK lineup is introduced.', 'lineup'), (22, shell.alien('A new design for DORK Spatial.'), 'spatial-design')]

# (label, style): '' line, 'h' heading, 't' total
OPERATIONS = [('Revenue', 'h'), ('Products', ''), ('Services', ''), ('Total revenue', 't'), ('Cost of revenue', ''), ('Gross profit', 't'),
              ('Operating expenses', 'h'), ('Research and development', ''), ('Sales and marketing', ''), ('General and administrative', ''), ('Total operating expenses', 't'),
              ('Operating income', 't'), ('Interest expense', ''), ('Income before income taxes', ''), ('Provision for income taxes', ''), ('Net income', 't')]
BALANCE = [('Assets', 'h'), ('Cash and cash equivalents', ''), ('Accounts receivable', ''), ('Inventories', ''), ('Property and equipment, net', ''), ('Total assets', 't'),
           ('Liabilities', 'h'), ('Accounts payable', ''), ('Deferred revenue', ''), ('Long-term debt', ''), ('Total liabilities', 't'),
           ('Shareholders&rsquo; equity', 'h'), ('Contributed capital', ''), ('Retained earnings', ''), ('Total shareholders&rsquo; equity', 't'), ('Total liabilities and equity', 't')]
CASH = [('Operating activities', 'h'), ('Net income', ''), ('Changes in operating assets and liabilities', ''), ('Net cash from operating activities', 't'),
        ('Investing activities', 'h'), ('Purchases of property and equipment', ''), ('Net cash from investing activities', 't'),
        ('Financing activities', 'h'), ('Proceeds from borrowings', ''), ('Dividends paid', ''), ('Net cash from financing activities', 't'),
        ('Net change in cash', 't'), ('Cash, beginning of period', ''), ('Cash, end of period', 't')]
EQUITY = [('Balance, beginning of year', ''), ('Net income', ''), ('Dividends', ''), ('Balance, December 31, 2026', 't')]
EQ_COLS = ['Contributed capital', 'Retained earnings', 'Total']
STATEMENTS = [('operations', 'Statement of operations', 'Year ended December 31, 2026', Q, OPERATIONS),
              ('balance-sheet', 'Balance sheet', 'At quarter end, 2026', ENDS, BALANCE),
              ('cash-flows', 'Statement of cash flows', 'Year ended December 31, 2026', Q, CASH),
              ('equity', 'Statement of shareholders&rsquo; equity', 'Year ended December 31, 2026', EQ_COLS, EQUITY)]

OFFICERS = ['Chief Executive Officer', 'Chief Operating Officer', 'Chief Financial Officer', 'Chief Technology Officer', 'Chief People Officer']
METRICS = [('Units manufactured', '0'), ('Shipments', '0'), ('Retail stores', '0'), ('Customer data stored', '0 B'), ('Advertising spend', '$0'), ('Political spending', '$0')]
NOTES = [('Organization', 'Reisdork Industries was founded in 2026 and is privately held. The fiscal year ends December 31.'),
         ('Basis of presentation', 'Amounts are in US dollars and are unaudited.'),
         ('Revenue', 'All products are priced at $0. Revenue is recognized at the transaction price.'),
         ('Segments', 'The company reports six segments, one for each product.'),
         ('Compensation', 'Base compensation is $0 at every level. No equity awards were granted.'),
         ('Income taxes', 'No provision was recorded for fiscal year 2026.'),
         ('Debt', 'No borrowings were outstanding at any quarter end.'),
         ('Commitments and contingencies', 'None.')]
OUTLOOK = [('Revenue', '$0'), ('Growth', '0%'), ('Operating expenses', '$0'), ('Dividends', '$0')]
LEGAL = 'This report is not an offer to sell, or a solicitation to buy, any security. Outlook reflects current expectations and is subject to change.'


def grid(caption, cols, rows, first='US dollars'):
    """Financial table. Dollar signs on the first line and on totals only."""
    out, n, opened = '', len(cols), False
    for label, kind in rows:
        if kind == 'h':
            out += f'<tr class="h"><th scope="rowgroup" colspan="{n + 1}">{label}</th></tr>\n'
            continue
        v = '$0' if kind == 't' or not opened else '0'
        opened = True
        out += f'<tr{" class=sum" if kind else ""}><th scope="row">{label}</th>' + f'<td>{v}</td>' * n + '</tr>\n'
    heads = ''.join(f'<th scope="col">{c}</th>' for c in cols)
    return f'<table class="ar-t"><caption>{caption}</caption>\n<thead><tr><th scope="col">{first}</th>{heads}</tr></thead>\n<tbody>\n{out}</tbody></table>'


def plain(caption, first, cols, rows):
    heads = ''.join(f'<th scope="col">{c}</th>' for c in cols)
    body = ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(f'<td>{c}</td>' for c in r[1:]) + '</tr>\n' for r in rows)
    return f'<table class="ar-t"><caption>{caption}</caption>\n<thead><tr><th scope="col">{first}</th>{heads}</tr></thead>\n<tbody>\n{body}</tbody></table>'


def segments(link=True):
    return plain('Results by product', 'US dollars', ['Price', 'Revenue', 'Operating income'],
                 [(f'<a href="{s}.html">{n}</a>' if link else n, '$0', '$0', '$0') for s, n, _ in shell.PRODUCTS])


def compensation():
    return plain('Executive compensation', 'US dollars', ['Salary', 'Bonus', 'Equity', 'Total'], [(o, '$0', '$0', '$0', '$0') for o in OFFICERS])


def calendar():
    """One dot per day; announcement days are filled."""
    on = sorted({d for d, *_ in EVENTS})
    rows = ''
    for m, n in DAYS:
        marks = ''.join(f'<circle cx="{d * 10 - 5}" cy="5" r="4"/>' for d in on) if m == 'Dec' else ''
        rows += f'<div><span>{m}</span><svg viewBox="0 0 310 10"><path d="M5 5H{n * 10 - 5}"/>{marks}</svg></div>\n'
    return f'<div class="ar-cal" role="img" aria-label="Calendar of 2026. Announcements on December 16, 17 and 22.">\n{rows}</div>'


def dl(rows, cls):
    return f'<dl class="{cls}">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows) + '</dl>'


def charts():
    return ('<div class="perf-g">\n' + quarterly('Net income', 'line', 'Line chart. Net income was $0 in each quarter of fiscal year 2026.')
            + quarterly('Long-term debt', 'bars', 'Bar chart. Long-term debt was $0 at the end of each quarter of fiscal year 2026.') + '</div>\n')


def promo():
    """Investors page feature."""
    return (f'<section class="ar-p"><div class="rv"><div><h2><span class="ar-v">2026 </span>Annual Report</h2><p>Shareholder letter and full financial statements.</p>'
            f'<div class="ctas"><a class="pb" href="{SLUG}.html">Read the report</a><a class="pb o" href="{PDF}">Download PDF</a></div></div>{numerals("arp")}</div></section>\n')


def build():
    p = f'{SLUG}.html'
    links = ''.join(f'<a class="ov" href="{p}#{i}">{t}</a>' for i, t in (('letter', 'Letter'), ('year', 'Year'), ('results', 'Results'), ('financials', 'Financials'), ('notes', 'Notes')))
    bar = f'<div class="pn"><div class="w"><b>2026 Annual Report</b><div class="pl-nav">{links}<a class="pb" href="{PDF}">Download PDF</a></div></div></div>\n\n'
    news = ''.join(f'<li><time datetime="2026-12-{d}">December {d}</time><a href="newsroom.html#{i}">{t}</a></li>\n' for d, t, i in EVENTS)
    stat = ''.join(f'<details id="{i}"{" open" if i == "operations" else ""}><summary>{t}<small>{when}</small></summary>\n{grid(t, c, r)}\n</details>\n' for i, t, when, c, r in STATEMENTS)
    shell.page(SLUG, '2026 Annual Report', 'Shareholder letter and full financial statements.', f'''<section class="ar-c">
<h1><span class="ar-k in">Reisdork Industries</span>{numerals("arc")}<span class="ar-s in d2"><span class="ar-v">2026 </span>Annual Report</span></h1>
</section>
<section class="ar-hl">
<div class="w">
{dl([(b, a) for a, b in HIGHLIGHTS], "ar-big")}
</div>
</section>
<section class="ar-l" id="letter">
<div class="w">
<h2>To our shareholders</h2>
<div>
{"".join(f"<p>{x}</p>{chr(10)}" for x in LETTER)}<p class="ar-sig"><b>{SIGN[0]}</b><time datetime="2026-12-31">{SIGN[1]}</time></p>
</div>
</div>
</section>
<section class="ar-x" id="year">
<div class="w">
<h2>The year.</h2>
{calendar()}
<ol class="ar-ev">
{news}</ol>
</div>
</section>
<section class="ar-x" id="results">
<div class="w">
<h2>Results.</h2>
{charts()}<div class="ar-seg">{segments()}</div>
</div>
</section>
<section class="ar-x" id="financials">
<div class="w">
<h2>Financial statements.</h2>
<div class="ar-st">
{stat}</div>
</div>
</section>
<section class="ar-x" id="compensation">
<div class="w ar-two">
<h2>Compensation.</h2>
<div class="ar-one">{compensation()}</div>
</div>
</section>
<section class="ar-x" id="metrics">
<div class="w ar-two">
<h2>Operating metrics.</h2>
{dl(METRICS, "ar-m")}
</div>
</section>
<section class="ar-x" id="notes">
<div class="w ar-two">
<h2>Notes.</h2>
<ol class="ar-no">
{"".join(f"<li><h3>{a}</h3><p>{b}</p></li>{chr(10)}" for a, b in NOTES)}</ol>
</div>
</section>
<section class="ar-o" id="outlook">
<div class="w">
<h2>2027 outlook.</h2>
{dl(OUTLOOK, "ar-big")}
<p>{LEGAL}</p>
<div class="ctas"><a class="pb" href="{PDF}">Download PDF</a><a class="pb o" href="investors.html">Investors</a></div>
</div>
</section>''', css=('report',), before=bar)


def print_html():
    """Fixed US Letter pages for the PDF."""
    n = [1]

    def pg(title, body, cls=''):
        n[0] += 1
        return f'<section class="p {cls}">\n<header><span>Reisdork Industries</span><span>2026 Annual Report</span></header>\n{f"<h2>{title}</h2>" if title else ""}\n{body}\n<div class="no">{n[0]}</div>\n</section>\n'

    st = {i: f'<div class="stm"><h3>{t}</h3><p class="when">{when}. Unaudited.</p>{grid(t, c, r)}</div>' for i, t, when, c, r in STATEMENTS}
    ev = ''.join(f'<li><time>December {d}</time><b>{t}</b></li>' for d, t, _ in EVENTS)
    toc = [('Letter to shareholders', 3), ('The year', 4), ('Results', 5), ('Financial statements', 6), ('Compensation and metrics', 9), ('Notes', 10), ('2027 outlook', 11)]
    pages = f'<section class="p cov"><h1><span>Reisdork Industries</span>{numerals("a1")}<em><span class="ar-v">2026 </span>Annual Report</em></h1></section>\n'
    pages += pg('At a glance.', dl([(b, a) for a, b in HIGHLIGHTS], 'ar-big') + '<ol class="toc">' + ''.join(f'<li><span>{t}</span><span>{k}</span></li>' for t, k in toc) + '</ol>')
    pages += pg('To our shareholders', '<div class="let">' + ''.join(f'<p>{x}</p>' for x in LETTER) + f'<p class="sig"><b>{SIGN[0]}</b>{SIGN[1]}</p></div>', 'lt')
    pages += pg('The year.', calendar() + f'<ol class="ev">{ev}</ol>')
    pages += pg('Results.', charts() + segments(False))
    pages += pg('Financial statements.', st['operations'])
    pages += pg('', st['balance-sheet'])
    pages += pg('', st['cash-flows'] + st['equity'], 'dense')
    pages += pg('Compensation and metrics.', compensation() + dl(METRICS, 'ar-m'))
    pages += pg('Notes.', '<ol class="ar-no">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in NOTES) + '</ol>')
    pages += pg('2027 outlook.', dl(OUTLOOK, 'ar-big') + f'<p class="lg">{LEGAL}</p>', 'blk')
    pages += '<section class="p cov bk"><i></i><p>Building nothing today for a better tomorrow.</p><small>Copyright &copy; 2026 Reisdork Industries. All rights reserved.</small></section>\n'
    assert n[0] == 11
    return shell.alienize(f'<!DOCTYPE html>\n<html lang="en" data-theme="light">\n<head>\n<meta charset="utf-8">\n<title>Reisdork Industries 2026 Annual Report</title>\n'
                          f'<link rel="stylesheet" href="style.css">\n<link rel="stylesheet" href="report.css">\n<link rel="stylesheet" href="tools/report-print.css">\n</head>\n<body>\n{pages}</body>\n</html>\n')
