# Reisdork Industries

Building nothing today for a better tomorrow.

Static HTML and CSS with light first-party JavaScript for motion, served by GitHub Pages from `main`.

- Hand-written: `index.html`, `careers.html`, `one.html`, `style.css`, `home.css` (homepage only), `products.css`, `motion.js`, `ring.js`.
- Motion hooks: class `rv` (scroll reveal), `data-tilt="8"` with optional `data-tilt-area` parent, `data-cursor="Label"`, `video[data-ambient]` with optional sibling `[data-pause]` button, `canvas[data-ring]`.
- Generated: every other page, plus the shared head, menu, footer and marked blocks in the hand-written pages.
- Edit `tools/`, then run `python3 tools/build.py`.
- Custom domain: change `ORIGIN` and `ROOT` in `tools/shell.py`.
