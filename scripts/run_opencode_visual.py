"""Headless CPU previews for the optional OpenCode Gallery story."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image
from check_localized_visual import configure_report_stream, load_tree

TITLES = {
    "en": "Transfer overview",
    "zh-Hans": "传输概览",
    "zh-Hant": "傳輸概覽",
    "ja": "転送の概要",
}


def inspect(tree, png, locale, width, height):
    assert tree["viewport"] == [width, height] and tree["scale"] == 1
    with Image.open(png) as image:
        assert image.size == (width, height)
        assert len(image.convert("RGB").getcolors(width * height)) > 2
    elements = tree["elements"]
    assert any(e.get("text") == TITLES[locale] for e in elements)
    for key, role in [
        ("preview-ready", "note"),
        ("preview-progress", "progressbar"),
        ("preview-cycle", "button"),
        ("preview-empty", "note"),
        ("recent-notes", "note"),
        ("recent-assets", "note"),
        ("recent-report", "note"),
    ]:
        matches = [e for e in elements if e.get("key") == key]
        assert len(matches) == 1, (key, matches)
        element = matches[0]
        assert element.get("role") == role, (key, element)
        x, y, w, h = element["rect"]
        assert x >= 0 and w > 0 and x + w <= width + .1 and h > 0, (key, element)
        assert y >= 0 and y + h <= height + .1, (key, element)


def main():
    configure_report_stream()
    binary = Path(sys.argv[1]).resolve()
    out = Path(__file__).resolve().parents[1] / "evidence/opencode-visual"
    out.mkdir(parents=True, exist_ok=True)
    count = 0
    for locale in TITLES:
        for theme in ("light", "dark"):
            for width in (320, 900):
                name = f"{locale}_{theme}_{width}"
                env = {k: v for k, v in os.environ.items() if not k.startswith("GALLERY_")}
                env.update(RUNE_CPU_FIRST="only", GALLERY_STORY="opencode", GALLERY_LOCALE=locale,
                           GALLERY_THEME=theme, GALLERY_LARGER_TEXT=str(int(width == 320)))
                png, tree = out / f"{name}.png", out / f"{name}.json"
                with (out / f"{name}.log").open("w", encoding="utf-8") as log:
                    subprocess.run([str(binary), "--native", "--snap", str(png), "--tree", str(tree),
                                    "--size", f"{width}x650", "--scale", "1", "--settle"],
                                   env=env, stdout=log, stderr=subprocess.STDOUT, timeout=30, check=True)
                inspect(load_tree(tree), png, locale, width, 650)
                print(name, hashlib.sha256(png.read_bytes()).hexdigest(), flush=True)
                count += 1
    assert count == 16
    print(f"Verified {count} OpenCode CPU previews", flush=True)


if __name__ == "__main__":
    main()
