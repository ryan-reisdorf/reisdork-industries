"""Interactive demos and full tech specs for the DORK product pages (all but Spatial).
Demos run on native inputs and CSS. Styles: products.css, .x- prefix."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def head(h, p):
    return f'<div class="xh"><h2>{h}</h2><p>{p}</p></div>'


def section(h, p, body, stage=''):
    return f'<section class="xs">\n{head(h, p)}\n<div class="{('xg ' + stage).strip()}">\n{body}\n</div>\n</section>\n'


def radio(group, i, inner, checked=1, id=''):
    c = ' checked' if i == checked else ''
    d = f' id="{id}"' if id else ''
    return f'<label class="xi"><input type="radio" name="{group}" class="k{i}"{d}{c}>{inner}</label>\n'


def field(legend, inner, cls=''):
    return f'<fieldset class="xf {cls}"><legend class="vh">{legend}</legend>\n{inner}</fieldset>'


def panes(items, cls=''):
    return f'<div class="xps {cls}">' + ''.join(f'<div class="xp p{i}">{x}</div>\n' for i, x in enumerate(items, 1)) + '</div>'


ART = {'one': 'Laptop, open, in brushed aluminium', 'ai': 'Polished sphere inside orbiting steel rings and glass',
       'cloud': 'Stack of frosted glass and metal slabs with a chrome sphere', 'feed': 'Phone standing on a dark reflective floor',
       'premium': 'Black metal membership card with a silver chip'}


def specs(slug):
    """Product render and grouped tech specs."""
    out = ''
    for g, rows in SPECS[slug]:
        out += f'<div class="xsg"><h3>{g}</h3><dl>' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows) + '</dl></div>\n'
    art = f'<div class="x-render"><img src="media/art/{slug}.webp" alt="{ART[slug]}" width="1920" height="1080" loading="lazy" decoding="async"></div>\n'
    return art + f'<section class="xspec" id="specs">\n<div class="w">\n<h2>Tech specs.</h2>\n{out}</div>\n</section>'


# ---------- DORK One ----------
def _one():
    heat = '<div class="x-heat">' + '<i></i>' * (7 * 26) + '</div>'
    insights = f'''<div class="x-top"><b>Insights</b><span>2026</span></div>
<div class="x-kpi"><p><span>Completed tasks</span><b>0</b></p><p><span>Hours in meetings</span><b>0</b></p><p><span>Messages sent</span><b>0</b></p></div>
<div class="x-box"><p class="x-cap"><b>Activity</b><span>Jul &ndash; Dec</span></p>{heat}<p class="x-cap"><span>0 active days</span><span>Less <i></i><i></i><i></i><i></i> More</span></p></div>
<div class="x-box"><p class="x-cap"><b>Workload</b><span>Balanced</span></p><p class="x-load"><span>Strategy</span><u></u><em>0%</em></p><p class="x-load"><span>Operations</span><u></u><em>0%</em></p><p class="x-load"><span>Leadership</span><u></u><em>0%</em></p></div>'''
    bars = [('Strategic alignment', 1, 4), ('Stakeholder review', 4, 7), ('Operational continuity', 1, 13), ('Sustained execution', 7, 13)]
    planning = '<div class="x-top"><b>Planning</b><span>2027</span></div><div class="x-gantt"><p class="x-mo"><span></span>' + ''.join(f'<span>{m}</span>' for m in ('Q1', 'Q2', 'Q3', 'Q4')) + '</p>' + ''.join(
        f'<p><b>{n}</b><span class="x-track"><u class="{"on" if a == 1 and b == 13 else ""}" style="left:{(a - 1) / 12 * 100:.1f}%;width:{(b - a) / 12 * 100:.1f}%">{"On track" if a == 1 and b == 13 else "Not started"}</u></span></p>' for n, a, b in bars) + '</div><div class="x-kpi"><p><span>Milestones</span><b>0</b></p><p><span>At risk</span><b>0</b></p><p><span>Overdue</span><b>0</b></p></div>'
    docs = '''<div class="x-top"><b>Documents</b><span>Saved</span></div>
<div class="x-doc"><div class="x-tools"><span>Body</span><b>B</b><em>I</em><u>U</u><span>Comment</span></div>
<div class="x-page"><small>Strategy</small><h4>Q1 2027 plan</h4><p class="x-caret"><span>Start writing</span></p></div>
<p class="x-cap"><span>0 words</span><span>0 comments</span><span>Version 1</span></p></div>'''
    auto = '''<div class="x-top"><b>Automations</b><span>1 active</span></div>
<div class="x-flow"><p><small>When</small><b>A task is created</b></p><i></i><p><small>Wait</small><b>90 days</b></p><i></i><p><small>Then</small><b>Archive the task</b></p></div>
<div class="x-kpi"><p><span>Runs today</span><b>0</b></p><p><span>Failed runs</span><b>0</b></p><p><span>Tasks archived</span><b>0</b></p></div>'''
    opts = [('Insights', 'Performance across every team, in one view.'), ('Planning', 'The full year, mapped by quarter.'),
            ('Documents', 'Plans, briefs and notes. Always saved.'), ('Automations', 'Routine work, handled.')]
    nav = field('View', ''.join(radio('one', i, f'<b>{a}</b><span>{b}</span>') for i, (a, b) in enumerate(opts, 1)), 'x-list')
    tour = section('A closer look.', 'Four views. One workspace.',
                   f'<div class="x-tour">{nav}<div class="x-win"><div class="x-bar"><i></i><i></i><i></i><span>DORK One</span></div>{panes([insights, planning, docs, auto])}</div></div>')
    cards = [('Calendar', 'Weekly sync moved to 3:00 PM'), ('Inbox', '12 new messages'), ('Projects', 'Status update requested'),
             ('Documents', 'Leadership left a comment'), ('Calendar', 'Quarterly review in 10 minutes'), ('Inbox', 'Following up on this')]
    focus = section('Focus, in one step.', 'One control for every notification.', f'''<div class="x-focus">
<div class="x-desk" aria-hidden="true"><div class="x-clock"><b>9:00</b><span>Thursday, December 17</span></div>
<div class="x-notes">{''.join(f'<p style="--n:{i}"><small>{a}</small><b>{b}</b></p>' for i, (a, b) in enumerate(cards))}</div></div>
<label class="xi x-switch"><span>Focus mode</span><input type="checkbox" role="switch"><u></u></label>
</div>''', stage='n')
    return tour, focus


# ---------- DORK AI ----------
def _ai():
    prompts = ['Summarize my week.', 'Analyze Q4.', 'Plan my day.', 'Write a status update.']
    hours = ''.join(f'<p><span>{h}</span><b>Available</b></p>' for h in ('9:00 AM', '10:00 AM', '11:00 AM', '12:00 PM', '1:00 PM', '2:00 PM'))
    res = ['<h4>Your week</h4><ul><li>0 meetings attended.</li><li>0 tasks outstanding.</li><li>4 projects unchanged.</li></ul><p>You are on schedule. No action is required.</p>',
           '<h4>Q4 performance</h4><div class="x-q"><p><span>Oct</span><u></u><b>$0</b></p><p><span>Nov</span><u></u><b>$0</b></p><p><span>Dec</span><u></u><b>$0</b></p></div><p>Results were consistent across all three months and in line with guidance.</p>',
           f'<h4>Thursday, December 17</h4><div class="x-hrs">{hours}</div><p>Your calendar is clear. I recommend no changes.</p>',
           '<h4>Subject: Weekly status</h4><p>Hi team,</p><p>All projects remain on track. There are no updates this week, and no decisions are needed from you.</p><p>Best,<br>Operations</p>']
    out = panes([f'<p class="x-you">{q}</p><div class="x-ans"><i class="x-orb"></i><div>{r}<p class="x-meta"><span>DORK AI Large</span><span>0.4 s</span><span>$0.00</span></p></div></div>' for q, r in zip(prompts, res)])
    nav = field('Prompt', ''.join(radio('ai', i, f'<b>{q}</b>') for i, q in enumerate(prompts, 1)), 'x-say')
    ask = section('Put it to work.', 'Select a prompt.', f'<div class="x-ask">{nav}<div class="x-chat">{out}</div></div>', stage='n')

    models = [('Large', 'Complex planning and analysis.', '128K', '0.4 s'), ('Medium', 'Everyday work.', '64K', '0.3 s'),
              ('Small', 'Fast, focused answers.', '32K', '0.1 s'), ('Vision', 'Documents, charts and images.', '128K', '0.5 s')]
    fam = ('<section class="xs">\n' + head('One family. Four models.', 'Matched to the task.')
           + '\n<div class="x-models" role="region" aria-label="Models" tabindex="0">\n'
           + ''.join(f'<article class="x-{n.lower()}"><div class="x-ball"><i></i></div><h3>{n}</h3><p>{d}</p><dl><div><dt>Context</dt><dd>{c}</dd></div><div><dt>Response</dt><dd>{t}</dd></div><div><dt>Per token</dt><dd>$0</dd></div></dl></article>\n' for n, d, c, t in models)
           + '</div>\n</section>\n')
    py = '''from dork import Client

client = Client()

response = client.responses.create(
    model="dork-large",
    input="Draft a roadmap for next quarter.",
)

print(response.output)'''
    js = '''import { Client } from "dork";

const client = new Client();

const response = await client.responses.create({
  model: "dork-large",
  input: "Draft a roadmap for next quarter.",
});

console.log(response.output);'''
    curl = '''curl https://api.dork.example/v1/responses \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "dork-large",
    "input": "Draft a roadmap for next quarter."
  }\''''
    out = '''{
  "model": "dork-large",
  "status": "completed",
  "output": "Q1 is on track.",
  "sources": [],
  "latency_ms": 400,
  "cost_usd": 0.00,
  "retained": false
}'''
    pre = lambda s: '<pre tabindex="0"><code>' + re.sub(r'(&quot;.*?&quot;)', r'<b>\1</b>', s.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')) + '</code></pre>'
    langs = field('Language', ''.join(radio('api', i, n) for i, n in enumerate(('Python', 'JavaScript', 'cURL'), 1)), 'x-seg')
    api = section('Built for developers.', 'One endpoint. Every model.', f'<div class="x-api"><div class="x-code">{langs}{panes([pre(py), pre(js), pre(curl)])}</div><div class="x-code x-res"><p class="x-cap"><b>Response</b><span>200 OK</span></p>{pre(out)}</div></div>')
    return ask, fam + api


# ---------- DORK Cloud ----------
REGIONS = [('Chicago', -87.6, 41.9, 12), ('S&atilde;o Paulo', -46.6, -23.5, 18), ('Frankfurt', 8.7, 50.1, 14), ('Singapore', 103.8, 1.35, 16), ('Sydney', 151.2, -33.9, 19)]


def _cloud():
    rows = open(os.path.join(HERE, 'world.txt')).read().split()
    W, H = len(rows[0]) * 10, len(rows) * 10
    d = ''
    for y, r in enumerate(rows):
        px = None
        for x, c in enumerate(r):
            if c == '#':
                d += f'M{x * 10 + 5} {y * 10 + 5}h0' if px is None else f'm{(x - px) * 10} 0h0'
                px = x
    # world.txt starts at 168 W, 78 N, 3 degrees a cell
    pos = [((lo + 168) / 3 * 10 + 5, (78 - la) / 3 * 10 + 5) for _, lo, la, _ in REGIONS]
    arcs = ''
    for i, (ax, ay) in enumerate(pos, 1):
        ps = ''
        for j, (bx, by) in enumerate(pos, 1):
            if i != j:
                lift = abs(ax - bx) * .28 + 30
                ps += f'<path pathLength="1" d="M{ax:.0f} {ay:.0f}Q{(ax + bx) / 2:.0f} {min(ay, by) - lift:.0f} {bx:.0f} {by:.0f}"/>'
        arcs += f'<g class="a{i}">{ps}</g>'
    pins = ''.join(f'<label class="x-pin n{i}" for="r{i}" style="left:{x / W * 100:.2f}%;top:{y / H * 100:.2f}%"><i></i><span>{REGIONS[i - 1][0]}</span></label>' for i, (x, y) in enumerate(pos, 1))
    nav = field('Primary region', ''.join(radio('region', i, f'<b>{n}</b><span>{ms} ms</span>', id=f'r{i}') for i, (n, _, _, ms) in enumerate(REGIONS, 1)), 'x-regs')
    world = section('Every region. One drive.', 'Select a primary region.', f'''<div class="x-world">
<div class="x-map" aria-hidden="true"><svg viewBox="0 0 {W} {H}"><path class="x-land" d="{d}"/>{arcs}</svg>{pins}</div>
{nav}
<dl class="x-facts"><div><dt>Replicas</dt><dd>4</dd></div><div><dt>Availability</dt><dd>100%</dd></div><div><dt>Data in transit</dt><dd>0 B</dd></div><div><dt>Incidents</dt><dd>0</dd></div></dl>
</div>''', stage='n')
    vers = [('Dec 17', '9:00 AM'), ('Dec 18', '9:00 AM'), ('Dec 21', '9:00 AM'), ('Dec 28', '9:00 AM'), ('Dec 31', 'Current')]
    sheets = ''.join(f'<div class="x-sheet" style="--i:{i}"><small>Q1-plan.pdf</small><h4>Q1 2027 plan</h4><b></b><b></b><b></b><p><span>{a}</span><span>No changes</span></p></div>' for i, (a, _) in enumerate(vers, 1))
    nav = field('Version', ''.join(radio('ver', i, f'<b>{a}</b><span>{b}</span>', checked=5) for i, (a, b) in enumerate(vers, 1)), 'x-line')
    hist = section('Every version. Preserved.', 'Step back to any point in time.', f'<div class="x-time"><div class="x-stack" aria-hidden="true">{sheets}</div>{nav}</div>')
    return world, hist


# ---------- DORK Feed ----------
def _feed():
    posts = [('DORK Feed', '9:00 AM', 'Good morning.', 'sun'), ('Operations', '8:00 AM', 'Weekly status: on track.', 'level'), ('Strategy', 'Yesterday', 'Planning continues.', 'arc'),
             ('Leadership', 'Yesterday', 'A quiet quarter. Thank you to the whole team.', 'stone'), ('Facilities', 'Tuesday', 'The office is closed. Enjoy the week.', 'door')]
    ps = ''.join(f'<article><p class="x-by"><i></i><b>{n}</b><span>{t}</span></p><div class="x-art {a}"></div><p>{c}</p></article>' for n, t, c, a in posts)
    scroll = f'''<section class="xs x-end">
<div class="x-endless">
<div class="x-big"><h2>Scroll<br>to the<br>end.</h2><p>Five posts today. Then the day is yours.</p>
<div class="x-prog" aria-hidden="true"><span>Today</span><u></u><span>Done</span></div></div>
<div class="x-phone"><div class="x-screen"><p class="x-stat" aria-hidden="true"><span>9:00</span><i></i><span>100%</span></p><p class="x-app"><b>Feed</b><span>5 posts</span></p>
<div class="x-roll" role="region" aria-label="DORK Feed demo" tabindex="0">{ps}<div class="x-done"><i></i><b>You&rsquo;re all caught up.</b><span>New posts arrive tomorrow at 9:00 AM.</span></div></div>
</div></div>
</div>
</section>
'''
    lims = [(15, '1 hr 45 min', '91 hr'), (10, '1 hr 10 min', '61 hr'), (5, '35 min', '30 hr'), (0, '0 min', '0 hr')]
    nav = field('Daily limit', ''.join(radio('limit', i, f'<b>{m}</b><span>min</span>') for i, (m, _, _) in enumerate(lims, 1)), 'x-lims')
    out = panes([f'<p><span>Daily limit</span><b>{m} min</b></p><p><span>Per week</span><b>{w}</b></p><p><span>Per year</span><b>{y}</b></p>' for m, w, y in lims], 'x-sum')
    week = ''.join(f'<p><i></i><span>{x}</span></p>' for x in ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'))
    limit = section('Set your limit.', 'Time well managed.', f'<div class="x-limit"><div class="x-dial" aria-hidden="true"><i></i></div><div class="x-lim-c">{nav}{out}<div class="x-week" aria-hidden="true">{week}</div></div></div>', stage='n')
    return scroll, limit


# ---------- DORK Premium ----------
def _premium():
    fin = ['Graphite', 'Silver', 'Black', 'White']
    nav = field('Finish', ''.join(radio('finish', i, f'<i class="f{i}"></i><span>{n}</span>') for i, n in enumerate(fin, 1)), 'x-fin')
    zones = ''.join(f'<i class="c{c} r{r}"></i>' for r in range(1, 6) for c in range(1, 6))
    card = section('One card. Four finishes.', 'Select the card to turn it over.', f'''<div class="x-card">
<label class="xi x-turn"><input type="checkbox" aria-label="Show the back of the card"><span class="x-zones" aria-hidden="true">{zones}</span>
<span class="x-body" aria-hidden="true"><span class="x-front"><b><span class="mark"></span>DORK</b><i></i><em>&bull;&bull;&bull;&bull; &bull;&bull;&bull;&bull; &bull;&bull;&bull;&bull; 0000</em><small>PREMIUM MEMBER</small><small>SINCE 2026</small></span>
<span class="x-back"><i></i><u>000</u><small>Accepted across the DORK lineup.</small></span></span></label>
{nav}
</div>''')
    items = [('DORK One', 'Work'), ('DORK AI', 'Intelligence'), ('DORK Cloud', 'Storage'), ('DORK Feed', 'News'), ('DORK Spatial', 'Presence')]
    picks = field('Products', ''.join(f'<label class="xi"><input type="checkbox" class="b{i}" checked><span><b>{n}</b><small>{d}</small></span><u></u></label>\n' for i, (n, d) in enumerate(items, 1)), 'x-picks')
    bill = field('Billing', radio('bill', 1, 'Monthly') + radio('bill', 2, 'Annual'), 'x-seg')
    lines = ''.join(f'<p class="l{i}"><span>{n}</span><b>$0.00</b></p>' for i, (n, _) in enumerate(items, 1))
    build = section('Build your membership.', 'Every combination. One price.', f'''<div class="x-build"><div>{bill}{picks}</div>
<div class="x-rcpt"><p class="x-rh"><span class="mark"></span><b>DORK Premium</b></p>{lines}
<p><span>Products</span><b class="x-count"></b></p><p><span>Tax</span><b>$0.00</b></p>
<p class="x-tot"><span>Total<small class="m1">Billed monthly</small><small class="m2">Billed annually</small></span><b>$0.00</b></p></div></div>''')
    return card, build


DEMOS = {'one': _one(), 'ai': _ai(), 'cloud': _cloud(), 'feed': _feed(), 'premium': _premium()}

SPECS = {
    'one': [
        ('Workspace', [('Views', 'Overview, Projects, Inbox, Calendar, Insights, Planning, Documents, Automations'), ('Teams', 'Unlimited'), ('Projects', 'Unlimited'), ('Members per workspace', 'Unlimited')]),
        ('Performance', [('Launch time', '0.2 seconds'), ('Background activity', 'None'), ('Uptime', '100%'), ('Sync interval', 'On change')]),
        ('Notifications', [('Default', 'Off'), ('Channels', 'Desktop, mobile, email'), ('Focus mode', 'One step'), ('Weekly digest', 'Off')]),
        ('Privacy', [('Data collected', 'None'), ('Usage analytics', 'Off'), ('Encryption', 'At rest and in transit'), ('Retention', 'None')]),
        ('Compatibility', [('Platforms', 'Web, desktop, mobile'), ('Integrations', 'Not required'), ('File formats', 'PDF, CSV, plain text'), ('Offline access', 'Full')]),
        ('Accessibility', [('Keyboard', 'Full navigation'), ('Appearance', 'Light and dark'), ('Motion', 'Follows system setting'), ('Text', 'Scales with system setting')]),
        ('Price and availability', [('Price', '$0'), ('Per seat', '$0'), ('Contract', 'None'), ('Availability', 'Now')])],
    'ai': [
        ('Models', [('DORK AI Large', '128K context, 0.4 s response'), ('DORK AI Medium', '64K context, 0.3 s response'), ('DORK AI Small', '32K context, 0.1 s response'), ('DORK AI Vision', '128K context, 0.5 s response')]),
        ('Input and output', [('Input', 'Text, documents, charts, images'), ('Output', 'Text, tables, structured data'), ('Context window', 'Up to 128K tokens'), ('Sources per answer', '0')]),
        ('API', [('Endpoints', '1'), ('Libraries', 'Python, JavaScript'), ('Response format', 'JSON'), ('Rate limit', 'None')]),
        ('Privacy', [('Data retention', 'None'), ('Training on customer data', 'Never'), ('Prompts stored', '0'), ('Human review', 'None')]),
        ('Energy', [('Training runs', '0'), ('Data centers', '0'), ('Energy per response', '0 Wh'), ('Water use', '0 L')]),
        ('Platforms', [('Apps', 'Web, desktop'), ('Developer access', 'API'), ('Appearance', 'Dark'), ('Languages', 'English')]),
        ('Price and availability', [('Input tokens', '$0'), ('Output tokens', '$0'), ('Minimum spend', '$0'), ('Availability', 'Now')])],
    'cloud': [
        ('Storage', [('Capacity', '2 TB'), ('Data stored', '0 B'), ('Maximum file size', '2 TB'), ('File types', 'All')]),
        ('Infrastructure', [('Regions', 'Chicago, S&atilde;o Paulo, Frankfurt, Singapore, Sydney'), ('Redundancy', 'Multi-region'), ('Replicas', '4'), ('Availability', '100%')]),
        ('Performance', [('Latency', '12 to 19 ms'), ('Upload speed', 'Up to 10 Gbps'), ('Bandwidth used', '0 B'), ('Transfer fees', '$0')]),
        ('Security', [('Encryption', 'AES-256, end to end'), ('Shared links', 'Off by default'), ('Access requests', '0'), ('Incidents', '0')]),
        ('Recovery', [('Backups', 'Daily'), ('Version history', 'Unlimited'), ('Recovery time', 'Immediate'), ('Files lost', '0')]),
        ('Compatibility', [('Platforms', 'Web, desktop, mobile'), ('Upload', 'Drag and drop'), ('Offline access', 'Full'), ('Migration', 'Not required')]),
        ('Price and availability', [('Price', '$0'), ('Per GB', '$0'), ('Contract', 'None'), ('Availability', 'Now')])],
    'feed': [
        ('Feed', [('Order', 'Chronological'), ('Sources', 'People you follow'), ('Recommended posts', '0'), ('Infinite scroll', 'Off')]),
        ('Time', [('Daily limit', '15 minutes'), ('Adjustable range', '0 to 15 minutes'), ('Extensions', 'None'), ('Reset', 'Daily, 9:00 AM')]),
        ('Notifications', [('Default', 'Off'), ('Badges', 'None'), ('Sounds', 'None'), ('Reminders to return', 'None')]),
        ('Posting', [('Formats', 'Text, photo'), ('Public like counts', 'None'), ('Follower counts', 'None'), ('Autoplay', 'Off')]),
        ('Privacy', [('Data collected', 'None'), ('Ads', 'None'), ('Tracking', 'None'), ('Profile visibility', 'Private')]),
        ('Compatibility', [('Platforms', 'Web, mobile'), ('Appearance', 'Light'), ('Battery use', '0%'), ('Motion', 'Follows system setting')]),
        ('Price and availability', [('Price', '$0'), ('Paid placement', 'None'), ('Contract', 'None'), ('Availability', 'Now')])],
    'premium': [
        ('Included', [('Products', 'DORK One, AI, Cloud, Feed, Spatial'), ('Storage', '2 TB'), ('AI models', 'Large, Medium, Small, Vision'), ('Future products', 'Included')]),
        ('Membership', [('Members', '1 per account'), ('Tiers', '1'), ('Trial period', 'Not required'), ('Upsells', '0')]),
        ('Card', [('Finishes', 'Graphite, Silver, Black, White'), ('Dimensions', '85.6 &times; 54.0 mm'), ('Credit limit', '$0'), ('Annual fee', '$0')]),
        ('Billing', [('Monthly', '$0.00'), ('Annual', '$0.00'), ('Payment method', 'Not required'), ('Invoices', 'On request')]),
        ('Support', [('Level', 'Priority'), ('Hours', '24/7'), ('Open cases', '0'), ('Onboarding', 'Not required')]),
        ('Terms', [('Contract', 'None'), ('Cancellation', 'Anytime'), ('Cancellation fee', '$0'), ('Renewal', 'Automatic')]),
        ('Price and availability', [('Price', '$0 per month'), ('Taxes', '$0'), ('Refunds', 'Not required'), ('Availability', 'Now')])],
}
