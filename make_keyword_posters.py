#!/usr/bin/env python3
"""One keyword per image: 4 separate 1080x1080 posters (also exported 2160x2160 4K-HD)."""
from PIL import Image, ImageDraw
import os
from make_posters import (
    S, SIZE, WHITE, YELLOW, LIME, GREEN_DARK,
    font, F_BLACK, F_SEMI, F_MED,
    crop_square, vertical_gradient, gradient_line,
    draw_text, text_w, prepare_logo, draw_check, cta_bar,
)

def subline_pill(d, x, y, text, centered=False):
    f = font(F_SEMI, 25)
    tw = text_w(d, text, f)
    pw = tw + 44
    x0 = (1080 - pw) / 2 if centered else x
    d.rounded_rectangle([x0*S, y*S, (x0+pw)*S, (y+48)*S], radius=24*S,
                        fill=(7, 32, 21, 215), outline=(164, 224, 84, 200), width=int(2*S))
    draw_text(d, (x0 + 22, y + 10), text, f, WHITE)
    return y + 48

def logo_badge(im, d, position):
    logo = prepare_logo(340 if position == "center" else 290)
    lw, lh = logo.width // S, logo.height // S
    pad_x, pad_y = (28, 18) if position == "center" else (20, 14)
    bw, bh = lw + pad_x * 2, lh + pad_y * 2
    bx = (1080 - bw) // 2 if position == "center" else 44
    by = 34 if position == "center" else 38
    d.rounded_rectangle([bx*S, by*S, (bx+bw)*S, (by+bh)*S], radius=22*S,
                        fill=(255, 255, 255, 242), outline=(164, 224, 84, 255), width=int(3*S))
    im.alpha_composite(logo, (int((bx+pad_x)*S), int((by+pad_y)*S)))
    return by + bh

def center_poster(bg_path, line1, line2, subline, features):
    im = crop_square(Image.open(bg_path).convert("RGBA"), SIZE)
    im.alpha_composite(vertical_gradient((SIZE, SIZE), (6, 28, 18, 220), (6, 28, 18, 0), 0, int(580*S)), (0, 0))
    im.alpha_composite(vertical_gradient((SIZE, SIZE), (6, 28, 18, 0), (6, 28, 18, 190), int(700*S), int(962*S)), (0, int(700*S)))
    d = ImageDraw.Draw(im, "RGBA")
    y = logo_badge(im, d, "center") + 28

    # eyebrow pill (centred, tracked)
    eyebrow = "GARAGE DOOR SPECIALISTS"
    fe = font("Poppins-Bold.ttf", 19)
    track = 3
    ew = text_w(d, eyebrow, fe) + track * (len(eyebrow) - 1)
    pw = ew + 52
    d.rounded_rectangle([(540-pw/2)*S, y*S, (540+pw/2)*S, (y+38)*S], radius=19*S, fill=(164, 224, 84, 235))
    draw_text(d, (540 - ew/2, y + 8), eyebrow, fe, GREEN_DARK, tracking=track)
    y += 56

    fh = font(F_BLACK, 96)
    draw_text(d, (540, y), line1, fh, WHITE, anchor="ma"); y += 104
    draw_text(d, (542, y + 3), line2, fh, (0, 0, 0, 110), anchor="ma")
    draw_text(d, (540, y), line2, fh, YELLOW, anchor="ma"); y += 114
    gradient_line(d, 390, y, 300, h_px=8); y += 28
    subline_pill(d, 0, y, subline, centered=True)

    # feature strip card: 3 checks in a row over the driveway
    card_y = 804
    d.rounded_rectangle([56*S, card_y*S, 1024*S, (card_y+118)*S], radius=26*S,
                        fill=(7, 32, 21, 208), outline=(255, 255, 255, 45), width=int(2*S))
    fs = font(F_SEMI, 24)
    seg_w = 968 / 3
    for i, txt in enumerate(features):
        tw = text_w(d, txt, fs)
        group_w = 40 + tw
        gx = 56 + i * seg_w + (seg_w - group_w) / 2
        draw_check(d, gx + 18, card_y + 59, 16, LIME)
        draw_text(d, (gx + 44, card_y + 45), txt, fs, WHITE)
    return cta_bar(im)

def left_poster(bg_path, line1, line2, subline, features, headline_y=None, grad_end=540):
    im = crop_square(Image.open(bg_path).convert("RGBA"), SIZE)
    im.alpha_composite(vertical_gradient((SIZE, SIZE), (5, 24, 16, 228), (5, 24, 16, 0), 0, int(grad_end*S)), (0, 0))
    im.alpha_composite(vertical_gradient((SIZE, SIZE), (5, 24, 16, 0), (5, 24, 16, 175), int(620*S), int(962*S)), (0, int(620*S)))
    d = ImageDraw.Draw(im, "RGBA")
    y = logo_badge(im, d, "left") + 26
    if headline_y is not None:
        y = headline_y

    fh = font(F_BLACK, 80)
    draw_text(d, (48, y), line1, fh, WHITE); y += 88
    draw_text(d, (50, y + 3), line2, fh, (0, 0, 0, 120))
    draw_text(d, (48, y), line2, fh, YELLOW); y += 96
    gradient_line(d, 48, y, 260, h_px=8); y += 24
    y = subline_pill(d, 48, y, subline) + 22

    # feature pills, vertical on the left (hero photo on the right stays clear)
    fs = font(F_SEMI, 26)
    for txt in features:
        tw = text_w(d, txt, fs)
        pw = tw + 92
        d.rounded_rectangle([44*S, y*S, (44+pw)*S, (y+52)*S], radius=26*S,
                            fill=(7, 32, 21, 220), outline=(164, 224, 84, 170), width=int(2*S))
        draw_check(d, 44 + 30, y + 26, 15, YELLOW)
        draw_text(d, (44 + 56, y + 11), txt, fs, WHITE)
        y += 66
    return cta_bar(im)

POSTERS = [
    # slug, builder args
    ("01-garage-door-service",
     dict(bg_path="images/garage-bg-1.jpg", line1="GARAGE DOOR", line2="SERVICE",
          subline="Professional Repairs & Servicing",
          features=["Garage Door Repairs", "General Maintenance", "Full Door Service"]),
     "center"),
    ("02-sectional-garage-doors",
     dict(bg_path="images/garage-bg-2.jpg", line1="SECTIONAL", line2="GARAGE DOORS",
          subline="Modern Panels  •  Smooth  •  Secure",
          features=["Sectional Panels", "Smooth Opening", "Strong & Secure"]),
     "left"),
    ("03-garage-door-installation",
     dict(bg_path="images/garage-bg-3-installation.jpg", line1="GARAGE DOOR", line2="INSTALLATION",
          subline="New Doors  •  Expert Fitting",
          features=["New Installation", "Door Replacement", "Expert Fitting"]),
     "left"),
    ("04-garage-door-opener-repair",
     dict(bg_path="images/garage-bg-4-opener.jpg", line1="GARAGE DOOR", line2="OPENER REPAIR",
          subline="Motors  •  Remotes  •  Opener Fixes",
          features=["Motor Repair", "Remote Programming", "Opener Replacement"]),
     "left_middle"),
]

def save(im, slug):
    os.makedirs("posters", exist_ok=True)
    hi = im.convert("RGB")
    hi.save(f"posters/{slug}-2160x2160-4K-HD.jpg", quality=95, subsampling=1)
    lo = hi.resize((1080, 1080), Image.LANCZOS)
    lo.save(f"posters/{slug}-1080x1080.jpg", quality=95, subsampling=1)
    print(slug, "saved")

if __name__ == "__main__":
    for slug, kwargs, layout in POSTERS:
        if layout == "center":
            im = center_poster(**kwargs)
        elif layout == "left_middle":
            # headline lower-left so the opener motor (top-left) stays visible
            im = left_poster(**kwargs, headline_y=452, grad_end=740)
        else:
            im = left_poster(**kwargs)
        save(im, slug)
