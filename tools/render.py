#!/usr/bin/env python3
"""Render one Instagram carousel for @subnote_official in the SUBNOTE look (1080x1350 JPG per slide).

Usage: python3 tools/render.py spec.json ig/2027-02-03-off-record-09
Needs: pip install playwright && python3 -m playwright install chromium

spec.json:
{
  "series": "OFF RECORD",            # kicker in the header, e.g. "LEARN / REVERB"
  "number": "09",                    # optional, shown as "OFF RECORD / 09"
  "cover": {"title": "HITY NAHRANÉ DOMA.", "lead": "Päť nahrávok, ktoré vznikli doma."},
  "slides": [
    {"big": "$3 mil.", "title": "Ročne. Za jednu pieseň.", "body": "Text, **tučne** smie byť pár slov.", "source": "Forbes"},
    {"title": "Ako vzniká", "body": "Bez veľkého čísla je to obyčajný textový slide."}
  ]
}
Rules from the SUBNOTE manual: one amber element per slide besides the wordmark dot, numbers in "big" only, no emoji.
"""
import base64, html, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1080, 1350


def data(name, mime):
    return f"data:{mime};base64," + base64.b64encode((HERE / name).read_bytes()).decode()


def rich(text):
    t = html.escape(text or "")
    t = re.sub(r"(?<![\w])([vkszouaiVKSZOUAI]) ", "\\1\u00a0", t)  # no lone one-letter word at a line end
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t).replace("\n", "<br>")


def page(inner, series, idx, total):
    f = lambda n: data(f"fonts/{n}.woff2", "font/woff2")
    count = f'<span class="cnt">{idx:02d} / {total:02d}</span>' if idx > 1 else ""
    return f"""<!doctype html><html lang="sk"><head><meta charset="utf-8"><style>
@font-face {{ font-family: Archivo; src: url("{f("archivo-latin-wdth-normal")}") format("woff2"); font-weight: 100 900; font-stretch: 62% 125%; }}
@font-face {{ font-family: Archivo; src: url("{f("archivo-latin-ext-wdth-normal")}") format("woff2"); font-weight: 100 900; font-stretch: 62% 125%; unicode-range: U+0100-024F, U+1E00-1EFF; }}
@font-face {{ font-family: Inter; src: url("{f("inter-latin-wght-normal")}") format("woff2"); font-weight: 100 900; }}
@font-face {{ font-family: Inter; src: url("{f("inter-latin-ext-wght-normal")}") format("woff2"); font-weight: 100 900; unicode-range: U+0100-024F, U+1E00-1EFF; }}
@font-face {{ font-family: Mono; src: url("{f("jetbrains-mono-latin-500-normal")}") format("woff2"); }}
@font-face {{ font-family: Mono; src: url("{f("jetbrains-mono-latin-ext-500-normal")}") format("woff2"); unicode-range: U+0100-024F, U+1E00-1EFF; }}
* {{ box-sizing: border-box; margin: 0; }}
html, body {{ width: {W}px; height: {H}px; background: #07070A; color: #F4F2EE; overflow: hidden; }}
.s {{ position: relative; width: {W}px; height: {H}px; padding: 64px 80px 0; display: flex; flex-direction: column; }}
.top {{ display: flex; align-items: center; gap: 28px; font: 600 22px/1 Archivo; font-stretch: 120%; letter-spacing: .18em; color: #85827B; }}
.wm {{ font: 800 40px/1 Archivo; font-stretch: 70%; letter-spacing: 0; color: #F4F2EE; }}
.wm i {{ font-style: normal; color: #FFB224; }}
.kick {{ margin-left: auto; display: flex; align-items: center; gap: 18px; }}
.kick::before {{ content: ""; width: 56px; height: 2px; background: #52525B; }}
.cnt {{ font: 500 22px/1 Mono; letter-spacing: .04em; margin-left: 28px; }}
.rule {{ height: 2px; background: #24242B; margin-top: 36px; }}
.foot {{ position: absolute; left: 80px; right: 80px; bottom: 0; height: 120px; border-top: 2px solid #24242B; display: flex; align-items: center; justify-content: space-between; font: 500 24px/1 Inter; color: #85827B; }}
.cover h1 {{ max-width: 760px; margin-top: 120px; font: 800 156px/.92 Archivo; font-stretch: 70%; text-transform: uppercase; letter-spacing: -.005em; }}
.cover p {{ margin-top: 44px; max-width: 760px; font: 400 38px/1.4 Inter; color: #B3B0AA; }}
.wave {{ position: absolute; left: 0; right: 0; bottom: 0; height: 520px; background: url("{data("wave.jpg", "image/jpeg")}") center bottom / cover; }}
.wave::before {{ content: ""; position: absolute; inset: 0 0 auto; height: 220px; background: linear-gradient(#07070A, rgba(7,7,10,0)); }}
.idx {{ margin-top: 56px; font: 500 26px/1 Mono; color: #85827B; }}
.big {{ margin-top: 24px; font: 800 220px/.95 Archivo; font-stretch: 70%; color: #FFB224; letter-spacing: -.01em; }}
.big.mid {{ font-size: 168px; }} .big.small {{ font-size: 120px; }}
h2 {{ font: 700 66px/1.08 Archivo; font-stretch: 85%; letter-spacing: -.005em; }}
.big + h2 {{ margin-top: 40px; font-size: 58px; }}
.idx + h2 {{ margin-top: 56px; font-size: 84px; }}
.body {{ margin-top: 28px; max-width: 900px; font: 400 36px/1.45 Inter; color: #B3B0AA; }}
.body b {{ color: #F4F2EE; font-weight: 700; }}
.src {{ margin-top: auto; margin-bottom: 170px; font: 400 24px/1.3 Inter; color: #85827B; }}
</style></head><body><div class="s {'cover' if idx == 1 else ''}">
<div class="top"><span class="wm">SUBNOTE<i>.</i></span><span class="kick">{html.escape(series)}{count}</span></div>
{inner}
{'' if idx == 1 else '<div class="foot"><span>prodsubnote.com</span><span>@subnote_official</span></div>'}</div></body></html>"""


def main(spec_path, out_dir):
    spec = json.loads(Path(spec_path).read_text("utf8"))
    series = spec["series"].upper() + (f" / {spec['number']}" if spec.get("number") else "")
    slides = spec.get("slides", [])
    total = 1 + len(slides)
    c = spec["cover"]
    docs = [page(f'<h1>{rich(c["title"])}</h1>{f"<p>{rich(c.get("lead"))}</p>" if c.get("lead") else ""}<div class="wave"></div>', series, 1, total)]
    n = 0
    for i, s in enumerate(slides, start=2):
        big = s.get("big")
        if big:
            n += 1
            size = "" if len(big) <= 7 else "mid" if len(big) <= 10 else "small"
            inner = f'<div class="rule"></div><div class="idx">#{n:02d}</div><div class="big {size}">{html.escape(big)}</div>'
        else:
            inner = '<div class="rule"></div><div class="idx"></div>'
        inner += f'<h2>{rich(s.get("title"))}</h2>' if s.get("title") else ""
        inner += f'<div class="body">{rich(s.get("body"))}</div>' if s.get("body") else ""
        inner += f'<div class="src">Zdroj: {html.escape(s["source"])}</div>' if s.get("source") else ""
        docs.append(page(inner, series, i, total))

    from playwright.sync_api import sync_playwright
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        for i, doc in enumerate(docs, start=1):
            pg.set_content(doc, wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=str(out / f"{i:02d}.jpg"), type="jpeg", quality=92)
        b.close()
    print(json.dumps({"slides": len(docs), "dir": str(out)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
