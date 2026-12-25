"""Bağımsız, çevrimdışı HTML kılavuzu."""
import base64
from html import escape
import os
from pathlib import Path
import tempfile


_HEADER = """<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{}</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f2f5f9;color:#132a41;font:1rem/1.5 system-ui,sans-serif;overflow-wrap:anywhere}}
main{{max-width:70rem;padding:clamp(.7rem,3vw,2rem);margin:auto}}
header{{border-top:.35rem solid #00625e;padding:1.3rem .3rem}}
small{{font-size:.88rem;letter-spacing:.07em;color:#005855;font-weight:700}}
h1{{font-size:clamp(1.6rem,4vw,2.6rem);line-height:1.15;margin:.6rem 0}}
p{{color:#425467;margin:.6rem 0}}
article{{margin:0 0 1.5rem;padding:clamp(.7rem,2vw,1.5rem);border:1px solid #ced8e5;background:white;border-radius:1rem}}
h2{{margin:0 0 1rem;display:flex;align-items:center;gap:.85rem;font-size:1.18rem;white-space:pre-wrap}}
span{{background:#005855;color:white;padding:.3rem .8rem;border-radius:.5rem;font-size:.92rem;white-space:nowrap}}
details{{display:flex;flex-direction:column}}
summary{{cursor:zoom-in;list-style:none}}
summary::-webkit-details-marker{{display:none}}
summary:focus-visible,div:focus-visible{{outline:3px solid #1657af;outline-offset:3px}}
summary::after{{content:"＋ Görseli büyüt";display:block;font-size:.9rem;color:#005855;font-weight:bold;margin-top:.65rem}}
img{{display:block;width:100%;height:auto;border:1px solid #ced8e5;border-radius:.45rem}}
details[open] summary{{cursor:zoom-out}}
details[open] summary img{{display:none}}
details[open] summary::after{{content:"− Görseli küçült";margin:0 0 .6rem}}
div{{overflow:auto;max-height:80vh}}
div img{{width:auto;min-width:155%}}
@page{{margin:14mm}}
@media print{{
body,main,article{{background:white;margin:0;padding:0;color:black}}
header{{padding:.5rem 0}}
article{{border:0;break-inside:avoid;margin:1rem 0}}
summary::after,div,header p{{display:none!important}}
details[open] summary img{{display:block}}
span{{color:black;padding:0}}
img{{object-fit:contain;max-height:72vh}}
}}
</style></head><body><main><header>
<small>ADIM ADIM GÖSTERİCİ · {} ADIM</small>
<h1>{}</h1><p>Görseli büyütmek için üzerine tıklayın veya Tab ile seçip Enter tuşuna basın.</p>
</header>
"""


def _save_html(path, title, steps):
    """Raporu hedefle aynı dizinde hazırla, yalnızca tamamlanınca yayımla."""
    target = Path(path).absolute()
    heading = escape(title.strip() or "Kullanım kılavuzu")
    tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                      dir=target.parent, delete=False)
    try:
        with tmp as out:
            out.write(_HEADER.format(heading, len(steps), heading))
            for n, (text, png) in enumerate(steps, 1):
                label = escape(text)
                data = base64.b64encode(png).decode("ascii")
                out.write(f'<article><h2 id="a{n}"><span>Adım {n}</span>{label}</h2>'
                          f'<details><summary aria-label="Adım {n} görselini büyüt veya küçült">'
                          f'<img alt="Adım {n} ekran görüntüsü" src="data:image/png;base64,{data}"></summary>'
                          f'<div tabindex="0" role="region" aria-labelledby="a{n}">'
                          f'<img alt="Adım {n} ayrıntısı" src="data:image/png;base64,{data}"></div></details></article>\n')
            out.write("</main></body></html>\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp.name, target)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def _render(out, title, steps, pdf):
    import cairo
    import io

    width = 1320
    page = width * 297 / 210
    ink, teal = (.07, .16, .26), (0, .34, .33)
    ctx = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None))

    def font(size):
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(size)

    def wrap(text, size, limit):
        font(size)
        lines, current = [], ""
        for word in text.split():
            if current and ctx.text_extents(current + " " + word).x_advance > limit:
                lines.append(current)
                current = ""
            while ctx.text_extents(word).x_advance > limit:
                n = 1
                while n < len(word) and ctx.text_extents(word[:n+1]).x_advance <= limit:
                    n += 1
                lines.append(word[:n])
                word = word[n:]
            current = (current + " " + word).strip()
        return lines + [current]

    def fit(text, size, limit, max_lines):
        while True:
            lines = wrap(text, size, limit)
            if not pdf or len(lines) <= max_lines:
                return size, lines
            if size <= 18:
                raise ValueError("Metin PDF alanına sığmıyor. Başlığı veya adım açıklamasını kısaltın.")
            size -= 2

    head_size, head = fit(title.strip() or "Kullanım kılavuzu", 42, 1190, 2)
    captions = [fit(text, 30, 1020, 4) for text, _ in steps]
    header = 100 + 51 * len(head)
    if pdf:
        scale = 210 * 72 / 25.4 / width
        surface = cairo.PDFSurface(out, width * scale, page * scale)
    else:
        height = header + sum(748 + 39 * len(lines) for _, lines in captions)
        if height > 32767:
            raise ValueError("Tek PNG için kılavuz çok uzun. PDF veya HTML olarak kaydedin.")
        surface = cairo.ImageSurface(cairo.FORMAT_RGB24, width, height)
        scale = 1

    ctx = cairo.Context(surface)
    ctx.scale(scale, scale)
    def write(x, y, size, line, color=ink):
        font(size)
        ctx.set_source_rgb(*color)
        ctx.move_to(x, y)
        ctx.show_text(line)

    for i, ((size, lines), (_, png)) in enumerate(zip(captions, steps)):
        if i == 0 or (pdf and i % 2 == 0):
            if i:
                ctx.show_page()
            ctx.set_source_rgb(1, 1, 1)
            ctx.paint()
            write(60, 52, 22, f"ADIM ADIM GÖSTERİCİ   /   {len(steps)} ADIM", teal)
            if pdf:
                write(1110, 52, 22, f"{1+i//2} / {(len(steps)+1)//2}", teal)
            for j, line in enumerate(head):
                write(60, 110 + j * 51, head_size, line)
            y = header
        bottom = y + ((page - header - 25) / 2 if pdf else 748 + 39 * len(lines))
        ctx.set_source_rgb(.78, .84, .87)
        ctx.rectangle(60, y, 1200, 2)
        ctx.fill()
        write(60, y + 51, 27, f"Adım {i+1}", teal)
        for j, line in enumerate(lines):
            write(230, y + 51 + 39 * j, size, line)
        y += 41 + 39 * len(lines)
        image = cairo.ImageSurface.create_from_png(io.BytesIO(png))
        factor = min(1200 / image.get_width(), (bottom - y - 35) / image.get_height())
        ctx.save()
        ctx.translate((width - image.get_width() * factor) / 2, y)
        ctx.scale(factor, factor)
        ctx.set_source_surface(image)
        ctx.paint()
        ctx.restore()
        y = bottom
    if not pdf:
        surface.write_to_png(out)
    surface.finish()


def save(path, title, steps):
    target = Path(path).absolute()
    ext = target.suffix.lower()
    if not steps:
        raise ValueError("Kaydetmek için en az bir adım gerekli.")
    if ext not in (".pdf", ".png"):
        return _save_html(path, title, steps)
    tmp = tempfile.NamedTemporaryFile(dir=target.parent, delete=False)
    try:
        with tmp:
            _render(tmp, title, steps, ext == ".pdf")
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp.name, target)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
