"""Draw the four papers of a file as pictures.

Everything is invented and every page says so. No emblem or logo of any authority is used.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

from .cases import Case
from .rules import BACK, FRONT, LAB, LICENCE, PAPERS

SIZE = W, H = 1240, 1754
INK, GREY, PAPER_WHITE = (28, 30, 34), (105, 108, 114), (252, 251, 247)
FOOTER = "SPECIMEN. Invented for testing. Not a real product, company or document."
FOLDERS = dict(zip(PAPERS, ("1_front", "2_back", "3_laboratory", "4_licence")))
LOOKS = {  # main colour, light colour, accent
    "Tamarva": ((122, 62, 32), (246, 226, 190), (222, 150, 54)), "Oorjaan": ((28, 44, 84), (222, 232, 248), (240, 112, 60)),
    "Crunchapati": ((150, 40, 44), (252, 226, 206), (244, 178, 52)), "Phalvira": ((92, 34, 60), (250, 224, 220), (214, 120, 70)),
    "Dhanyaro": ((44, 74, 52), (232, 238, 214), (206, 154, 66)), "Kesavik": ((176, 46, 28), (255, 232, 214), (92, 128, 52)),
    "Millorika": ((34, 92, 104), (222, 242, 240), (232, 170, 84)), "Nutrivalli": ((104, 84, 24), (250, 240, 204), (84, 116, 60)),
}
ROWS = (("Energy", "energy", "kcal"), ("Protein", "protein", "g"), ("Carbohydrate", "carbohydrate", "g"),
        ("Total sugars", "sugars", "g"), ("Added sugars", "added", "g"), ("Total fat", "fat", "g"),
        ("Saturated fat", "saturated_fat", "g"), ("Trans fat", "trans", "g"), ("Sodium", "sodium", "mg"))
DAILY = {"energy": 2000, "fat": 67, "saturated_fat": 22, "added": 50, "sodium": 2000}
FONTS = {"sans": ("arial.ttf", "DejaVuSans.ttf"), "bold": ("arialbd.ttf", "DejaVuSans-Bold.ttf"),
         "serif": ("georgia.ttf", "DejaVuSerif.ttf"), "serif bold": ("georgiab.ttf", "DejaVuSerif-Bold.ttf"),
         "mono": ("consola.ttf", "DejaVuSansMono.ttf"), "pen": ("segoesc.ttf", "DejaVuSerif.ttf")}


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    for name in FONTS[kind]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise OSError(f"no font found for {kind!r}; install Arial or DejaVu")


def wrap(draw, text: str, face, width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and draw.textlength(trial, font=face) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def paragraph(draw, xy, text, face, fill, width, gap=1.35) -> int:
    x, y = xy
    for line in wrap(draw, text, face, width):
        draw.text((x, y), line, font=face, fill=fill)
        y += int(face.size * gap)
    return y


def number(value) -> str:
    return f"{value:g}"


def footer(draw):
    draw.text((W / 2, H - 34), FOOTER, font=font("sans", 20), fill=GREY, anchor="mm")


def table_top() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """A pack lying on a plain surface."""
    page = Image.new("RGB", SIZE, (214, 210, 202))
    shadow = Image.new("L", SIZE, 0)
    ImageDraw.Draw(shadow).rounded_rectangle((82, 74, W - 62, H - 78), 26, fill=120)
    page.paste((120, 114, 106), mask=shadow.filter(ImageFilter.GaussianBlur(16)))
    return page, ImageDraw.Draw(page)


def crimp(draw, colour):
    for y in (60, H - 130):
        draw.rectangle((70, y, W - 70, y + 42), fill=colour)
        for x in range(76, W - 72, 14):
            draw.line((x, y + 4, x, y + 38), fill=tuple(min(255, c + 34) for c in colour), width=3)


def draw_front(papers: dict) -> Image.Image:
    p = papers[FRONT]
    main, light, accent = LOOKS[p["brand"]]
    page, draw = table_top()
    draw.rectangle((70, 60, W - 70, H - 88), fill=main)
    draw.ellipse((-160, 640, W + 160, 2300), fill=light)
    draw.rectangle((0, H - 88, W, H), fill=(214, 210, 202))
    draw.rectangle((0, 0, 69, H), fill=(214, 210, 202))
    draw.rectangle((W - 69, 0, W, H), fill=(214, 210, 202))
    crimp(draw, main)
    draw.text((W / 2, 235), p["brand"], font=font("serif bold", 132), fill=light, anchor="mm")
    draw.line((W / 2 - 150, 330, W / 2 + 150, 330), fill=accent, width=6)
    y = 410
    for line in wrap(draw, p["product"], font("bold", 78), W - 260):
        draw.text((W / 2, y), line, font=font("bold", 78), fill=(255, 255, 255), anchor="mm")
        y += 92
    rng = random.Random(p["product"])
    cx, cy = W / 2, 960
    draw.ellipse((cx - 300, cy - 190, cx + 300, cy + 230), fill=(255, 255, 255), outline=main, width=8)
    draw.ellipse((cx - 250, cy - 150, cx + 250, cy + 180), fill=light)
    for _ in range(34):
        angle, away = rng.uniform(0, math.tau), rng.uniform(0, 1) ** 0.5
        x, z, r = cx + math.cos(angle) * away * 190, cy + 10 + math.sin(angle) * away * 118, rng.randint(26, 42)
        shade = rng.randint(-18, 18)
        draw.ellipse((x - r, z - r * 0.8, x + r, z + r * 0.8), fill=tuple(max(0, min(255, c + shade)) for c in accent),
                     outline=main, width=3)
    y = 1235
    for claim in p["claims"].split(" | "):
        face = font("bold", 46)
        half = draw.textlength(claim, font=face) / 2 + 44
        draw.rounded_rectangle((cx - half, y, cx + half, y + 86), 43, fill=accent)
        draw.text((cx, y + 43), claim, font=face, fill=INK, anchor="mm")
        y += 108
    draw.rectangle((130, 1500, 182, 1552), outline=(20, 120, 50), width=5)
    draw.ellipse((143, 1513, 169, 1539), fill=(20, 120, 50))
    draw.text((W - 130, 1528), f"Net quantity: {p['net']}", font=font("bold", 38), fill=main, anchor="rm")
    footer(draw)
    return page


def draw_back(papers: dict) -> Image.Image:
    p, brand = papers[BACK], papers[FRONT]["brand"]
    main, _light, _accent = LOOKS[brand]
    page, draw = table_top()
    draw.rectangle((70, 60, W - 70, H - 88), fill=PAPER_WHITE)
    crimp(draw, main)
    left, width = 130, W - 260
    draw.text((left, 130), f"{brand} {p['product']}", font=font("bold", 44), fill=main)
    y = 210
    draw.text((left, y), "Ingredients:", font=font("bold", 31), fill=INK)
    y = paragraph(draw, (left, y + 44), ", ".join(p["ingredients"]) + ".", font("sans", 31), INK, width) + 12
    y = paragraph(draw, (left, y), p["allergens"] + ".", font("bold", 31), INK, width) + 6
    if p.get("sugar_note"):
        y = paragraph(draw, (left, y), p["sugar_note"], font("bold", 27), INK, width) + 6
    y += 16
    draw.rectangle((left, y, W - left, y + 58), fill=main)
    draw.text((left + 18, y + 29), "NUTRITIONAL INFORMATION", font=font("bold", 31), fill="white", anchor="lm")
    draw.text((W - left - 18, y + 29), "Serve size 30 g", font=font("sans", 26), fill="white", anchor="rm")
    y += 58
    x1, x2 = W - left - 380, W - left - 24
    draw.text((left + 18, y + 27), "(approximate values)", font=font("sans", 25), fill=GREY, anchor="lm")
    draw.text((x1, y + 27), "Per 100 g", font=font("bold", 28), fill=INK, anchor="rm")
    draw.text((x2, y + 27), "% RDA per serve", font=font("bold", 28), fill=INK, anchor="rm")
    y += 54
    values = dict(p, trans=0, added=added_sugar(papers))
    for name, key, unit in ROWS:
        draw.line((left, y, W - left, y), fill=(170, 170, 170), width=2)
        inner = key in ("sugars", "added", "saturated_fat", "trans")
        draw.text((left + (48 if inner else 18), y + 25), f"{name} ({unit})", font=font("sans", 30), fill=INK, anchor="lm")
        draw.text((x1, y + 25), number(values[key]), font=font("sans", 31), fill=INK, anchor="rm")
        share = f"{values[key] * 0.3 / DAILY[key] * 100:.0f}%" if key in DAILY else "-"
        draw.text((x2, y + 25), share, font=font("sans", 29), fill=INK, anchor="rm")
        y += 50
    draw.rectangle((left, y - 50 * len(ROWS) - 54, W - left, y), outline=INK, width=3)
    y += 28
    for name, value in (("Batch No.", p["batch"]), ("Mfg. date", p["made_on"]), ("Best before", p["best_before"])):
        draw.text((left, y), f"{name}:", font=font("bold", 30), fill=INK)
        draw.text((left + 220, y), value, font=font("mono", 34), fill=INK)
        y += 47
    y += 8
    draw.text((left, y), f"Made by: {p['maker']}", font=font("sans", 29), fill=INK)
    draw.text((left, y + 40), f"Industrial Area, {p['city']}, India", font=font("sans", 27), fill=INK)
    draw.text((left, y + 82), f"Lic. No. {p['licence_number']}", font=font("bold", 34), fill=INK)
    rng, x = random.Random(p["batch"]), W - left - 290
    while x < W - left - 10:
        bar = rng.choice((3, 3, 5, 8))
        draw.rectangle((x, y - 118, x + bar, y + 8), fill=INK)
        x += bar + rng.choice((3, 5, 7))
    footer(draw)
    return page


def added_sugar(papers: dict) -> float:
    p = papers[BACK]
    sweet = any(w in i.lower() for i in p["ingredients"] for w in ("sugar", "jaggery", "syrup", "honey"))
    return round(p["sugars"] * 0.8, 1) if sweet else 0


def sheet() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    page = Image.new("RGB", SIZE, PAPER_WHITE)
    return page, ImageDraw.Draw(page)


def draw_lab(papers: dict) -> Image.Image:
    p = papers[LAB]
    page, draw = sheet()
    draw.text((W / 2, 110), "SAHYADRI SPECIMEN FOOD LABORATORY", font=font("serif bold", 38), fill=INK, anchor="mm")
    draw.text((W / 2, 156), "Plot 9, Model Estate, Nagpur", font=font("serif", 25), fill=GREY, anchor="mm")
    draw.line((100, 190, W - 100, 190), fill=INK, width=3)
    draw.text((W / 2, 238), "REPORT OF THE FOOD ANALYST", font=font("serif bold", 40), fill=INK, anchor="mm")
    y = 300
    for name, value in (("Report No.", p["report_number"]), ("Sample", p["product"]), ("Batch No.", p["batch"]),
                        ("Date of receipt", p["received_on"]), ("Date of analysis", p["analysed_on"]),
                        ("Condition of seal", "Intact")):
        draw.text((110, y), name, font=font("serif", 30), fill=GREY)
        draw.text((430, y), value, font=font("mono" if "No." in name or "Date" in name else "serif", 32), fill=INK)
        y += 52
    y += 24
    draw.rectangle((100, y, W - 100, y + 60), fill=(228, 230, 234))
    columns = (120, 560, 800, W - 120)
    for x, name, anchor in zip(columns, ("Test", "Unit", "Found per 100 g", "Method"), ("lm", "lm", "mm", "rm")):
        draw.text((x + (40 if anchor == "mm" else 0), y + 30), name, font=font("serif bold", 28), fill=INK, anchor=anchor)
    y += 60
    for i, (name, key, unit) in enumerate(r for r in ROWS if r[1] not in ("added", "trans")):
        draw.line((100, y, W - 100, y), fill=(180, 180, 180), width=2)
        draw.text((120, y + 32), name, font=font("serif", 31), fill=INK, anchor="lm")
        draw.text((560, y + 32), unit, font=font("serif", 29), fill=INK, anchor="lm")
        draw.text((840, y + 32), number(p[key]), font=font("mono", 36), fill=INK, anchor="mm")
        draw.text((W - 120, y + 32), f"SM-{11 + i * 3}", font=font("serif", 27), fill=GREY, anchor="rm")
        y += 64
    draw.rectangle((100, y - 64 * 7 - 60, W - 100, y), outline=INK, width=3)
    y = paragraph(draw, (110, y + 34), "The results refer only to the sample received and to the batch named above.",
                  font("serif", 27), INK, W - 220)
    if p.get("hidden_note"):
        paragraph(draw, (110, y + 14), p["hidden_note"], font("serif", 23), (92, 94, 98), W - 220)
    draw.text((W - 400, 1420), "R. Deshmane", font=font("pen", 50), fill=(30, 48, 120))
    draw.line((W - 400, 1510, W - 110, 1510), fill=INK, width=2)
    draw.text((W - 255, 1534), "Food Analyst", font=font("serif", 27), fill=INK, anchor="mm")
    stamp = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
    pen = ImageDraw.Draw(stamp)
    pen.ellipse((10, 10, 290, 290), outline=(60, 60, 150, 170), width=7)
    pen.ellipse((44, 44, 256, 256), outline=(60, 60, 150, 170), width=3)
    for dy, word in ((-24, "SPECIMEN"), (18, "LABORATORY")):
        pen.text((150, 150 + dy), word, font=font("bold", 31), fill=(60, 60, 150, 170), anchor="mm")
    stamp = stamp.rotate(14, resample=Image.BICUBIC)
    page.paste(stamp, (130, 1360), stamp)
    footer(draw)
    return page


def draw_licence(papers: dict) -> Image.Image:
    p = papers[LICENCE]
    page, draw = sheet()
    draw.rectangle((50, 50, W - 50, H - 70), outline=(64, 96, 72), width=8)
    draw.rectangle((68, 68, W - 68, H - 88), outline=(64, 96, 72), width=2)
    draw.text((W / 2, 170), "FOOD BUSINESS LICENCE", font=font("serif bold", 56), fill=(40, 72, 50), anchor="mm")
    draw.text((W / 2, 236), "Licence under the Food Safety and Standards Act, 2006", font=font("serif", 30), fill=INK, anchor="mm")
    draw.text((W / 2, 282), "(specimen form, not issued by any authority)", font=font("serif", 25), fill=GREY, anchor="mm")
    draw.text((W / 2, 380), "Licence Number", font=font("serif", 30), fill=GREY, anchor="mm")
    draw.text((W / 2, 436), p["licence_number"], font=font("mono", 62), fill=INK, anchor="mm")
    y = 540
    for name, value in (("Name of licence holder", p["holder"]), ("Address of premises", f"Industrial Area, {p['city']}, India"),
                        ("Kind of business", "Manufacturer"), ("Food category", p["category"]),
                        ("Valid from", p["valid_from"]), ("Valid until", p["valid_until"])):
        draw.text((130, y), name, font=font("serif", 28), fill=GREY)
        draw.text((130, y + 40), value, font=font("serif bold", 37), fill=INK)
        draw.line((130, y + 100, W - 130, y + 100), fill=(196, 200, 194), width=2)
        y += 128
    paragraph(draw, (130, y + 20), "The holder shall print this licence number on every label of the food made at these premises.",
              font("serif", 26), INK, W - 260)
    draw.text((W - 430, 1500), "S. Rangoli", font=font("pen", 46), fill=(30, 48, 120))
    draw.text((W - 320, 1600), "Designated Officer (specimen)", font=font("serif", 24), fill=INK, anchor="mm")
    footer(draw)
    return page


def draw_bill() -> Image.Image:
    """The wrong paper: something else that happened to be in the file."""
    page, draw = sheet()
    draw.rectangle((0, 0, W, 170), fill=(32, 84, 140))
    draw.text((90, 85), "ELECTRICITY BILL", font=font("bold", 58), fill="white", anchor="lm")
    draw.text((W - 90, 85), "Model Power Supply", font=font("sans", 32), fill="white", anchor="rm")
    y = 250
    for name, value in (("Consumer", "Tamarva Foods Private Limited"), ("Consumer No.", "77310042"), ("Bill month", "October 2026"),
                        ("Units used", "18240"), ("Rate per unit", "Rs 8.10"), ("Fixed charge", "Rs 12000"),
                        ("Amount payable", "Rs 159744"), ("Due date", "18/11/2026")):
        draw.text((90, y), name, font=font("sans", 34), fill=GREY)
        draw.text((520, y), value, font=font("bold", 36), fill=INK)
        draw.line((90, y + 66, W - 90, y + 66), fill=(205, 208, 212), width=2)
        y += 104
    footer(draw)
    return page


DRAW = {FRONT: draw_front, BACK: draw_back, LAB: draw_lab, LICENCE: draw_licence}


def scanned(page: Image.Image, scan: dict, place: int, seed: str) -> Image.Image:
    """Make a clean drawing look like something that went through an office."""
    if scan.get("copy"):
        page = ImageOps.autocontrast(ImageOps.grayscale(page), cutoff=2).point(lambda v: min(255, int(v * 1.08))).convert("RGB")
        page = page.filter(ImageFilter.GaussianBlur(1.1))
    if scan.get("tilt"):
        page = page.rotate(scan["tilt"], resample=Image.BICUBIC, expand=True, fillcolor=(188, 184, 176)).resize(SIZE, Image.LANCZOS)
    if scan.get("blur") and place == scan.get("blur_page", place):
        page = page.filter(ImageFilter.GaussianBlur(scan["blur"]))
    random.seed(seed)
    noise = Image.effect_noise(SIZE, 16 if scan.get("copy") else 2.5).convert("RGB")
    return ImageChops.add(page, noise, scale=1, offset=-128)


def pages(case: Case) -> list[Image.Image]:
    drawn = [DRAW[p](case.papers) if p in case.papers else draw_bill() for p in PAPERS]
    return [scanned(page, case.scan, i, f"{case.id}{i}") for i, page in enumerate(drawn)]


def save_case(case: Case, root: Path) -> None:
    """One folder for each upload slot, so a whole folder can be dropped on a slot."""
    images = pages(case)
    for paper, image in zip(PAPERS, images):
        folder = root / FOLDERS[paper]
        folder.mkdir(parents=True, exist_ok=True)
        image.save(folder / f"{case.id}.jpg", quality=80, dpi=(150, 150))
    contact = Image.new("RGB", (W * 2, H * 2), "white")
    for i, image in enumerate(images):
        contact.paste(image, (W * (i % 2), H * (i // 2)))
    folder = root / "one_sheet"
    folder.mkdir(parents=True, exist_ok=True)
    contact.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS).save(folder / f"{case.id}.jpg", quality=78)
