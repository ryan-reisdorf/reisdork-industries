# Reisdork Industries

Building nothing today for a better tomorrow.

Static HTML and CSS, served by GitHub Pages from `main`.

- Hand-written: `index.html`, `careers.html`, `one.html`, `style.css`, `products.css`.
- Generated: every other page, plus the shared head, menu, footer and marked blocks in the hand-written pages.
- Edit `tools/`, then run `python3 tools/build.py`.
- Launch film and hero loop: `node tools/film/capture.js one` (also `feed`, `loop`), then `tools/film/render.py SCENE`, then `tools/film/edit.py film` or `hero`. Needs `bpy`, numpy, Pillow, ffmpeg and Playwright.
- Custom domain: change `ORIGIN` and `ROOT` in `tools/shell.py`.
