"""Exports a built Wrapped deck as carousel stills and videos.

    python3 render.py wrapped.html out            # 1080x1350 PNG per slide
    python3 render.py wrapped.html out --video    # plus an MP4 per slide and one full MP4

Needs Python Playwright, a Chrome or Chromium, and ffmpeg for --video. Claude's chat sandbox
has all three (Chrome at /usr/bin/google-chrome). Set CHROME to point at another browser.
"""
import os
import pathlib
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright

FPS = 30
CHROMES = [os.environ.get("CHROME", ""), "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    video = "--video" in sys.argv
    src, out = pathlib.Path(args[0]).resolve(), pathlib.Path(args[1] if len(args) > 1 else "out")
    (out / "stills").mkdir(parents=True, exist_ok=True)
    if video:
        if not shutil.which("ffmpeg"):
            sys.exit("ffmpeg not found: run without --video, or install ffmpeg")
        (out / "video").mkdir(exist_ok=True)
    exe = next((c for c in CHROMES if c and pathlib.Path(c).exists()), None)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        page.goto(src.as_uri())
        page.evaluate("document.fonts.ready.then(()=>true)")
        page.wait_for_timeout(800)  # let the inlined images decode
        n, hold = page.evaluate("[__wrap.n, __wrap.hold]")
        # The entrance settles well before 4 s; the background loops every 4 s.
        still_t, clip_s = 4, 4
        clips = []
        for i in range(n):
            name = f"whoop_wrapped_{i + 1:02d}"
            page.evaluate(f"__wrap.frame({i},{still_t})")
            page.screenshot(path=str(out / "stills" / f"{name}.png"))
            if video:
                clip = out / "video" / f"{name}.mp4"
                ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                       "-c:v", "mjpeg", "-i", "-", "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "18",
                                       "-preset", "veryfast", "-movflags", "+faststart", str(clip)], stdin=subprocess.PIPE)
                for k in range(clip_s * FPS):
                    page.evaluate(f"__wrap.frame({i},{k / FPS:.4f})")
                    ff.stdin.write(page.screenshot(type="jpeg", quality=90))
                ff.stdin.close()
                ff.wait()
                clips.append(clip)
            print("rendered", name, flush=True)
        browser.close()

    if video:
        listing = out / "video" / "list.txt"
        listing.write_text("".join(f"file '{c.name}'\n" for c in clips))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy",
                        str(out / "whoop_wrapped_full.mp4")], check=True)
        listing.unlink()
        print("rendered whoop_wrapped_full.mp4")


if __name__ == "__main__":
    main()
