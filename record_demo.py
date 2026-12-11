"""
Record a demo to an mp4. No API call is made.

Two pages can be recorded:
  default  rebuilds outputs/demo.html, opens it in autoplay mode
           (demo.html?play) and records until the walkthrough ends
           -> outputs/demo.mp4
  --sms    records the 1-minute scripted mock-up demo_sms.html (Gérard over
           text messages, the three-drink night session, the sandbox)
           -> outputs/demo_sms.mp4

One-time setup (not in requirements.txt — only the person recording needs it):
    pip install playwright imageio-ffmpeg
    playwright install chromium ffmpeg

Usage:
    python record_demo.py                  # 1920x1080, outputs/demo.mp4
    python record_demo.py --sms            # outputs/demo_sms.mp4
    python record_demo.py --size 1280x720
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import build_demo_ui

try:
    import imageio_ffmpeg
    from playwright.sync_api import sync_playwright
except ImportError:
    raise SystemExit(
        "Missing recording tools. Run:\n"
        "  pip install playwright imageio-ffmpeg\n"
        "  playwright install chromium ffmpeg"
    )


TIMEOUT_MS = 600_000
SMS_PAGE = Path("demo_sms.html")


def parse_size() -> tuple[int, int]:
    if "--size" in sys.argv:
        width, _, height = sys.argv[sys.argv.index("--size") + 1].partition("x")
        return int(width), int(height)
    return 1920, 1080


def main() -> None:
    width, height = parse_size()
    if "--sms" in sys.argv:
        if not SMS_PAGE.exists():
            raise SystemExit(f"Missing {SMS_PAGE}.")
        url = SMS_PAGE.resolve().as_uri()
        # The page counts its own seconds; 60 is the end of the story.
        finished = "document.getElementById('secs').textContent === '60'"
        output, length = Path("outputs/demo_sms.mp4"), "about one minute"
        output.parent.mkdir(exist_ok=True)
    else:
        url = f"{build_demo_ui.build().resolve().as_uri()}?play"
        finished = "window.demoFinished === true"
        output, length = Path("outputs/demo.mp4"), "a few minutes"

    with tempfile.TemporaryDirectory() as tmp:
        print(f"Recording {url.rsplit('/', 1)[-1]} at {width}x{height} ({length})...")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            context = browser.new_context(
                viewport={"width": width, "height": height},
                record_video_dir=tmp,
                record_video_size={"width": width, "height": height},
                color_scheme="light",
            )
            page = context.new_page()
            page.goto(url)
            page.wait_for_function(finished, timeout=TIMEOUT_MS, polling=200)
            page.wait_for_timeout(1500)  # hold the closing frame
            context.close()  # flushes the video file
            browser.close()

        recording = next(Path(tmp).glob("*.webm"))
        print("Converting to mp4...")
        subprocess.run(
            [
                imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
                "-i", str(recording),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-r", "30",
                "-movflags", "+faststart",
                str(output),
            ],
            check=True,
        )

    size_mb = output.stat().st_size / 1_000_000
    print(f"Wrote {output} ({size_mb:.1f} MB)")
    if sys.platform == "darwin":
        print(f"Open it with:  open {output}")
    elif shutil.which("explorer.exe"):
        print("Open it from Windows with:  explorer.exe outputs")


if __name__ == "__main__":
    main()
