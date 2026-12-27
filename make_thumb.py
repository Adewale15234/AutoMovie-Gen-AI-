import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720

PRESETS = {
    "office": {
        "out": "static/thumb_excel_word.png",
        "left_bg": (28, 12, 18),
        "right_bg": (10, 29, 34),
        "left_accent": (239, 68, 68),
        "right_accent": (52, 211, 153),
        "left_badge": "AMATEUR",
        "right_badge": "PRO",
        "extra_badge": "FIX THIS!",
        "left_hero": "7 MISTAKES",
        "right_hero": "CLEAN FILES",
        "left_header": "FINAL_v2_REAL_NEW(1).docx",
        "right_header": "Q4_Report_Final.pdf  •  Aligned",
        "left_rows": [
            "Name      Age   Score   Dept",
            "Amina     21   88.5    Math",
            "Tunde   19    ###     Bio",
            "Kemi 22   91.0  CS   EXTRA",
            "Sheet1    #REF!   ERR_VAL",
        ],
        "right_rows": [
            "Amina | 200 | 88.5%",
            "Tunde | 200 | 94.0%",
            "Kemi | 200 | 91.0%",
            "AVERAGE | 200 | 91.2%",
        ],
        "footer": "ADERIKTECH  •  TECH VISTA",
        "mode": "table",
    },
    "security": {
        "out": "static/thumb_whatsapp_security.png",
        "left_bg": (32, 11, 16),
        "right_bg": (9, 31, 28),
        "left_accent": (239, 68, 68),
        "right_accent": (52, 211, 153),
        "left_badge": "HACKED?",
        "right_badge": "LOCKED",
        "extra_badge": "2FA ON",
        "left_hero": "OTP STOLEN",
        "right_hero": "6 FIXES NOW",
        "left_header": "WHATSAPP & BANK SCAMS",
        "right_header": "6 SETTINGS TO CHANGE",
        "left_rows": [
            "X  SIM Swap / Forwarded SMS",
            "X  Fake Bank Link Login",
            "X  Unknown Linked Device",
            "X  Payment Reversal Scam",
        ],
        "right_rows": [
            "OK  Two-Step PIN + Passkey",
            "OK  SIM / eSIM Lock Enabled",
            "OK  Linked Devices Audited",
            "OK  Bank Alerts + 5-Min Plan",
        ],
        "footer": "ADERIKTECH  •  TECH VISTA  •  6 SETTINGS",
        "mode": "list",
    },
}


def load_font(candidates, size):
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_centered(draw, box, text, font, fill, shadow=None):
    x0, y0, x1, y1 = box
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = x0 + (x1 - x0 - tw) / 2 - bbox[0]
    ty = y0 + (y1 - y0 - th) / 2 - bbox[1]
    if shadow:
        draw.text((tx + 2, ty + 3), text, font=font, fill=shadow)
    draw.text((tx, ty), text, font=font, fill=fill)


def draw_shadow_card(base, box, radius, fill, outline=None, width=0, offset=(0, 14), alpha=125):
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sx0, sy0, sx1, sy1 = box[0] + offset[0], box[1] + offset[1], box[2] + offset[0], box[3] + offset[1]
    sd.rounded_rectangle([sx0, sy0, sx1, sy1], radius=radius, fill=(0, 0, 0, alpha))
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def parse_rows(raw):
    if not raw:
        return []
    if isinstance(raw, list):
        return raw
    raw = raw.strip()
    if raw.startswith("["):
        return json.loads(raw)
    return [line.strip() for line in raw.split(";") if line.strip()]


def build_thumb(cfg):
    bold_fonts = [
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
    ]
    reg_fonts = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
    ]

    f_badge = load_font(bold_fonts, 36)
    f_hero = load_font(bold_fonts, 74)
    f_sub = load_font(bold_fonts, 28)
    f_hdr = load_font(bold_fonts, 26)
    f_row = load_font(reg_fonts, 24)
    f_vs = load_font(bold_fonts, 38)

    l_bg = tuple(cfg["left_bg"])
    r_bg = tuple(cfg["right_bg"])
    l_acc = tuple(cfg["left_accent"])
    r_acc = tuple(cfg["right_accent"])

    img = Image.new("RGBA", (W, H), (10, 15, 25, 255))
    bg = ImageDraw.Draw(img)
    bg.rectangle([0, 0, 640, H], fill=(*l_bg, 255))
    bg.rectangle([640, 0, W, H], fill=(*r_bg, 255))

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-140, 60, 600, 720], fill=(*l_acc, 70))
    gd.ellipse([680, 50, 1440, 720], fill=(*r_acc, 65))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(95)))

    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grd = ImageDraw.Draw(grid)
    for x in range(0, W, 64):
        grd.line([(x, 0), (x, H)], fill=(255, 255, 255, 10), width=1)
    for y in range(0, H, 64):
        grd.line([(0, y), (W, y)], fill=(255, 255, 255, 10), width=1)
    img = Image.alpha_composite(img, grid)

    d = ImageDraw.Draw(img)
    draw_shadow_card(img, [28, 26, 616, 636], 26, (38, 15, 22, 245), (*l_acc, 230), 3)
    draw_shadow_card(img, [664, 26, 1252, 636], 26, (12, 39, 35, 245), (*r_acc, 230), 3)

    d.rounded_rectangle([58, 56, 285, 118], 14, fill=(220, 38, 38, 255))
    draw_centered(d, [58, 56, 285, 118], cfg["left_badge"], f_badge, (255, 255, 255, 255), (90, 0, 0, 200))

    d.rounded_rectangle([694, 56, 895, 118], 14, fill=(16, 185, 129, 255))
    draw_centered(d, [694, 56, 895, 118], cfg["right_badge"], f_badge, (9, 20, 18, 255))

    if cfg.get("extra_badge"):
        d.rounded_rectangle([915, 56, 1222, 118], 14, fill=(250, 204, 21, 255))
        draw_centered(d, [915, 56, 1222, 118], cfg["extra_badge"], f_badge, (17, 24, 39, 255))

    d.text((60, 136), cfg["left_hero"], font=f_hero, fill=(0, 0, 0, 190))
    d.text((58, 133), cfg["left_hero"], font=f_hero, fill=(255, 255, 255, 255))
    d.text((696, 136), cfg["right_hero"], font=f_hero, fill=(0, 0, 0, 190))
    d.text((694, 133), cfg["right_hero"], font=f_hero, fill=(255, 255, 255, 255))

    # Left card
    draw_shadow_card(img, [58, 238, 586, 602], 18, (248, 250, 252, 255))
    d.rounded_rectangle([58, 238, 586, 296], 18, fill=(153, 27, 27, 255))
    d.rectangle([58, 276, 586, 296], fill=(153, 27, 27, 255))
    d.text((82, 254), cfg["left_header"], font=f_hdr, fill=(255, 255, 255, 255))

    y = 324
    for i, row in enumerate(cfg["left_rows"][:5]):
        if cfg["mode"] == "list":
            d.rounded_rectangle([82, y - 6, 562, y + 46], 10, fill=(254, 242, 242, 255))
            d.text((100, y + 5), row, font=f_hdr if i % 2 == 0 else f_row, fill=(185, 28, 28, 255) if i % 2 == 0 else (30, 41, 59, 255))
            y += 62
        else:
            col = (185, 28, 28, 255) if any(k in row for k in ("###", "#REF!", "ERR")) else (30, 41, 59, 255)
            d.text((84, y), row, font=f_hdr if i == 0 or col[0] == 185 else f_row, fill=col)
            d.line([(84, y + 40), (560, y + 40)], fill=(226, 232, 240, 255), width=2)
            y += 52

    # Right card
    draw_shadow_card(img, [694, 238, 1222, 602], 18, (255, 255, 255, 255))
    d.rounded_rectangle([694, 238, 1222, 296], 18, fill=(6, 95, 70, 255))
    d.rectangle([694, 276, 1222, 296], fill=(6, 95, 70, 255))
    d.text((718, 254), cfg["right_header"], font=f_hdr, fill=(255, 255, 255, 255))

    y = 324
    for i, row in enumerate(cfg["right_rows"][:5]):
        if cfg["mode"] == "list":
            d.rounded_rectangle([718, y - 6, 1198, y + 46], 10, fill=(236, 253, 245, 255))
            d.text((736, y + 5), row, font=f_hdr if i % 2 == 0 else f_row, fill=(6, 95, 70, 255) if i % 2 == 0 else (15, 23, 42, 255))
            y += 62
        else:
            parts = [p.strip() for p in row.split("|")]
            is_avg = row.upper().startswith("AVERAGE")
            if is_avg:
                d.rectangle([694, y - 6, 1222, y + 42], fill=(236, 253, 245, 255))
            xs = [718, 895, 1045]
            for cx, part in zip(xs, parts):
                d.text((cx, y), part, font=f_hdr if is_avg else f_row, fill=(5, 150, 105, 255) if is_avg else (15, 23, 42, 255))
            d.line([(718, y + 44), (1198, y + 44)], fill=(226, 232, 240, 255), width=2)
            y += 54

    draw_shadow_card(img, [598, 294, 682, 378], 42, (250, 204, 21, 255), (17, 24, 39, 255), 4)
    draw_centered(d, [598, 294, 682, 378], "VS", f_vs, (17, 24, 39, 255))

    footer_w = min(1252, max(616, 44 + len(cfg["footer"]) * 18))
    d.rounded_rectangle([28, 654, footer_w, 704], 14, fill=(15, 23, 42, 240), outline=(250, 204, 21, 180), width=2)
    draw_centered(d, [28, 654, footer_w, 704], cfg["footer"], f_sub, (250, 204, 21, 255))

    out = Path(cfg["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, format="PNG", optimize=True)
    print(f"Saved {out.resolve()}")


def main():
    p = argparse.ArgumentParser(description="Universal Tech Vista thumbnail generator")
    p.add_argument("--preset", choices=PRESETS.keys(), default="security")
    p.add_argument("--config", help="Optional JSON file overriding any preset fields")
    p.add_argument("--out")
    p.add_argument("--left-badge")
    p.add_argument("--right-badge")
    p.add_argument("--extra-badge")
    p.add_argument("--left-hero")
    p.add_argument("--right-hero")
    p.add_argument("--left-header")
    p.add_argument("--right-header")
    p.add_argument("--left-rows", help="Semicolon-separated rows or JSON list")
    p.add_argument("--right-rows", help="Semicolon-separated rows or JSON list")
    p.add_argument("--footer")
    p.add_argument("--mode", choices=["list", "table"])
    args = p.parse_args()

    cfg = dict(PRESETS[args.preset])
    if args.config:
        cfg.update(json.loads(Path(args.config).read_text(encoding="utf-8")))

    for k, v in vars(args).items():
        if k in ("preset", "config") or v is None:
            continue
        key = k.replace("-", "_")
        if key in ("left_rows", "right_rows"):
            cfg[key] = parse_rows(v)
        else:
            cfg[key] = v

    build_thumb(cfg)


if __name__ == "__main__":
    main()