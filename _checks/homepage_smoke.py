"""Optional local regression: python _checks/homepage_smoke.py (Playwright + Chromium)."""
import os
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


ROOT = Path(os.environ.get("SITE_ROOT", Path(__file__).resolve().parents[1]))
NO9 = "https://apps.apple.com/app/id6833599518"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Storefront(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=ROOT))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        cls.home = f"http://127.0.0.1:{server.server_port}/"
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"))
        cls.addClassCleanup(cls.browser.close)

    def page(self, lang, mobile):
        context = self.browser.new_context(
            locale=lang, viewport={"width": 393 if mobile else 1280, "height": 852},
            has_touch=mobile, is_mobile=mobile, reduced_motion="reduce")
        self.addCleanup(context.close)
        # Assert the browser's navigation intent offline, without visiting stores or sending analytics.
        def route(r):
            if r.request.url.startswith(self.home):
                r.continue_()
            elif urlsplit(r.request.url).hostname == "apps.apple.com":
                r.fulfill(body="test destination", content_type="text/plain")
            else:
                r.abort()
        context.route("**/*", route)
        return context.new_page()

    def check_catalog(self, lang, mobile):
        page = self.page(lang, mobile)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(self.home)
        cards = page.locator("#grid article")
        # Compute the expected set from the catalog, not from the site's filtering function.
        catalog = page.evaluate("window.GAMES")
        expected = {g["name"]: g for g in catalog if g["status"] == "live" and g.get("stores")}
        self.assertIn("No.9", expected)
        self.assertEqual(set(cards.locator("h3").all_inner_texts()), set(expected))
        self.assertEqual(int(page.locator("#countGames").inner_text()), len(expected))
        self.assertEqual(int(page.locator("#countGroups").inner_text()), len({g["group"] for g in expected.values()}))
        self.assertEqual(page.locator("html").get_attribute("lang"), lang)
        self.assertTrue(page.locator("#featuredStore").is_visible())
        self.assertEqual(page.locator("#featuredStore").get_attribute("href"), NO9)
        self.assertEqual(page.locator("#featuredStore").inner_text(),
                         "App Store’dan indir" if lang == "tr" else "Download on the App Store")
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 393 if mobile else 1280)

        for card in cards.all():
            game = expected[card.locator("h3").inner_text()]
            self.assertEqual(card.locator(".store").evaluate_all("a => a.map(x => x.href)"),
                             [store["url"] for store in game["stores"]])

        activate = lambda el: el.tap() if mobile else el.press("Enter")
        groups = ["all"] + [k for k in ["sport", "tycoon", "casual", "puzzle"]
                            if any(g["group"] == k for g in expected.values())]
        chips = page.locator("#filters button").all()
        self.assertEqual(len(groups), len(chips))
        for chip, group in zip(chips, groups):
            activate(chip)
            self.assertEqual(chip.get_attribute("aria-pressed"), "true")
            if not mobile:
                self.assertTrue(chip.evaluate("b => b === document.activeElement"))
            labels = cards.locator("h3").all_inner_texts()
            self.assertEqual(len(labels), int(chip.locator("span").inner_text()))
            self.assertEqual(set(labels), {name for name, g in expected.items()
                                          if group == "all" or g["group"] == group})
            self.assertTrue(all("status-live" in (c.get_attribute("class") or "") for c in cards.all()))
        activate(page.locator("#filters button").first)
        self.assertEqual(set(cards.locator("h3").all_inner_texts()), set(expected))
        activate(page.locator("#lang"))
        self.assertEqual(page.locator("html").get_attribute("lang"), "en" if lang == "tr" else "tr")
        page.reload()
        self.assertEqual(page.locator("html").get_attribute("lang"), "en" if lang == "tr" else "tr")
        self.assertEqual(cards.count(), len(expected))

        # The legal directory intentionally stays available, including unpublished titles.
        activate(page.locator("#pmenuBtn"))
        legal = page.locator("#pmenuList a")
        self.assertEqual(legal.count(), page.evaluate("window.PRIVACY.length"))
        self.assertTrue(legal.filter(has_text="Tiny Ferry Company").is_visible())
        page.keyboard.press("Escape")

        with page.expect_popup() as popup:
            activate(cards.filter(has=page.get_by_role("heading", name="No.9", exact=True)).locator("a.store"))
        popup.value.wait_for_url(NO9)
        popup.value.close()
        activate(page.locator("#featuredStore"))
        page.wait_for_url(NO9)
        self.assertEqual(errors, [])

    def test_desktop_tr(self):
        self.check_catalog("tr", False)

    def test_desktop_en(self):
        self.check_catalog("en", False)

    def test_touch_tr(self):
        self.check_catalog("tr", True)

    def test_touch_en(self):
        self.check_catalog("en", True)

    def test_unlisted_or_test_only_records_fail_closed(self):
        page = self.page("en", False)
        js = (ROOT / "assets/js/games.js").read_text()
        # Exercise loss of a release as well as an unfinished game with a plausible link.
        js += """
        GAMES.find(g=>g.id==='no9').stores = [{name:'App Store',url:'https://testflight.apple.com/join/demo'}];
        GAMES.find(g=>g.id==='tiny-ferry').stores = [{name:'App Store',url:'https://apps.apple.com/app/id123'}];
        GAMES.push({...GAMES[0],id:'testing',name:'CLOSED TEST',stores:[{name:'Play',url:'https://play.google.com/apps/testing/pkg'}]});
        GAMES.push({...GAMES[0],id:'soon',name:'PREVIEW',status:'soon',stores:[{name:'App Store',url:'https://apps.apple.com/app/id123'}]});
        GAMES.push({...GAMES[0],id:'missing',name:'NO LINK',stores:[]});
        """
        page.route("**/assets/js/games.js", lambda r: r.fulfill(body=js, content_type="application/javascript"))
        page.goto(self.home)
        self.assertFalse(page.locator("#featured").is_visible())
        for chip in page.locator("#filters button").all():
            chip.click()
            self.assertTrue({"No.9", "Tiny Ferry Company", "CLOSED TEST", "PREVIEW", "NO LINK"}.isdisjoint(
                page.locator("#grid h3").all_inner_texts()))
        self.assertEqual(int(page.locator("#countGames").inner_text()),
                         int(page.locator("#filters button").first.locator("span").inner_text()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
