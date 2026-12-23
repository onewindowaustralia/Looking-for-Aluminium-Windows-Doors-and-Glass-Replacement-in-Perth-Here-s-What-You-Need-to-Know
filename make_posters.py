#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os

W = 1080
S = 2  # render at 2160, downscale to 1080 for crisp text; 2160 exported as 4K-HD
SIZE = W * S

FONT_DIR = "fonts"
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), int(size * S))

F_BLACK = "Poppins-ExtraBold.ttf"
F_BOLD = "Poppins-Bold.ttf"
F_SEMI = "Poppins-SemiBold.ttf"
F_MED = "Poppins-Medium.ttf"

GREEN_DARK = (10, 42, 28)
GREEN = (34, 122, 63)
LIME = (164, 224, 84)
YELLOW = (255, 214, 64)
SOFT_YELLOW = (255, 231, 145)
WHITE = (255, 255, 255)

SERVICES = [
    "Garage Door Service",
    "Sectional Garage Doors",
    "Garage Door Installation",
    "Garage Door Opener Repair",
]
WEBSITE = "www.garagedoorengineer.com.au"
PHONE = "+61 423 418 148"

def crop_square(im, out_size):
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return im.crop((left, top, left + side, top + side)).resize((out_size, out_size), Image.LANCZOS)

def vertical_gradient(size, top_rgba, bottom_rgba, y0=0, y1=None):
    """Full-canvas RGBA gradient image, transparent outside band handled by caller composite region."""
    w, h = size
    if y1 is None: y1 = h
    grad = Image.new("RGBA", (1, y1 - y0))
    for i in range(y1 - y0):
        t = i / max(1, (y1 - y0 - 1))
        c = tuple(int(top_rgba[j] + (bottom_rgba[j] - top_rgba[j]) * t) for j in range(4))
        grad.putpixel((0, i), c)
    return grad.resize((w, y1 - y0))

def paste_gradient(base, grad, y0):
    base.alpha_composite(grad, (0, int(y0 * S)))

def rounded(base_draw_img, box, radius, fill):
    x0, y0, x1, y1 = [v * S for v in box]
    d = ImageDraw.Draw(base_draw_img, "RGBA")
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius * S, fill=fill)
    return base_draw_img

def draw_text(draw, xy, text, fnt, fill, anchor="la", tracking=0):
    x, y = xy[0] * S, xy[1] * S
    if tracking == 0:
        draw.text((x, y), text, font=fnt, fill=fill, anchor=anchor)
        return draw.textlength(text, font=fnt) / S
    # tracked text, left anchored only
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=fnt, fill=fill, anchor="la")
        cx += draw.textlength(ch, font=fnt) + tracking * S
    return (cx - x) / S

def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt) / S

def prepare_logo(target_w):
    im = Image.open("logo-original.png").convert("RGBA")
    # tight crop
    bbox = im.getbbox()
    if bbox: im = im.crop(bbox)
    scale = (target_w * S) / im.width
    nw = int(im.width * scale); nh = int(im.height * scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=180, threshold=2))
    im = ImageEnhance.Contrast(im).enhance(1.25)
    return im

def draw_check(draw, cx, cy, r, bg, fg=(10,42,28)):
    d = draw
    cx, cy, r = cx*S, cy*S, r*S
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=bg)
    # check mark
    lw = max(2, int(5*S))
    d.line([(cx-r*0.48, cy+r*0.02), (cx-r*0.12, cy+r*0.38), (cx+r*0.52, cy-r*0.38)], fill=fg, width=lw, joint="curve")

def gradient_line(draw, x, y, w_px, h_px=8):
    # soft green -> soft yellow horizontal bar
    for i in range(int(w_px*S)):
        t = i / (w_px*S)
        # green (120,200,90) -> yellow (255,214,64)
        r = int(120 + (255-120)*t); g = int(205 + (214-205)*t); b = int(95 + (64-95)*t)
        draw.line([(x*S+i, y*S), (x*S+i, (y+h_px)*S)], fill=(r,g,b), width=1)
    # rounded illusion via overlay rect with radius on separate image skipped; fine at this size

def cta_bar(im, variant=1):
    d = ImageDraw.Draw(im, "RGBA")
    bar_y = 962
    # dark green bar
    d.rectangle([0, bar_y*S, SIZE, SIZE], fill=(8, 36, 24, 255))
    # gradient top edge (green->yellow) 7px
    gradient_line(d, 0, bar_y, 1080, h_px=7)
    # phone icon is drawn as simple handset-ish circle + text; web icon circle
    # Left: website
    # globe circle
    cx, cy = 56, 1021
    r = 24
    d.ellipse([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S], outline=(164,224,84), width=int(3*S))
    d.ellipse([(cx-9)*S,(cy-22)*S,(cx+9)*S,(cy+22)*S], outline=(164,224,84,180), width=int(2*S))
    d.line([(cx-22)*S, cy*S, (cx+22)*S, cy*S], fill=(164,224,84,180), width=int(2*S))
    f_web = font(F_SEMI, 27)
    draw_text(d, (96, bar_y+28), WEBSITE, f_web, WHITE)
    draw_text(d, (98, bar_y+62), "VISIT OUR WEBSITE", font(F_MED, 13), (180,220,170), tracking=2)

    # Divider
    d.line([745*S, (bar_y+18)*S, 745*S, (bar_y+100)*S], fill=(255,255,255,50), width=int(2*S))

    # Right: phone
    cx2, cy2 = 785, 1021
    r2 = 24
    d.ellipse([(cx2-r2)*S,(cy2-r2)*S,(cx2+r2)*S,(cy2+r2)*S], fill=YELLOW)
    # simple phone glyph using arcs/lines is hard; use white/dark "☎" via DejaVu fallback
    try:
        fp = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(26*S))
        draw_text(d, (cx2, cy2-18), "☎", fp, GREEN_DARK, anchor="ma")
    except Exception:
        pass
    f_phone = font(F_BOLD, 31)
    draw_text(d, (824, bar_y+24), PHONE, f_phone, YELLOW)
    draw_text(d, (826, bar_y+64), "CALL NOW — FREE ADVICE", font(F_MED, 13), (255,255,255), tracking=1.5)
    return im

def poster_v1():
    bg = Image.open("images/garage-bg-1.jpg").convert("RGBA")
    im = crop_square(bg, SIZE)
    # top cinematic gradient (dark green-black -> transparent) 0..560
    grad = vertical_gradient((SIZE, SIZE), (6,28,18,215), (6,28,18,0), 0, int(560*S))
    im.alpha_composite(grad, (0,0))
    # soft bottom gradient above CTA for card legibility
    grad2 = vertical_gradient((SIZE, SIZE), (6,28,18,0), (6,28,18,190), int(700*S), int(962*S))
    im.alpha_composite(grad2, (0,int(700*S)))

    d = ImageDraw.Draw(im, "RGBA")

    # Logo badge top centre
    logo = prepare_logo(340)
    lw, lh = logo.width//S, logo.height//S
    pad_x, pad_y = 28, 18
    bw, bh = lw + pad_x*2, lh + pad_y*2
    bx, by = (1080-bw)//2, 34
    d.rounded_rectangle([bx*S, by*S, (bx+bw)*S, (by+bh)*S], radius=22*S, fill=(255,255,255,242))
    d.rounded_rectangle([bx*S, by*S, (bx+bw)*S, (by+bh)*S], radius=22*S, outline=(164,224,84,255), width=int(3*S))
    im.alpha_composite(logo, (int((bx+pad_x)*S), int((by+pad_y)*S)))

    y = by + bh + 30
    # eyebrow (tracked text: compute full tracked width, centre on that)
    eyebrow = "GARAGE DOOR SPECIALISTS"
    fe = font(F_BOLD, 19)
    track = 3
    ew = text_w(d, eyebrow, fe) + track * (len(eyebrow) - 1)
    pill_w = ew + 52
    d.rounded_rectangle([((540-pill_w/2))*S, y*S, ((540+pill_w/2))*S, (y+38)*S], radius=19*S, fill=(164,224,84,235))
    draw_text(d, (540 - ew/2, y+8), eyebrow, fe, GREEN_DARK, tracking=track)

    y += 58
    fh = font(F_BLACK, 96)
    draw_text(d, (540, y), "GARAGE DOOR", fh, WHITE, anchor="ma")
    y += 102
    # yellow SERVICE with slight green shadow
    draw_text(d, (542, y+3), "SERVICE", fh, (0,0,0,110), anchor="ma")
    draw_text(d, (540, y), "SERVICE", fh, YELLOW, anchor="ma")
    y += 112
    gradient_line(d, 390, y, 300, h_px=8)
    y += 26
    draw_text(d, (540, y), "Installation  •  Repairs  •  Openers", font(F_SEMI, 26), (235,245,230), anchor="ma")

    # Services 2x2 card over driveway
    card_y0 = 752
    d.rounded_rectangle([56*S, card_y0*S, 1024*S, 938*S], radius=26*S, fill=(7,32,21,205), outline=(255,255,255,45), width=int(2*S))
    positions = [(88, card_y0+24), (560, card_y0+24), (88, card_y0+100), (560, card_y0+100)]
    fs = font(F_SEMI, 27)
    for (x, yy), txt in zip(positions, SERVICES):
        draw_check(d, x+16, yy+18, 16, LIME)
        draw_text(d, (x+44, yy+4), txt, fs, WHITE)

    im = cta_bar(im, 1)
    return im

def poster_v2():
    bg = Image.open("images/garage-bg-2.jpg").convert("RGBA")
    im = crop_square(bg, SIZE)
    # overall top gradient
    grad = vertical_gradient((SIZE, SIZE), (5,24,16,225), (5,24,16,0), 0, int(520*S))
    im.alpha_composite(grad, (0,0))
    # left-bottom gradient for pills
    grad2 = vertical_gradient((SIZE, SIZE), (5,24,16,0), (5,24,16,200), int(560*S), int(962*S))
    im.alpha_composite(grad2, (0,int(560*S)))

    d = ImageDraw.Draw(im, "RGBA")

    # Logo top-left badge
    logo = prepare_logo(290)
    lw, lh = logo.width//S, logo.height//S
    pad_x, pad_y = 20, 14
    bw, bh = lw + pad_x*2, lh + pad_y*2
    bx, by = 44, 38
    d.rounded_rectangle([bx*S, by*S, (bx+bw)*S, (by+bh)*S], radius=18*S, fill=(255,255,255,245), outline=(255,214,64), width=int(3*S))
    im.alpha_composite(logo, (int((bx+pad_x)*S), int((by+pad_y)*S)))

    # Headline left
    y = by + bh + 34
    fh = font(F_BLACK, 84)
    draw_text(d, (48, y), "GARAGE DOOR", fh, WHITE)
    y += 90
    draw_text(d, (50, y+3), "SERVICE", fh, (0,0,0,120))
    draw_text(d, (48, y), "SERVICE", fh, YELLOW)
    y += 98
    gradient_line(d, 48, y, 260, h_px=8)
    y += 24
    draw_text(d, (48, y), "Installation  •  Repairs  •  Openers", font(F_MED, 24), (220,240,215))

    # Service pills vertical left (over driveway/hedge, garage door right stays hero)
    py = 618
    fs = font(F_SEMI, 26)
    for txt in SERVICES:
        tw = text_w(d, txt, fs)
        pw = tw + 92
        d.rounded_rectangle([44*S, py*S, (44+pw)*S, (py+52)*S], radius=26*S, fill=(7,32,21,215), outline=(164,224,84,160), width=int(2*S))
        draw_check(d, 44+30, py+26, 15, YELLOW)
        draw_text(d, (44+56, py+11), txt, fs, WHITE)
        py += 66

    # Small badge on garage door area? "SECTIONAL DOORS" tag top-right of door - skip, pills cover it

    im = cta_bar(im, 2)
    return im

def save(im, name):
    os.makedirs("posters", exist_ok=True)
    hi = im.convert("RGB")
    hi.save(f"posters/{name}-2160x2160-4K-HD.jpg", quality=95, subsampling=1)
    lo = hi.resize((1080,1080), Image.LANCZOS)
    lo.save(f"posters/{name}-1080x1080.jpg", quality=95, subsampling=1)
    print(name, "saved", hi.size, lo.size)

if __name__ == "__main__":
    save(poster_v1(), "garage-door-service-v1-front")
    save(poster_v2(), "garage-door-service-v2-angled")
