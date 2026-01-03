from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def to_marathi_digits(value: str) -> str:
    digits = {
        "0": "०",
        "1": "१",
        "2": "२",
        "3": "३",
        "4": "४",
        "5": "५",
        "6": "६",
        "7": "७",
        "8": "८",
        "9": "९",
    }
    return "".join(digits.get(ch, ch) for ch in value)


@dataclass(frozen=True)
class MatchRow:
    sr_no: int
    team_line: str
    time_slot: str


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def build_rows() -> list[MatchRow]:
    # Team names in Marathi
    champion = "चॅम्पियन ११"
    lions = "लायन्स"
    pili_nadi = "पिली नाडी"
    sahara = "सहारा ११"
    chatrapati = "छत्रपती संभाजी"

    matches = [
        f"{champion} विरुद्ध {lions}",
        f"{pili_nadi} विरुद्ध {sahara}",
        f"{champion} विरुद्ध {chatrapati}",
        f"{sahara} विरुद्ध {lions}",
        f"{chatrapati} विरुद्ध {pili_nadi}",
        f"{sahara} विरुद्ध {champion}",
        f"{pili_nadi} विरुद्ध {lions}",
        f"{chatrapati} विरुद्ध {sahara}",
    ]

    times = [
        "9-10",
        "10-11",
        "11-12",
        "12-1",
        "1-2",
        "2-3",
        "3-4",
        "4-5",
    ]

    return [
        MatchRow(sr_no=i + 1, team_line=matches[i], time_slot=to_marathi_digits(times[i]))
        for i in range(8)
    ]


def draw_poster(out_dir: Path) -> tuple[Path, Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)

    # A4 at ~200 DPI
    w, h = 1654, 2339
    img = Image.new("RGB", (w, h), (235, 247, 255))
    d = ImageDraw.Draw(img)

    # Background gradient
    top = (205, 240, 255)
    bottom = (240, 250, 255)
    for y in range(h):
        t = y / (h - 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        d.line([(0, y), (w, y)], fill=(r, g, b))

    # Fonts
    font_path = "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf"
    font_bold_path = "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Black.ttf"
    title_f = font(font_bold_path, 74)
    subtitle_f = font(font_bold_path, 56)
    header_f = font(font_bold_path, 44)
    cell_f = font(font_path, 40)
    small_f = font(font_path, 30)

    # Header texts
    d.text((w // 2, 120), "भव्य लीग क्रिकेट टुर्नामेंट", font=title_f, fill=(0, 70, 170), anchor="mm")
    d.text((w // 2, 210), "वेळापत्रक", font=subtitle_f, fill=(160, 0, 0), anchor="mm")
    d.text((w // 2, 270), "टीम (मराठी)  |  वेळ", font=small_f, fill=(40, 40, 40), anchor="mm")

    # Table geometry
    margin_x = 110
    table_top = 360
    table_bottom = h - 160
    table_left = margin_x
    table_right = w - margin_x
    table_w = table_right - table_left

    header_h = 90
    rows = build_rows()
    row_h = int((table_bottom - table_top - header_h) / 11)  # keep extra blank rows like template

    # Colors
    table_bg = (255, 245, 165)
    border = (205, 30, 30)
    header_bg = (235, 255, 255)

    # Table background + border
    d.rectangle([table_left, table_top, table_right, table_bottom], fill=table_bg, outline=border, width=6)

    # Header row
    d.rectangle(
        [table_left, table_top, table_right, table_top + header_h],
        fill=header_bg,
        outline=border,
        width=4,
    )

    # Column widths
    col_sr = int(table_w * 0.10)
    col_team = int(table_w * 0.70)
    col_time = table_w - col_sr - col_team
    x1 = table_left + col_sr
    x2 = x1 + col_team

    # Vertical lines
    d.line([(x1, table_top), (x1, table_bottom)], fill=border, width=4)
    d.line([(x2, table_top), (x2, table_bottom)], fill=border, width=4)

    # Header labels
    d.text((table_left + col_sr / 2, table_top + header_h / 2), "क्र.", font=header_f, fill=border, anchor="mm")
    d.text((x1 + col_team / 2, table_top + header_h / 2), "टीम", font=header_f, fill=border, anchor="mm")
    d.text((x2 + col_time / 2, table_top + header_h / 2), "वेळ", font=header_f, fill=border, anchor="mm")

    # Horizontal row lines and content
    start_y = table_top + header_h
    total_rows = 11
    for i in range(total_rows):
        y_top = start_y + i * row_h
        y_bot = y_top + row_h
        d.line([(table_left, y_top), (table_right, y_top)], fill=border, width=3)

        if i < len(rows):
            r = rows[i]
            sr = to_marathi_digits(str(r.sr_no)) + "."
            d.text((table_left + col_sr / 2, (y_top + y_bot) / 2), sr, font=cell_f, fill=border, anchor="mm")
            d.text((x1 + 20, (y_top + y_bot) / 2), r.team_line, font=cell_f, fill=(0, 0, 0), anchor="lm")
            d.text((x2 + col_time / 2, (y_top + y_bot) / 2), r.time_slot, font=cell_f, fill=(0, 0, 0), anchor="mm")

    # Bottom line
    d.line([(table_left, start_y + total_rows * row_h), (table_right, start_y + total_rows * row_h)], fill=border, width=4)

    # Footer note
    d.text((w // 2, h - 95), "तयार केलेले वेळापत्रक (मराठी) — ८ सामने", font=small_f, fill=(30, 30, 30), anchor="mm")

    png_path = out_dir / "schedule.png"
    jpg_path = out_dir / "schedule.jpg"
    pdf_path = out_dir / "schedule.pdf"

    img.save(png_path, format="PNG", optimize=True)
    img.save(jpg_path, format="JPEG", quality=92, optimize=True, progressive=True)

    # PDF: embed the PNG onto an A4 page
    c = canvas.Canvas(str(pdf_path), pagesize=A4)
    page_w, page_h = A4
    # Fit image to page while preserving aspect ratio
    img_w, img_h = img.size
    scale = min(page_w / img_w, page_h / img_h)
    draw_w = img_w * scale
    draw_h = img_h * scale
    x = (page_w - draw_w) / 2
    y = (page_h - draw_h) / 2
    c.drawImage(str(png_path), x, y, width=draw_w, height=draw_h, preserveAspectRatio=True, mask="auto")
    c.showPage()
    c.save()

    return png_path, jpg_path, pdf_path


def main() -> None:
    out_dir = Path(__file__).resolve().parents[1] / "output"
    png_path, jpg_path, pdf_path = draw_poster(out_dir)
    print(f"Wrote: {png_path}")
    print(f"Wrote: {jpg_path}")
    print(f"Wrote: {pdf_path}")


if __name__ == "__main__":
    main()

