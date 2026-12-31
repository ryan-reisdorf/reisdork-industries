"""Customer stories: customers.html and the caption tracks. Every person, company and result is fictional."""
import shell

STORIES = [
    dict(film='a', slug='corrow-tarrowby', company='Corrow Tarrowby', person='Imke Vandersoll', role='Chief Operating Officer',
         lines=['We had 41 recurring meetings a week.', 'We brought in DORK One. Within a month, the calendar was clear.', 'Our teams noticed first. Then our clients did.', 'We have kept it that way.'],
         title='A clear calendar, company-wide.', quote='Our teams noticed first. Then our clients did.', product=('one', 'DORK One'),
         was='41', now='0', unit='Recurring meetings a week', facts=[('Industry', 'Advisory'), ('Employees', '640'), ('Rollout', '30 days')],
         results=[('100%', 'Calendar availability'), ('12 hr', 'Returned to each employee, every week'), ('0', 'Notifications')]),
    dict(film='b', slug='nordelund-supply', company='Nordelund Supply', person='Dell Harrowick', role='Head of Operations',
         lines=['We were storing 1.2 million documents.', 'DORK Cloud asked us which ones we needed.', 'It was a short conversation.', 'Today, the whole company runs from a single folder.'],
         title='1.2 million documents. One folder.', quote='It was a short conversation.', product=('cloud', 'DORK Cloud'),
         was='1.2M', now='1', unit='Items under management', facts=[('Industry', 'Distribution'), ('Employees', '2,100'), ('Rollout', 'One afternoon')],
         results=[('100%', 'Of files accounted for'), ('0 B', 'Storage in use'), ('$0', 'Annual storage cost')]),
    dict(film='c', slug='skerrow-ferries', company='Skerrow Ferries', person='Osric Pellwaine', role='Fleet Captain',
         lines=['Our crews were spending four hours a day on their phones.', 'With DORK Feed, it&rsquo;s 15 minutes. Then it&rsquo;s finished for the day.', 'People look up now.', 'It&rsquo;s a good view.'],
         title='Eyes on the horizon.', quote='People look up now.', product=('feed', 'DORK Feed'),
         was='4 hr', now='15 min', unit='Daily screen time, per crew member', facts=[('Industry', 'Passenger transport'), ('Crew', '380'), ('Vessels', '9')],
         results=[('94%', 'Less time on screen'), ('3 hr 45 min', 'Returned to each crew member, every day'), ('0', 'Ads served')]),
]
NOTE = 'Customer stories are illustrative. People, companies and results shown are fictional.'


def _calendar():
    """A working week: 41 meetings, then none."""
    import random
    r, out, left = random.Random(7), [], 41
    for d in range(5):
        k = 9 if d == 2 else 8
        rows = sorted(r.sample(range(1, 11), k))
        out += [f'<i style="grid-area:{h}/{d + 1};--d:{(d * 3 + h) * 22}ms"></i>' for h in rows]
        left -= k
    assert left == 0
    days = ''.join(f'<b>{d}</b>' for d in ('Mon', 'Tue', 'Wed', 'Thu', 'Fri'))
    return f'<div class="cs-cal"><div class="cs-days">{days}</div><div class="cs-grid">{"".join(out)}</div></div>'


def _files():
    n = 240
    return '<div class="cs-files">' + ''.join(f'<i style="--d:{(k * 37) % n * 3}ms"></i>' for k in range(n)) + '<span></span></div>'


def _day():
    ticks = ''.join(f'<b>{t}</b>' for t in ('6 AM', '9 AM', '12 PM', '3 PM', '6 PM', '9 PM'))
    seen = [(4, 4), (12, 4), (19, 6), (29, 6), (37, 7), (47, 6), (55, 8), (67, 5), (76, 6), (86, 7), (95, 5)]   # 64 units = 4 hr of the 15 shown; the first is 15 min
    return '<div class="cs-day"><div class="cs-sky">' + ''.join(f'<i style="left:{x}%;width:{w * 6.25 / 15:.2f}%;--d:{k * 45}ms"></i>' for k, (x, w) in enumerate(seen)) + f'</div><div class="cs-hours">{ticks}</div></div>'


DEMO = {'a': ('Weekly calendar', _calendar), 'b': ('Document library', _files), 'c': ('Time on screen, one day', _day)}


def film(s):
    n = s['film']
    return f'''<figure class="cs-film" data-cursor="Play">
<video controls playsinline preload="none" width="1280" height="720" poster="media/story-{n}.jpg" aria-label="{s['company']} customer story">
<source src="media/story-{n}.mp4" type="video/mp4">
<track kind="captions" srclang="en" label="English" src="media/story-{n}.vtt" default>
</video>
<figcaption><b>{s['person']}</b>{s['role']}, {s['company']}</figcaption>
</figure>'''


def story(s):
    n, (p, pn) = s['film'], s['product']
    label, demo = DEMO[n]
    facts = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [*s['facts'], ('Product', f'<a class="lk" href="{p}.html">{pn}</a>')])
    res = ''.join(f'<li class="rv"><b>{a}</b>{b}</li>' for a, b in s['results'])
    return f'''<article class="cs cs-{n}" id="{s['slug']}">
<header class="cs-h rv"><p>{s['company']}</p><h2>{s['title']}</h2></header>
{film(s)}
<blockquote class="cs-q rv"><p>&ldquo;{s['quote']}&rdquo;</p></blockquote>
<dl class="cs-f">{facts}</dl>
<div class="cs-m">
<input type="radio" name="cs-{n}" id="cs-{n}0" checked><input type="radio" name="cs-{n}" id="cs-{n}1">
<div class="cs-t"><h3>{label}</h3><div class="cs-seg"><label for="cs-{n}0">Before</label><label for="cs-{n}1">With {pn}</label></div></div>
<p class="cs-n"><span>{s['was']}</span><span>{s['now']}</span><small>{s['unit']}</small></p>
<div class="cs-v" aria-hidden="true">{demo()}</div>
</div>
<ul class="cs-r">{res}</ul>
</article>'''


def vtt():
    """Captions follow the cut: tools/cut_stories.py writes each line's start and end to tools/story-cues.json."""
    import json, html
    cues = json.load(open('tools/story-cues.json'))
    t = lambda x: f'00:00:{x:06.3f}'
    for s in STORIES:
        body = '\n\n'.join(f'{t(a)} --> {t(b)}\n{html.unescape(l)}' for (a, b), l in zip(cues[s['film']], s['lines']))
        open(f"media/story-{s['film']}.vtt", 'w').write(f'WEBVTT\n\n{body}\n')


def build():
    vtt()
    index = ''.join(f'<li><a href="#{s["slug"]}"><span>{s["company"]}</span><small>{s["product"][1]}</small></a></li>\n' for s in STORIES)
    shell.page('customers', 'Customer stories', 'Measurable outcomes, at every scale.', f'''<section class="cs-top">
<h1 class="in">Customer<br><span>stories.</span></h1>
<p class="in d1">Measurable outcomes, at every scale.</p>
<ul class="cs-i in d2">
{index}</ul>
</section>
{chr(10).join(story(s) for s in STORIES)}
<section class="cs-end"><h2 class="rv">Find the right product.</h2><a class="pb" href="compare.html">Compare products</a><p>{NOTE}</p></section>''', css=('stories',))
