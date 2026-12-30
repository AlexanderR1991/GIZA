"""Check map controls, navigation, sources, private contributions and released assets."""
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import sys
import threading
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if "--live" in sys.argv:
    base = "https://alexanderr1991.github.io/GIZA/"
    for path in sorted(Path("site").rglob("*")):
        if path.is_file() and not path.name.startswith("."):
            with urlopen(base + path.relative_to("site").as_posix(), timeout=20) as res:
                assert res.read() == path.read_bytes(), str(path)
    print("All public GIZA assets match the reviewed files.")
else:
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory="site"))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
    for w, h, en in [(1366, 820, False), (390, 844, True), (320, 675, False), (1024, 800, True)]:
        page = browser.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce")
        page.set_default_timeout(7000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        get = page.locator
        home = base + ("en.html" if en else "index.html")
        assert page.goto(home).ok
        assert page.title().endswith(" · GIZA")
        expect(get("#place-name")).to_have_text("Khufu" if en else "Cheops")
        assert get("#photo").evaluate("async img=>{await img.decode();return img.naturalWidth===2048}")
        assert page.evaluate("document.documentElement.scrollWidth") <= w
        assert get("#panel").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        get("[data-place=heit]").click()
        assert page.url.endswith("#heit")
        get("[data-place=khafre]").click()
        assert page.url.endswith("#khafre")
        get("#math summary").first.click()
        get("#math input").first.press("End")
        get("#math summary").last.click()
        get("#math select").first.select_option(index=1)
        get("#measure").click()
        get("[data-place=khufu]").click()
        get("[data-place=khafre]").click()
        expect(get(".datum")).to_contain_text("486.88" if en else "486,88")
        get("#swap").click()
        expect(get(".comparison")).to_contain_text("43.30" if en else "43,30")
        get("#clear").click()
        for x in [.42, .61]:
            get("#surface").click(position={"x": get("#surface").bounding_box()["width"]*x,
                                           "y": get("#surface").bounding_box()["height"]*.6}, force=True)
        expect(get(".datum")).to_be_visible()
        get("#explore").click()
        get("#in").click()
        get("#reset").click()
        get("#layers").click()
        get("#grid").check()
        get("#sat").uncheck()
        expect(get("#photo")).to_be_hidden()
        get("#sat").check()
        page.keyboard.press("Escape")
        get("#egypt").click()
        expect(get(".cluster").first).to_be_visible()
        get(".cluster").first.click()
        get("#find").click()
        get("#query").fill("Sabu")
        get("#results button").first.click()
        expect(get("#egypt")).to_have_attribute("aria-pressed", "true")
        get("#contribute").click()
        for field in ("entry", "source", "test"):
            get("#"+field).fill("Local test")
        get("#draft button").first.click()
        with page.expect_download() as downloaded:
            get("#export").click()
        assert json.loads(downloaded.value.path().read_text())["entry"] == "Local test"
        page.reload()
        expect(get("#entry")).to_have_value("Local test")
        get("#collection").click()
        get("[data-kind=math]").click()
        assert get("#results [data-no]").count() >= 37
        get("#results [data-no]").first.click()
        expect(get(".fact .tag.math").first).to_be_visible()
        get("#collection").click()
        for target in get("#panel a").evaluate_all("els=>els.map(e=>e.href)"):
            if target.startswith(base):
                assert page.request.get(target).ok, target
        get("#credits").click()
        expect(get("#info")).to_be_visible()
        page.keyboard.press("Escape")
        page.goto(home+"#aswan")
        expect(get("#egypt")).to_have_attribute("aria-pressed", "true")
        get("#plateau").click()
        expect(get("#photo")).to_be_visible()
        expect(get("#place-name")).to_have_text("Khufu" if en else "Cheops")
        assert not errors, errors
        print("GIZA map OK", w, "EN" if en else "DE", flush=True)
        page.close()
    browser.close()
