# yokbi.github.io

Yokbi Games, served by GitHub Pages at https://yokbi.github.io from `main`.

Plain HTML/CSS/JS, no build step.

- `assets/js/games.js` — every game on the site (name, status, platforms, TR/EN text). Add a game here.
- `assets/js/site.js` — interface text (TR/EN) and rendering; placeholder tiles for games without final art.
- `img/games/` — 256px card icons, also used by the Privacy menu; `img/no9/` — No.9 screenshots, one set per language.
  `burger.webp`, `otowash.webp` and `usta-masasi.webp` are placeholders: those games have no icon in their repos yet.
  `cancel-chase.webp` is the app icon from `Assets/_Project/Art/Icon/icon-1024.png` in `escapewoke`.
- A game that is out in a store gets `status: "live"` and its store pages in `stores` in `games.js`; the home
  page features only live games with a public HTTPS store URL. Its cards, genre filters and
  counts share that released catalog. Supported URLs: public Apple App Store listings and Google
  Play app-detail pages. Verify the listing publicly before marking a game live; closed tests do not count.
  Keep unreleased entries and their support/privacy URLs for testers and store review.
- `no9/` — No.9 support page and privacy policy. Their source of truth is `docs/site/` in the
  `oyuncusimulator` repository; the App Store listing links to these URLs, so do not move them.
- `donerci/` — Dönerci Usta (Doner Master) support page, `privacy/` (EN) and `gizlilik/` (TR + KVKK).
  Source of truth is `docs/site/` in the `donersim` repository; the app's Settings and the store
  listings link to these URLs, so do not move them.
- `night-market/` — Night Market Tycoon support page and privacy policy (`privacy/`, EN + TR on one page). Source of
  truth is `site/` in the `nightmarket` repository; the store listings and consoles link to these URLs, so do not
  move them.
- `kahve/` — Kahveciler Kralı support page and privacy policy (`privacy/`, EN + TR on one page). These files are
  the only copy (the `kahvehanegame` repository has no site folder); App Store Connect links to these URLs, so do
  not move them.
- `okaan-run/` — OKAAN RUN support page and privacy policy (EN + TR on one page).
- Support page + `privacy/` (EN + TR on one page) for every other Yokbi game. Each game's
  `docs/YAYIN-STANDARDI.md` lists its URLs; store listings link to them, so do not move them once a game is
  submitted: `burger/`, `cozy-laundromat/` (copied from `site/` in `CozyLaundromat`), `fastfood/` (Burger Shop),
  `futbol-draft/`, `futbol-zipla/`, `hotel-tycoon/`, `lantern-harbor/`, `otowash/`, `mirrorlit/` (eski `prism-relay/` yalnız yönlendirme),
  `swing-state-sprint/`, `teknik-direktor/`, `tiny-ferry/` (text from `src/data/privacy.ts` in `TinyFerry`),
  `top-sektirme/`, `usta-masasi/`.
- `test/` — test and install page, two tabs (Android / iPhone, picked from the device, `#android` / `#ios` in the URL).
  Each game in `GAMES` in `test/index.html` has `pkg` (Play closed test: `play.google.com/apps/testing/<pkg>` + store
  page), `ios` (App Store id, live games) and/or `tf` (TestFlight public link code: `testflight.apple.com/join/<tf>`).
  Edit it when a game joins or leaves testing or goes live. `noindex`.
- `app-ads.txt` — AdMob publisher line for every game. Must stay at the root.

Local preview: `python3 -m http.server` and open http://localhost:8000.

Optional storefront regression (Python Playwright + Chromium): run `python _checks/homepage_smoke.py`.
Set `CHROMIUM_EXECUTABLE` to use an existing Chromium installation. The check starts its own
loopback server, tests both languages and viewport types, and does not make store requests.
