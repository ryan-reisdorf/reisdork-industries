"""Build the whole site. Run from repo root: python3 tools/build.py"""
import glob
import shell, build_company, build_products, build_spatial, build_home  # noqa: E401 (products and spatial write on import)

build_company.build()
shell.sync('index', 'Reisdork Industries', 'Building nothing today for a better tomorrow.', css=('home',),
           blocks={'cta': build_home.cta(), 'stories': build_home.story(), 'news': build_company.news_strip(), 'ferro': build_spatial.TILE})
shell.sync('careers', 'Careers at Reisdork', 'Now hiring across all levels.', blocks={'more': build_company.CAREERS_MORE})
shell.sync('one', 'DORK One', 'Our most advanced platform yet.',
           blocks={'bar': shell.bar('one', 'DORK One'), 'extras': shell.extras('one')})

urls = sorted(f[:-5] for f in glob.glob('*.html') if f != '404.html')
open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{shell.BASE}{"" if u == "index" else u + ".html"}</loc></url>\n' for u in urls) + '</urlset>\n')
