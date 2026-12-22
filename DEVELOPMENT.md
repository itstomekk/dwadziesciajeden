# Development

Static rebuild of dwadziesciajeden.pl, the Polish Bitcoin-only community in the TwentyOne network. Invitation requests use a separate Cloudflare Worker + D1 project in `signup-worker/`.

- Live: https://dwadziesciajeden.pl (GitHub Pages custom domain, DNS at Njalla, owned by a colleague)
- Repo: https://github.com/itstomekk/dwadziesciajeden (GitHub Pages from `docs/` on `main`)

## Build

```bash
python3 build.py           # content/*.json + assets/ -> docs/ (stdlib only)
python3 qa/serve.py &      # http://127.0.0.1:8721/
cd qa && C:/Python314/python.exe qa_run.py   # Playwright Firefox gates
```

Defaults build the live site (root base, indexable, `docs/CNAME`). The old project-path preview needs `DJ_BASE=/dwadziesciajeden DJ_SITE_URL=https://itstomekk.github.io/dwadziesciajeden DJ_NOINDEX=1` and must never be pushed.

`python` in the interactive shell may resolve to Python 3.11; use `python3` (3.14) for the build.
The invitation Worker (`https://dj-invitations.kolotom.workers.dev`) stores requests in D1 and sends no e-mail. See `signup-worker/README.md`; check `/health` returns `ready: true` before publishing the site form.

## Content

| File | What |
|---|---|
| `content/imported.json` | Pages and posts imported from the old Ghost site (via `import_content.py`) |
| `content/artykuly.json` | New articles written for this site (e.g. Bitcoin w Parlamencie) |
| `content/kronika.json` | Chronicle, curated from @21BitcoinPolska posts and the community chat (no member names) |
| `content/projekty.json` | Our projects and friendly projects |
| `content/inicjatywy.json` | Polish projects, organizations, events, translation work, chats |
| `content/biblioteka.json` | Books, sites, recordings in Polish |
| `content/bujac.json` | Podcast Bujać!: 18 episodes for `/bujac/` (curated from the `itstomekk/bujac-archiwum` repo `data/episodes.json`; thumbnails in `assets/bujac/` are the archive's no-text illustrations at 640px; E10 date deliberately empty, it is only a later Spotify date) |
| `content/zasady.json` | Community rules and the TwentyOne concept |
| `content/miasta.json` | City index |
| `content/btcmap-pl.json` | BTC Map snapshot for Poland (from `tools/fetch_btcmap.py`), drawn by `assets/mapa.js` |

Generated extras: `/rss.xml` (articles + chronicle), `/llms.txt`, `/llms-full.txt`, Markdown twins (`<page>/index.md`), `sitemap.xml`, `search.json`.

## English version (/en/)

The English site is a second generator, `en_site.py`, called at the end of `build()`; the Polish build is untouched
except for the PL | EN switcher and `hreflang` links in `layout()`. Pages: `/en/`, `/en/why-bitcoin/`, `/en/education/`,
`/en/bitcoin-in-poland/`, `/en/projects/` (+ `/en/projects/<id>/`), `/en/chronicle/`, `/en/articles/`, `/en/glossary/`, `/en/rules/`,
`/en/join/`, `/en/bujac/`, city pages (`/en/warsaw/` …) and the translated posts. English search is `search-en.json`, feed `/en/rss.xml`,
Markdown index `/en/llms.txt`. The English white paper stays at `/bitcoin-whitepaper/en/`.

- Content: `content/en/*.json` mirrors the Polish files key for key (same ids, urls, order); only the human text changes. `description_pl`
  keeps its key but holds English. `content/en/articles.json` = translated records of `imported.json` + `artykuly.json` (+ `slug_en`);
  `content/en/_src_articles.json` is its Polish source slice. `mission_page_en.py` is the English twin of `mission_page.py`.
  Rules for translators: `content/en/_BRIEF.md`.
- New or changed Polish content needs the matching English edit. `python tools/check_translation.py content/<f>.json content/en/<f>.json`
  checks structure and untouched fields; the build prints `en_site WARN ... out of step` and `qa/qa_en.py` fails (`en-parity`) when entries are missing.
- Page map PL <-> EN is `STATIC` + translated slugs in `en_site.prepare()`; a new page needs an entry there to get the switcher and hreflang.
- JS strings: `assets/site.js` and `assets/mapa.js` switch on `<html lang="en">`.
- QA: `DJ_BASE= DJ_QA_PORT=<port> C:/Python314/python.exe qa/qa_en.py` (12 gates) next to `qa/qa_run.py`.

## Invitation Worker

The Worker and its D1 schema live in `signup-worker/`.

```bash
cd signup-worker
npm install
npm test
```

Requests are stored only; read them with `GET /admin/export` (Bearer `ADMIN_KEY`, `?format=csv` for CSV). Nostr DM pings are optional. Secrets are kept outside the repository.

`source-archive/` (gitignored) holds raw captures: Ghost dump, Wayback, X media, and Telegram topic exports.
See `HANDOFF.md` for state and the plan.

## Map (Bitcoinowa Mapa Polski + city pages)

`/bitcoinowa-mapa-polski/` and every city page render our own map (`btcmap_app()` in build.py, `assets/mapa.js`,
styles `.bmap*` at the end of `assets/site.css`), not the btcmap.org iframe. Leaflet 1.9.4 and Leaflet.markercluster 1.5.3
are vendored in `assets/vendor/` (licenses alongside). Tiles: OpenStreetMap standard, shown in grayscale by CSS
(CARTO did not resolve from the owner's network).

Refresh the data, then rebuild:

```bash
python tools/fetch_btcmap.py   # BTC Map v4 places inside the PL polygon; city/voivodeship from Nominatim, cached in source-archive/btcmap/
python build.py
```

Filters: category (ATMs and exchanges off by default on the country map, on for city pages), payment (Lightning,
on-chain, contactless; all selected must match), city, freshness (confirmed in 1 or 2 years), search; list grouped by
city, voivodeship or category. Filter state lives in the query string (`?kat=…&platnosc=ln&miasto=…&grupuj=woj&q=…`).
City pages lock the city by the name in `content/miasta.json`, which must match the Nominatim/OSM city name.
