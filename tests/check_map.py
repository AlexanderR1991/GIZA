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


def check_reports(page, en, width):
    get = page.locator
    reports = json.loads(Path("site/berichte.json").read_text())
    numbers = sorted(r["number"] for r in reports)
    archive = "reports.html" if en else "berichte.html"
    expect(get("#tools a")).to_have_count(1)
    expect(get("#tools h1 + a.vera-project")).to_be_visible()
    expect(get("#tools h1 span:not(.sr)")).to_be_visible()
    project = page.get_by_role("link", name="a Vera Project", exact=True)
    expect(project).to_be_visible()
    expect(project).to_have_attribute("href", f"https://alexanderr1991.github.io/Vera/{'en' if en else 'de'}/")
    expect(get("#report-list li")).to_have_count(len(numbers))
    assert get("#berichte").bounding_box()["y"] >= get("#map").bounding_box()["height"]
    get("#expand").click()
    expect(get("#berichte")).to_have_attribute("inert", "")
    page.keyboard.press("Escape")
    expect(get("#expand")).to_have_attribute("aria-pressed", "false")
    get("#three").click()
    expect(get("#world")).to_be_visible()
    model = page.frame_locator("#world iframe")
    expect(model.locator("#welt")).to_be_visible()
    expect(model.locator("header")).to_be_hidden()
    expect(model.locator("#chapters [data-scene]")).to_have_count(7)
    get("#world .close").click()
    expect(get("#world")).to_be_hidden()
    get("#find").click()
    get("#query").fill("Issue 02" if en else "Folge 02")
    expect(get('#results a[href="berichte/02.html"]')).to_be_visible()
    get("#finder .close").click()
    get("#berichte").scroll_into_view_if_needed()
    expect(get("#report-list li")).to_have_count(len(numbers))
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    expect(get("#report-list li").first).to_have_id(f"folge-{numbers[-1]:02d}")
    get("#report-order").select_option("asc")
    expect(get("#report-list li").first).to_have_id(f"folge-{numbers[0]:02d}")
    get("#report-query").fill("02")
    expect(get("#report-list li")).to_have_count(1)
    total = len(numbers)
    expect(get("#report-count")).to_have_text(f"1 of {total} reports" if en else f"1 von {total} Berichten")
    get("#report-topic").select_option("Vermessung")
    expect(get("#report-empty")).to_be_visible()
    get("#report-topic").select_option("Nordfront")
    expect(get("#folge-02")).to_be_visible()
    page.reload()
    expect(get("#report-query")).to_have_value("02")
    expect(get("#report-topic")).to_have_value("Nordfront")
    get("#report-clear").click()
    expect(get("#report-count")).to_have_text(f"{total} reports" if en else f"{total} Berichte")
    expect(get("#report-list li")).to_have_count(len(numbers))
    for n in ("03", "02", "01"):
        row = get("#folge-"+n)
        assert row.locator("img").evaluate("async img=>{img.loading='eager';await img.decode();return img.naturalWidth>0}")
        with page.expect_download() as downloaded:
            row.locator(".save").click()
        assert downloaded.value.path().read_bytes() == Path("site/berichte/"+n+".html").read_bytes()
        row.locator("h3 a").click()
        expect(get("h1")).to_have_text(next(r["title"][0] for r in reports if r["number"] == int(n)))
        assert page.evaluate("document.documentElement.scrollWidth") <= width
        if n == "03":
            expect(get("#difference")).to_have_text("21,59 mm")
            get("#north").click()
            expect(get("#difference")).to_have_text("7,62 mm")
            get("#station").fill("31.25")
            expect(get("#difference")).to_have_text("0,00 mm")
            get("#reset").click()
            get("#south").click()
            expect(get("#difference")).to_have_text("21,59 mm")
            expect(get("#east")).to_have_text("+19,7 mm")
            get("#flat").click()
            expect(get("#mid")).to_have_text("+5,5 mm")
            get("#extend").click()
            expect(get("#mid")).to_have_text("−19,8 mm")
            expect(get("#east")).to_have_text("+22,0 mm")
            get("#offset").click()
            expect(get("#mid")).to_have_text("−10,1 mm")
            expect(get("#east")).to_have_text("+22,0 mm")
            get("#center").click()
            expect(get("#mid")).to_have_text("−19,8 mm")
            with page.expect_download() as exported:
                get("#download").click()
            result = json.loads(exported.value.path().read_bytes())
            assert abs(result["line_minus_mid_mm"]["south"] - 21.59) < 1e-8
        elif n == "02":
            expect(get("#winner")).to_contain_text("liegt um")
            get("#oldSky").click()
            expect(get("#oldSky")).to_have_attribute("aria-pressed", "true")
        else:
            expect(get("#dist")).to_have_text("26,74 m")
            get("#flip").click()
            expect(get("#dist")).to_have_text("81,12 m")
        get("header .archive").click()
        expect(get("li[aria-current=location]")).to_have_id("folge-"+n)
    page.goto(base+archive+"?q=02#folge-02")
    expect(get("#report-query")).to_have_value("02")
    expect(get("li[aria-current=location]")).to_have_id("folge-02")
    assert page.url.endswith(("en.html" if en else "index.html")+"?q=02#folge-02")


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
        assert get("#tools").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        expect(get("#report-list li a.title").first).to_be_attached()
        if w<=850:
            expect(get("#inspector")).to_be_hidden()
            get("#explore").click()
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
        expect(get("#panel .group")).to_have_count(4)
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
        check_reports(page, en, w)
        assert not errors, errors
        print("GIZA map OK", w, "EN" if en else "DE", flush=True)
        page.close()
    browser.close()
