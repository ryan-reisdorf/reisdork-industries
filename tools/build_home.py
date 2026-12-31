"""Homepage blocks that depend on other pages: the customer story (customers.html) and the hero film button (film.html); run: python3 tools/build.py"""
import os

STORY = '''<section class="cu-s">
<div class="cu-t"><h2>Customer stories.</h2><div><blockquote>&ldquo;Our teams noticed first. Then our clients did.&rdquo;</blockquote><p>Imke Vandersoll, Chief Operating Officer<br>Corrow Tarrowby</p></div></div>
<a class="cu-f" href="customers.html#corrow-tarrowby" data-cursor="Watch" aria-label="Watch the Corrow Tarrowby story"><img src="media/story-a.jpg" width="1280" height="720" alt="" loading="lazy" decoding="async"><i></i></a>
<div class="cu-n rv"><p><b>41</b><i aria-hidden="true"></i><span class="vh">to</span><b>0</b></p><div><h3>Recurring meetings a week.</h3><a class="lk" href="customers.html">All customer stories</a><small>Customer stories are illustrative. People, companies and results shown are fictional.</small></div></div>
</section>'''


def story():
    return STORY if os.path.exists('customers.html') else ''


def cta():
    href, text = ('film.html', 'Watch the film') if os.path.exists('film.html') else ('compare.html', 'Compare products')
    return f'<a class="pb o" href="{href}">{text}</a>'
