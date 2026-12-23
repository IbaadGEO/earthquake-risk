"""Record docs/globe.webp for the README: the live page, one turn of the globe while every test year plays through.

Needs `pip install playwright pillow` and Google Chrome (or `playwright install chromium` and drop channel=).
"""
import functools
import http.server
import io
import threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).parent / "docs"
W, H, FRAMES, MS = 1200, 660, 120, 90
# Keep a handle on the globe so each frame can set the view exactly.
HOOK = "let make; Object.defineProperty(window, 'Globe', {set(v) { make = v; }, get() { return function (...a) { return window.G = new make(...a); }; }});"
CSS = "aside > :not(#stat, #record, .key), .key.two, #tip { display:none !important; } aside { display:flex; flex-direction:column; justify-content:center; gap:14px; } #stage { cursor:none; }"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(DOCS)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    shots = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": W, "height": H})
        page.add_init_script(HOOK)
        page.goto(f"http://127.0.0.1:{server.server_port}/")
        page.wait_for_function("window.G && document.querySelector('#stat h2')")
        page.add_style_tag(content=CSS)
        page.wait_for_timeout(9000)  # the page draws every year's map in the background
        page.evaluate("document.querySelector('#play').click()")
        for i in range(FRAMES):
            page.evaluate("""async f => {
                const d = document.querySelector('#day');
                d.value = Math.round(f * d.max); d.oninput({target: d});
                G.pointOfView({lat: 4, lng: 150 - 360 * f});
                for (let i = 0; i < 4; i++) await new Promise(requestAnimationFrame);
            }""", i / FRAMES)
            shots.append(Image.open(io.BytesIO(page.screenshot())).convert("RGB").resize((960, 528), Image.LANCZOS))
        browser.close()
    server.shutdown()
    out = DOCS / "globe.webp"
    shots[0].save(out, save_all=True, append_images=shots[1:], duration=MS, loop=0, quality=62, method=4)
    print(out.name, len(shots), "frames", out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
