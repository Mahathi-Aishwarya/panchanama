"""Draw the lottery files: the layouts of every paper, then the damage of a real office.

The pages are written as HTML so that Hindi is shaped correctly. Drawing them needs
`pip install playwright` and Microsoft Edge; reading and scoring the files does not.
"""
from __future__ import annotations

import random
from html import escape
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from .cases import Case
from .render import DAILY, FOLDERS, FOOTER, SIZE, H, W, added_sugar, number
from .rules import BACK, FRONT, LAB, LICENCE, PAPERS

COLOURS = {"Rasovita": ("#b5480f", "#fff1dc", "#f2b134"), "Jalsaagar": ("#0f4c5c", "#e3f3f4", "#fb8b24"),
           "Meethasa": ("#7b2d43", "#fdeee4", "#e5a93b"), "Swarnadhan": ("#6b4d12", "#fbf3dc", "#c98d1b"),
           "Himgiriya": ("#1d4e89", "#eaf3fb", "#74b3ce"), "Anandika": ("#3f5e2c", "#f1f6e6", "#d8a03d"),
           "Vanphool": ("#2f6b3a", "#eef7ea", "#c6d94a"), "Chaukhat": ("#96281b", "#fdf0e2", "#f0b429"),
           "Dilkhushi": ("#46291c", "#f7ece2", "#c98a4b"), "Kurmurika": ("#8a3a12", "#fef2e0", "#dd9a2c")}
ROWS = (("Energy", "ऊर्जा", "energy", "kcal"), ("Protein", "प्रोटीन", "protein", "g"), ("Carbohydrate", "कार्बोहाइड्रेट", "carbohydrate", "g"),
        ("Total sugars", "कुल शर्करा", "sugars", "g"), ("Added sugars", "अतिरिक्त शर्करा", "added", "g"), ("Total fat", "कुल वसा", "fat", "g"),
        ("Saturated fat", "संतृप्त वसा", "saturated_fat", "g"), ("Trans fat", "ट्रांस वसा", "trans", "g"), ("Sodium", "सोडियम", "sodium", "mg"))
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
BASE = ("*{box-sizing:border-box;margin:0}body{width:%dpx;height:%dpx;position:relative;overflow:hidden;color:#1c1e22;"
        "font-family:Arial,'Nirmala UI'}table{border-collapse:collapse;width:100%%}.foot{position:absolute;bottom:18px;width:100%%;"
        "text-align:center;font-size:19px;color:#666}" % (W, H))


def worded(date: str) -> str:
    d, m, y = date.split("/")
    return f"{d} {MONTHS[int(m) - 1]} {y}"


def page(style: str, body: str) -> str:
    return f"<!doctype html><meta charset=utf-8><style>{BASE}{style}</style><body>{body}<div class=foot>{FOOTER}</div>"


def front(papers, layout):
    p = papers[FRONT]
    main, light, accent = COLOURS[p["brand"]]
    claims = "".join(f"<span>{escape(c)}</span>" for c in p["claims"].split(" | "))
    if layout == "pouch":
        return page(f"body{{background:linear-gradient(150deg,{main},{main} 55%,{accent});color:#fff;padding:120px 90px}}"
                    f"h1{{font:italic 700 130px Georgia}}h2{{font:700 84px 'Trebuchet MS',Arial;margin:60px 0 24px}}"
                    f".c span{{display:block;width:max-content;border:4px solid #fff;padding:14px 30px;font-size:42px;margin-top:26px;transform:rotate(-3deg)}}"
                    f".b{{position:absolute;right:80px;bottom:250px;width:520px;height:520px;border-radius:50%;background:radial-gradient({light},{accent})}}"
                    f".n{{position:absolute;bottom:110px;left:90px;font-size:36px}}.foot{{color:#fff}}",
                    f"<h1>{p['brand']}</h1><h2>{p['product']}</h2><div class=c>{claims}</div><div class=b></div><div class=n>NET QTY. {p['net']}</div>")
    if layout == "box":
        return page(f"body{{background:{light};border:26px solid {main};padding:90px 80px;text-align:center}}h1{{color:{main};font:700 96px Cambria;letter-spacing:10px}}"
                    f"h2{{font:400 76px Cambria;margin-top:640px}}.b{{position:absolute;left:300px;top:300px;width:590px;height:470px;background:{accent};"
                    f"border-radius:40% 60% 55% 45%}}.c{{margin-top:50px;font-size:38px;color:{main};font-weight:700}}.c span+span:before{{content:'  •  '}}"
                    f".n{{margin-top:120px;font-size:32px}}",
                    f"<h1>{p['brand'].upper()}</h1><div class=b></div><h2>{p['product']}</h2><div class=c>{claims}</div><div class=n>Net weight {p['net']}</div>")
    if layout == "checklist":
        ticks = "".join(f"<li>{escape(c)}</li>" for c in p["claims"].split(" | "))
        return page(f"body{{background:#fff;font-family:Calibri}}.b{{height:760px;background:linear-gradient({light},{accent})}}.b div{{position:absolute;left:220px;top:190px;"
                    f"width:800px;height:420px;border-radius:30px 200px;background:{main}}}.t{{padding:50px 90px}}h2{{font-size:88px}}h1{{font:400 60px Calibri;color:{main}}}"
                    f"ul{{list-style:'✓ ';font-size:44px;margin:40px 0 0 50px}}li{{margin:16px 0}}.n{{position:absolute;right:90px;bottom:110px;font-size:30px;border:2px solid #333;padding:12px}}",
                    f"<div class=b><div></div></div><div class=t><h2>{p['product']}</h2><h1>by {p['brand']}</h1><ul>{ticks}</ul></div><div class=n>Net Wt. {p['net']}</div>")
    return page(f"body{{background:{light}}}.t{{background:{main};color:#fff;padding:80px;text-align:center}}h1{{font:700 118px Verdana}}"
                f"h3{{font:700 92px 'Nirmala UI';margin-top:20px;color:{accent}}}h2{{font:700 70px Verdana;text-align:center;margin-top:60px;color:{main}}}"
                f".b{{margin:60px auto;width:700px;height:420px;border-radius:50%;background:{accent}}}.c{{text-align:center}}"
                f".c span{{display:inline-block;background:{main};color:#fff;font-size:40px;padding:16px 34px;margin:10px;border-radius:10px}}"
                f".n{{text-align:center;margin-top:50px;font:32px 'Nirmala UI'}}",
                f"<div class=t><h1>{p['brand']}</h1><h3>{p['hindi']}</h3></div><h2>{p['product']}</h2><div class=b></div><div class=c>{claims}</div>"
                f"<div class=n>शुद्ध मात्रा / Net quantity: {p['net']}</div>")


def back(papers, layout):
    p, brand, hindi = papers[BACK], papers[FRONT]["brand"], papers[FRONT]["hindi"]
    main, light, accent = COLOURS[brand]
    values = dict(p, trans=0, added=added_sugar(papers))
    made, best, listed = p["made_on"], p["best_before"], ", ".join(p["ingredients"])
    note = f"<p><b>{p['sugar_note']}</b></p>" if p.get("sugar_note") else ""

    def serve(key):
        return f"{values[key] * 0.3:.1f}".removesuffix(".0")

    if layout == "serving first":
        rows = "".join(f"<tr><td>{n} ({u})<td>{serve(k)}<td>{number(values[k])}<td>{f'{values[k] * 30 / DAILY[k]:.0f}%' if k in DAILY else ''}" for n, _, k, u in ROWS)
        return page(f"body{{background:#fffdf8;padding:70px 90px;font:29px Calibri}}h2{{color:{main};font-size:46px}}p{{margin:18px 0;line-height:1.35}}"
                    f"td,th{{border:2px solid #444;padding:9px 14px;font-size:29px;text-align:right}}td:first-child,th:first-child{{text-align:left}}th{{background:{light}}}",
                    f"<h2>{brand} {p['product']}</h2><p><b>INGREDIENTS:</b> {listed}.</p><p><b>{p['allergens']}.</b></p>{note}"
                    f"<p><b>NUTRITION INFORMATION</b> (approx.)</p><table><tr><th>Serve size 30 g<th>Per serve<th>Per 100 g<th>%RDA/serve{rows}</table>"
                    f"<p>Manufactured by: {p['maker']}, Plot 14, Food Park, {p['city']}</p><p>FSSAI Lic. No. {p['licence_number']}</p>"
                    f"<p>LOT/BATCH NO. {p['batch']}<br>MFG. DATE {worded(made)}<br>BEST BEFORE {worded(best)}</p>")
    if layout == "running text":
        run = "; ".join(f"{n} {number(values[k])} {u}" for n, _, k, u in ROWS)
        return page(f"body{{background:{light};padding:120px 110px;font:31px/1.55 Arial}}p{{margin-bottom:34px}}h2{{font-size:40px;margin-bottom:40px;color:{main}}}",
                    f"<h2>{p['product']} ({brand})</h2><p><b>Ingredients:</b> {listed}. <b>{p['allergens']}.</b></p>{note}"
                    f"<p><b>Nutritional information per 100 g (approx.):</b> {run}.</p><p>Marketed and manufactured by {p['maker']}, Plot 14, Food Park, {p['city']}. "
                    f"FSSAI licence number {p['licence_number']}.</p><p>Batch {p['batch']}, packed on {worded(made)}, best before {worded(best)}. "
                    f"Store in a cool, dry place. Customer care: write to the address above.</p>")
    if layout == "side by side":
        rows = "".join(f"<tr><td>{n}<td>{number(values[k])} {u}" for n, _, k, u in ROWS)
        return page(f"body{{background:{light};font:28px Verdana}}.h{{background:{main};color:#fff;padding:36px 60px;font-size:42px}}"
                    f".l,.r{{position:absolute;top:170px;padding:0 50px}}.l{{left:0;width:560px}}.r{{right:0;width:640px;background:#fff;padding:30px;height:900px}}"
                    f"td{{border-bottom:2px solid #bbb;padding:17px 6px;font-size:29px}}td+td{{text-align:right}}p{{margin-bottom:28px;line-height:1.45;font-size:27px}}"
                    f".d{{position:absolute;top:1150px;left:50px;font:36px Consolas;border:3px dashed #555;padding:26px;line-height:1.6;background:#fff}}",
                    f"<div class=h>{brand} {p['product']}</div><div class=l><p><b>Ingredients</b><br>{listed}.</p><p><b>{p['allergens']}.</b></p>{note}"
                    f"<p>Made by<br><b>{p['maker']}</b><br>{p['city']}, India</p><p>Lic. No.<br><b>{p['licence_number']}</b></p></div>"
                    f"<div class=r><b>Nutritional information</b><br><small>typical values per 100 g</small><table>{rows}</table></div>"
                    f"<div class=d>Batch No. {p['batch']}<br>PKD {made.replace('/', '.')}<br>BEST BEFORE {best.replace('/', '.')}</div>")
    rows = "".join(f"<tr><td>{h} / {n} ({u})<td>{number(values[k])}" for n, h, k, u in ROWS)
    return page(f"body{{background:#fff;padding:60px 80px;font:28px 'Nirmala UI'}}h2{{color:{main};font-size:42px}}p{{margin:13px 0;line-height:1.4}}"
                f"td,th{{border:2px solid {main};padding:8px 14px;text-align:left}}td+td,th+th{{text-align:right;width:260px}}th{{background:{main};color:#fff}}",
                f"<h2>{hindi} / {brand} {p['product']}</h2><p><b>सामग्री / Ingredients:</b> {listed}.</p><p><b>{p['allergens']}.</b></p>{note}"
                f"<table><tr><th>पोषण संबंधी जानकारी / Nutritional information<th>प्रति / Per 100 g{rows}</table>"
                f"<p>निर्माता / Made by: {p['maker']}, {p['city']}</p><p>लाइसेंस सं. / Lic. No. <b>{p['licence_number']}</b></p>"
                f"<p>बैच सं. / Batch No.: <b>{p['batch']}</b><br>निर्माण तिथि / Mfg. date: <b>{made}</b><br>इससे पहले उपयोग करें / Best before: <b>{best}</b></p>")


def lab(papers, layout):
    if LAB not in papers:
        return invoice(papers)
    p = papers[LAB]
    rows = [r for r in ROWS if r[2] not in ("added", "trans")]
    note = f"<p style='font-size:21px;color:#666'>{p['hidden_note']}</p>" if p.get("hidden_note") else ""
    sign = "<p style=\"font:46px 'Ink Free';margin-top:60px;color:#223a80\">M. Ghoshal</p><p>Authorised signatory</p>"
    if layout == "test report":
        body = "".join(f"<tr><td>{i}<td>{n}<td>{u}<td>{number(p[k])}<td>±{p[k] * 0.03:.1f}<td>IS {7000 + i * 13}" for i, (n, _, k, u) in enumerate(rows, 1))
        return page("body{padding:70px;font:27px Calibri}h1{font-size:40px;color:#0b3d6b}h2{text-align:center;font-size:42px;margin:30px;text-decoration:underline}"
                    "td,th{border:1.5px solid #333;padding:13px 10px}.i td{border:none;padding:5px}p{margin-top:22px}",
                    f"<h1>Kaveri Specimen Analytical Services</h1><div>44 Model Road, Hyderabad</div><hr><h2>TEST REPORT</h2><table class=i>"
                    f"<tr><td>Report No.<td>{p['report_number']}<td>Sample received<td>{worded(p['received_on'])}<tr><td>Sample<td>{p['product']}<td>Date of analysis<td>{worded(p['analysed_on'])}"
                    f"<tr><td>Batch No.<td>{p['batch']}<td>Seal<td>Intact</table><br><table><tr><th>S. No.<th>Parameter<th>Unit<th>Result per 100 g<th>Uncertainty<th>Method{body}</table>"
                    f"<p>Results relate only to the sample tested.</p>{note}{sign}")
    if layout == "certificate":
        body = "".join(f"<tr><td>{n}<td>{number(p[k])} {u}/100 g" for n, _, k, u in rows)
        return page("body{padding:90px;font:29px 'Courier New'}h2{text-align:center;font-size:44px;margin:26px 0 50px;letter-spacing:4px}td{padding:12px 6px}"
                    ".r td{border-bottom:2px dotted #555}p{margin-top:26px}",
                    f"<div style='text-align:center'>MALWA SPECIMEN LABORATORY, INDORE</div><h2>CERTIFICATE OF ANALYSIS</h2><table><tr><td>CERTIFICATE NO.<td>{p['report_number']}"
                    f"<tr><td>PRODUCT<td>{p['product']}<tr><td>BATCH<td>{p['batch']}<tr><td>RECEIVED<td>{p['received_on'].replace('/', '.')}<tr><td>ANALYSED ON<td>{p['analysed_on'].replace('/', '.')}</table>"
                    f"<p><b>FOUND BY ANALYSIS</b></p><table class=r>{body}</table><p>Valid for the batch named above only.</p>{note}{sign}")
    if layout == "declared and found":
        label = papers[BACK]
        body = "".join(f"<tr><td>{n}, {u}<td>{number(label[k])}<td>{number(p[k])}<td>{'complies' if i % 3 else 'see remark'}" for i, (n, _, k, u) in enumerate(rows, 1))
        return page("body{padding:80px;font:27px Verdana}h2{font-size:40px;margin-bottom:8px}td,th{border-bottom:2px solid #888;padding:15px 8px;text-align:left}p{margin:24px 0;line-height:1.6}",
                    f"<div>Narmada Specimen Testing House, Bhopal</div><h2>Nutrition testing: summary of findings</h2><p>Ref. {p['report_number']}. Sample: {p['product']}, lot {p['batch']}. "
                    f"Received {worded(p['received_on'])}, tested {worded(p['analysed_on'])}.</p><table><tr><th>Per 100 g<th>Declared<th>Found<th>Remark{body}</table>"
                    f"<p>The remark column refers to the method and not to the label.</p>{note}{sign}")
    body = "".join(f"<tr><td>{h} / {n}<td>{u}<td>{number(p[k])}" for n, h, k, u in rows)
    return page("body{padding:70px 80px;font:28px 'Nirmala UI'}h2{text-align:center;font-size:38px;margin:8px}td,th{border:2px solid #222;padding:9px 14px}p{margin:14px 0}"
                ".i td{border:none;border-bottom:1px solid #999}",
                f"<h2>खाद्य विश्लेषक की रिपोर्ट</h2><h2>REPORT OF THE FOOD ANALYST</h2><p style='text-align:center'>Godavari Specimen Food Laboratory, Nashik</p><table class=i>"
                f"<tr><td>रिपोर्ट सं. / Report No.<td>{p['report_number']}<tr><td>नमूना / Sample<td>{p['product']}<tr><td>बैच सं. / Batch No.<td>{p['batch']}"
                f"<tr><td>प्राप्ति तिथि / Date of receipt<td>{p['received_on']}<tr><td>विश्लेषण तिथि / Date of analysis<td>{p['analysed_on']}</table><br>"
                f"<table><tr><th>परीक्षण / Test<th>इकाई / Unit<th>Found per 100 g{body}</table><p>परिणाम केवल प्राप्त नमूने के लिए हैं। Results refer only to the sample received.</p>{note}{sign}")


def invoice(papers):
    p = papers[BACK]
    return page("body{padding:80px;font:30px Arial}h1{text-align:center;margin-bottom:40px}td,th{border:2px solid #333;padding:18px}p{margin:20px 0}",
                f"<h1>TAX INVOICE</h1><p>Seller: Specimen Packaging Works, Pune</p><p>Buyer: {p['maker']}</p><p>Invoice No. SPW/1182 &nbsp; Date 06/11/2026</p>"
                "<table><tr><th>Item<th>Quantity<th>Rate<th>Amount<tr><td>Printed laminate roll<td>40<td>1850<td>74000<tr><td>Carton box, 5 ply<td>300<td>42<td>12600"
                "<tr><td colspan=3>GST 18%<td>15588<tr><td colspan=3><b>Total</b><td><b>102188</b></table>")


def licence(papers, layout):
    p = papers[LICENCE]
    place = f"Plot 14, Food Park, {p['city']}"
    small = "<p style='text-align:center;font-size:23px;color:#666'>(specimen form, not issued by any authority)</p>"
    if layout == "certificate":
        return page("body{border:14px double #7a5a1e;padding:90px;font:32px Cambria;text-align:center}h1{font-size:58px;color:#7a5a1e}p{margin:30px 0;line-height:1.5}b{font-size:38px}",
                    f"<h1>LICENCE</h1><p>under the Food Safety and Standards Act, 2006</p>{small}<p>Licence Number<br><b style='font-size:54px'>{p['licence_number']}</b></p>"
                    f"<p>granted to<br><b>{p['holder']}</b><br>{place}</p><p>for the manufacture of<br><b>{p['category']}</b></p>"
                    f"<p>Valid from {worded(p['valid_from'])}<br>Valid until <b>{worded(p['valid_until'])}</b></p>")
    if layout == "letter":
        return page("body{padding:130px 120px;font:33px/1.7 Georgia}p{margin-bottom:40px}h1{font-size:40px;margin-bottom:50px}",
                    f"<p>Office of the Designated Officer (specimen)<br>{p['city']}</p><h1>Subject: grant of food licence</h1>{small}<p>Licence No. {p['licence_number']} is granted to "
                    f"{p['holder']}, {place}, for the manufacture of {p['category'].lower()}.</p><p>The licence takes effect on {worded(p['valid_from'])} and is valid until {worded(p['valid_until'])}, "
                    f"unless it is suspended or cancelled before that date.</p><p>Designated Officer</p>")
    fields = (("लाइसेंस संख्या", "Licence Number", p["licence_number"]), ("लाइसेंस धारक", "Name of licence holder", p["holder"]), ("पता", "Address", place),
              ("खाद्य श्रेणी", "Food category", p["category"]), ("से मान्य", "Valid from", p["valid_from"]), ("तक मान्य", "Valid until", p["valid_until"]))
    if layout == "table":
        rows = "".join(f"<tr><td>{i}<td>{e}<td><b>{v}</b>" for i, (_, e, v) in enumerate(fields, 1))
        return page("body{padding:90px 80px;font:30px 'Times New Roman'}h1{text-align:center;font-size:44px}td{border:2px solid #222;padding:26px 16px}p{margin:20px 0}",
                    f"<h1>FORM C: LICENCE FORMAT</h1><p style='text-align:center'>Food Safety and Standards Act, 2006</p>{small}<table>{rows}</table><p>Place: {p['city']}</p><p>Designated Officer (specimen)</p>")
    rows = "".join(f"<p><small>{h} / {e}</small><br><b>{v}</b></p>" for h, e, v in fields)
    return page("body{padding:80px;font:32px 'Nirmala UI';background:#f4faf3}h1{text-align:center;font-size:46px;color:#1f5130}p{margin:28px 0;border-bottom:1px solid #9ab}b{font-size:38px}",
                f"<h1>खाद्य कारोबार लाइसेंस<br>FOOD BUSINESS LICENCE</h1>{small}{rows}")


HTML = {FRONT: front, BACK: back, LAB: lab, LICENCE: licence}


def shade(rng, low, high):
    """A soft light that falls off to one side."""
    return Image.linear_gradient("L").resize((W * 2, H * 2)).rotate(rng.uniform(0, 360), resample=Image.BICUBIC).crop(
        (W // 2, H // 2, W // 2 + W, H // 2 + H)).point(lambda v: int(low + (high - low) * v / 255))


def damaged(image: Image.Image, kind: str, rng: random.Random) -> Image.Image:
    """What happens to a page on its way into a file. Every page stays readable for a person."""
    if kind == "copy of a copy":
        for share in (0.72, 0.66):
            image = ImageOps.autocontrast(ImageOps.grayscale(image).resize((int(W * share), int(H * share)), Image.LANCZOS))
            image = ImageChops.add(image, Image.effect_noise(image.size, 46), 1, -128).point(lambda v: 255 if v > 158 else 40)
            image = image.rotate(rng.uniform(-1, 1), Image.BICUBIC, fillcolor=255).resize(SIZE, Image.BICUBIC)
        return image.convert("RGB")
    if kind == "phone from afar":
        small = image.resize((W * 52 // 100, H * 52 // 100), Image.LANCZOS)
        far = Image.new("RGB", (W * 8 // 10, H * 8 // 10), (112, 92, 70))
        far.paste(small.rotate(rng.uniform(-6, 6), Image.BICUBIC, expand=True, fillcolor=(112, 92, 70)), (rng.randint(40, 150), rng.randint(60, 260)))
        far = ImageChops.multiply(far.resize(SIZE, Image.BICUBIC), Image.merge("RGB", [shade(rng, 140, 255)] * 3))
        return ImageChops.add(far, Image.effect_noise(SIZE, 10).convert("RGB"), 1, -128)
    if kind == "phone photo":
        j = lambda: rng.uniform(-70, 25)  # noqa: E731
        image = image.transform(SIZE, Image.PERSPECTIVE, quad(j(), j(), W - j(), j(), W - j(), H - j(), j(), H - j()),
                                Image.BICUBIC, fillcolor=(92, 78, 64))
        image = ImageChops.multiply(image, Image.merge("RGB", [shade(rng, 120, 255)] * 3)).filter(ImageFilter.GaussianBlur(1.2))
        return ImageChops.add(image, Image.effect_noise(SIZE, 14).convert("RGB"), 1, -128)
    if kind == "fax":
        small = ImageOps.autocontrast(ImageOps.grayscale(image).resize((W * 3 // 4, H * 3 // 4), Image.LANCZOS))
        small = ImageChops.add(small, Image.effect_noise(small.size, 40), 1, -128).point(lambda v: 255 if v > 150 else 0)
        return small.rotate(rng.uniform(-1.4, 1.4), fillcolor=255).resize(SIZE, Image.BICUBIC).convert("RGB")
    if kind == "fold":
        y, dark = rng.randint(500, 1250), Image.new("L", SIZE, 255)
        draw = ImageDraw.Draw(dark)
        draw.line((0, y, W, y + rng.randint(-40, 40)), fill=95, width=5)
        draw.line((rng.randint(400, 840), 0, rng.randint(400, 840), H), fill=120, width=4)
        image = ImageChops.multiply(image, Image.merge("RGB", [dark.filter(ImageFilter.GaussianBlur(3))] * 3))
        return ImageEnhance.Contrast(image.rotate(rng.uniform(-3.2, 3.2), Image.BICUBIC, fillcolor=(150, 146, 140))).enhance(0.75)
    if kind == "low resolution":
        return image.resize((W * 45 // 100, H * 45 // 100), Image.LANCZOS).resize(SIZE, Image.BICUBIC)
    if kind == "glare":
        light = Image.new("L", SIZE, 0)
        x, y = rng.randint(200, W - 200), rng.randint(300, H - 300)
        ImageDraw.Draw(light).ellipse((x - 330, y - 200, x + 330, y + 200), fill=150)
        light = light.filter(ImageFilter.GaussianBlur(90))
        return Image.composite(Image.new("RGB", SIZE, "white"), image, light).rotate(rng.uniform(-2, 2), Image.BICUBIC, fillcolor=(60, 60, 64))
    if kind == "stain":
        cup = Image.new("L", SIZE, 0)
        x, y, r = rng.randint(200, W - 200), rng.randint(300, H - 300), rng.randint(150, 210)
        ImageDraw.Draw(cup).ellipse((x - r, y - r, x + r, y + r), outline=130, width=22, fill=35)
        image = Image.composite(Image.new("RGB", SIZE, (142, 98, 52)), image, cup.filter(ImageFilter.GaussianBlur(5)))
        pen = ImageDraw.Draw(image)
        a, b = rng.randint(80, 900), rng.randint(200, 1400)
        pen.line((a, b, a + 28, b + 34, a + 96, b - 60), fill=(28, 52, 150), width=6)
        return image
    return image


def quad(*corners):
    """The eight numbers of a perspective change that puts these corners of the page at the corners of the picture."""
    (x0, y0, x1, y1, x2, y2, x3, y3) = corners
    dx1, dx2, sx = x1 - x2, x3 - x2, x0 - x1 + x2 - x3
    dy1, dy2, sy = y1 - y2, y3 - y2, y0 - y1 + y2 - y3
    d = dx1 * dy2 - dx2 * dy1
    g, h = (sx * dy2 - dx2 * sy) / d, (dx1 * sy - sx * dy1) / d
    return ((x1 - x0 + g * x1) / W, (x3 - x0 + h * x3) / H, x0, (y1 - y0 + g * y1) / W, (y3 - y0 + h * y3) / H, y0, g / W, h / H)


def draw(cases: list[Case], root: Path) -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as play:
        browser = play.chromium.launch(channel="msedge")
        tab = browser.new_page(viewport={"width": W, "height": H})
        for case in cases:
            sheet = Image.new("RGB", (W * 2, H * 2), "white")
            for i, paper in enumerate(PAPERS):
                scan, target = case.scan[paper], root / FOLDERS[paper] / f"{case.id}.jpg"
                target.parent.mkdir(parents=True, exist_ok=True)
                tab.set_content(HTML[paper](case.papers, scan["layout"]))
                tab.screenshot(path=str(target), type="jpeg", quality=95)
                seed = f"{case.id}{i}"
                random.seed(seed)
                image = damaged(Image.open(target).convert("RGB"), scan["damage"], random.Random(seed))
                image.save(target, quality=72, dpi=(150, 150))
                sheet.paste(image, (W * (i % 2), H * (i // 2)))
            (root / "one_sheet").mkdir(exist_ok=True)
            sheet.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS).save(root / "one_sheet" / f"{case.id}.jpg", quality=72)
        browser.close()
