"""Build film.html and the homepage film tile. The film itself comes from tools/film/."""
import shell

LENGTH = '0:50'
CHAPTERS = [('one', '0:06'), ('ai', '0:12'), ('cloud', '0:17'), ('feed', '0:22'), ('premium', '0:28'), ('spatial', '0:32')]
_P = {s: (n, t) for s, n, t in shell.PRODUCTS}

FILM_TILE = f'''<section class="fl-tile" id="film">
<a href="film.html"><img src="media/film.jpg" width="1600" height="668" loading="lazy" alt="The DORK lineup on a dark stage: laptop, phone and card in front of a chrome ring">
<span class="fl-cap"><b>The complete DORK lineup.</b><span class="fl-play"><i></i>Watch the film<small>{LENGTH}</small></span></span></a>
</section>'''


def build():
    cards = ''.join(
        f'<a href="{s}.html"><img src="media/film-{s}.jpg" width="800" height="600" loading="lazy" alt=""><b>{_P[s][0]}</b><span>{_P[s][1]}</span></a>\n'
        for s, _ in CHAPTERS)
    shell.page('film', 'The DORK launch film', 'The complete DORK lineup, in 50 seconds.', f'''<section class="film">
<h1 class="in">The complete DORK lineup.</h1>
<p class="in d1">The launch film</p>
<video class="in d2" src="media/film.mp4" poster="media/film.jpg" width="1600" height="668" controls playsinline preload="metadata" aria-label="The DORK launch film">
<track kind="captions" src="media/film.vtt" srclang="en" label="English">
</video>
</section>
<section class="fl-ch">
<div class="w"><h2>In the film.</h2><a class="lk" href="compare.html">Compare all products</a></div>
<div class="w fl-g">
{cards}</div>
</section>
<section class="state"><div class="w rv"><small>Our mission</small><h2>Be happier. Do nothing.</h2></div></section>''', css=('film',))


if __name__ == '__main__':
    build()
