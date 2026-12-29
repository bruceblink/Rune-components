"""Headless CPU evidence for static empty list messages."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image
from check_localized_visual import configure_report_stream, load_tree

EXPECTED = {
    "en": {
        "sift": ["No articles yet.", "No articles match this search.", "Try another search or source."],
        "pap": ["No example agents.", "No example tasks match.", "Try another task filter."],
    },
    "zh-Hans": {
        "sift": ["暂无文章。", "没有匹配搜索的文章。", "请尝试其他搜索词或来源。"],
        "pap": ["没有示例代理。", "没有匹配的示例任务。", "请尝试其他任务筛选条件。"],
    },
    "zh-Hant": {
        "sift": ["目前沒有文章。", "沒有符合搜尋條件的文章。", "請嘗試其他搜尋字詞或來源。"],
        "pap": ["沒有範例代理。", "沒有符合條件的範例任務。", "請嘗試其他任務篩選條件。"],
    },
    "ja": {
        "sift": ["記事はまだありません。", "検索に一致する記事はありません。", "別の検索語または情報源を試してください。"],
        "pap": ["サンプルエージェントはありません。", "一致するサンプルタスクはありません。", "別のタスクフィルターを試してください。"],
    },
}


def contained(inner, outer):
    x, y, w, h = inner
    ox, oy, ow, oh = outer
    return x >= ox - .1 and y >= oy - .1 and x + w <= ox + ow + .1 and y + h <= oy + oh + .1


def inspect(tree, png, words, width, height, scale):
    assert tree["viewport"] == [width, height] and tree["scale"] == scale
    with Image.open(png) as image:
        assert image.size == (width * scale, height * scale)
        assert len(image.convert("RGB").getcolors(image.width * image.height)) > 2
    elements = tree["elements"]
    bottom = 0
    for key, label, lines in [
        ("empty-short", words[0], words[:1]),
        ("empty-described", "\n".join(words[1:]), words[1:]),
    ]:
        matches = [e for e in elements if e.get("key") == key]
        assert len(matches) == 1, (key, matches)
        note = matches[0]
        assert note.get("role") == "note" and note.get("label") == label, (key, note)
        assert not note.get("focusable", False), (key, note)
        x, y, w, h = note["rect"]
        assert w > 0 and h > 0 and y >= bottom - .1, (key, note)
        assert contained(note["rect"], [0, 0, width, height]), (key, note)
        bottom = y + h
        for line in lines:
            visible = [e for e in elements if e.get("text") == line]
            assert len(visible) == 1, (key, line)
            for bound in ("rect", "inkBounds"):
                if bound in visible[0]:
                    assert contained(visible[0][bound], note["rect"]), (key, visible[0])


def main():
    configure_report_stream()
    binary = Path(sys.argv[1]).resolve()
    out = Path(__file__).resolve().parents[1] / "evidence/empty-state-visual"
    out.mkdir(parents=True, exist_ok=True)
    count = 0
    for locale, products in EXPECTED.items():
        for product, words in products.items():
            for theme in ("light", "dark"):
                name = f"{locale}_{product}_{theme}"
                enhanced = theme == "dark"
                width, height, scale = 240, 400, 2 if enhanced else 1
                env = {k: v for k, v in os.environ.items() if not k.startswith("GALLERY_")}
                env.update(RUNE_CPU_FIRST="only", GALLERY_STORY="empty-state", GALLERY_LOCALE=locale,
                           GALLERY_PRODUCT=product, GALLERY_THEME=theme,
                           GALLERY_LARGER_TEXT=str(int(enhanced)),
                           GALLERY_HIGH_CONTRAST=str(int(enhanced)))
                png, tree = out / f"{name}.png", out / f"{name}.json"
                with (out / f"{name}.log").open("w", encoding="utf-8") as log:
                    subprocess.run([str(binary), "--native", "--snap", str(png), "--tree", str(tree),
                                    "--size", f"{width}x{height}", "--scale", str(scale), "--settle"],
                                   env=env, stdout=log, stderr=subprocess.STDOUT, timeout=30, check=True)
                inspect(load_tree(tree), png, words, width, height, scale)
                print(name, hashlib.sha256(png.read_bytes()).hexdigest(), flush=True)
                count += 1
    assert count == 16
    print(f"Verified {count} empty state CPU stories", flush=True)


if __name__ == "__main__":
    main()
