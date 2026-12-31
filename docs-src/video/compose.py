# Builds video frames: branded background, chapter band, phone, caption, progress, tap ripple
import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *  # repo paths (kpaths.py)
import json, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
NAVY, NAVY2, GOLD, GOLD2, WHITE = (13, 21, 48), (22, 34, 74), (212, 173, 63), (240, 210, 122), (255, 255, 255)
F = lambda f, s: ImageFont.truetype(f, s)
POP_B = font('Poppins-Bold.ttf')
POP_M = font('Poppins-Medium.ttf')
INT_S = font('Inter-SemiBold.otf')
INT_M = font('Inter-Medium.otf')
SHOTS = json.load(open(work('video') / 'shots.json'))
NCH = max(s['ch'] for s in SHOTS)

# phone placement
PW = 610; PH = round(PW * 1688 / 780); PX = (W - PW) // 2; PY = 318
def map_tap(x, y): return PX + x * PW / 390, PY + y * PH / 844

def logo_circle(d):
    lg = Image.open(LOGO).convert('RGB').resize((d, d), Image.LANCZOS)
    m = Image.new('L', (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, d * 4 - 1, d * 4 - 1], fill=255); m = m.resize((d, d), Image.LANCZOS)
    out = Image.new('RGBA', (d + 16, d + 16), (0, 0, 0, 0)); ring = Image.new('L', ((d + 16) * 4,) * 2, 0)
    ImageDraw.Draw(ring).ellipse([0, 0, (d + 16) * 4 - 1, (d + 16) * 4 - 1], fill=255); ring = ring.resize((d + 16,) * 2, Image.LANCZOS)
    out.paste(Image.new('RGBA', (d + 16, d + 16), GOLD + (255,)), (0, 0), ring); out.paste(lg, (8, 8), m); return out

def background():
    y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(0, 1, W)[None, :, None]
    t = np.clip(0.65 * y + 0.35 * x, 0, 1)
    img = (np.array(NAVY) * (1 - t) + np.array(NAVY2) * t).astype(np.uint8)
    img = np.ascontiguousarray(np.broadcast_to(img, (H, W, 3)))
    grid = img.copy()
    for g in range(0, W, 54): cv2.line(grid, (g, 0), (g, H), GOLD, 1)
    for g in range(0, H, 54): cv2.line(grid, (0, g), (W, g), GOLD, 1)
    img = cv2.addWeighted(grid, 0.06, img, 0.94, 0)
    # soft gold glow top-right
    glow = np.zeros((H // 4, W // 4, 3), np.uint8); cv2.circle(glow, (W // 4 - 30, 40), 140, GOLD, -1)
    glow = cv2.resize(cv2.GaussianBlur(glow, (0, 0), 50), (W, H)); img = cv2.add(img, (glow * 0.18).astype(np.uint8))
    return Image.fromarray(img)

BG = background(); LOGO_S = logo_circle(76); LOGO_L = logo_circle(300)

def wrap(draw, text, font, maxw):
    words = text.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def rounded_mask(w, h, r):
    m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], radius=r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)
SCREEN_MASK = rounded_mask(PW, PH, 46)

def frame_for(shot):
    """Static frame for one step (no ripple)."""
    im = BG.copy(); d = ImageDraw.Draw(im)
    # top band
    pill = 'KHARCHA · HOW TO USE'; fp = F(POP_M, 24)
    pw = d.textlength(pill, font=fp) + 44
    d.rounded_rectangle([60, 70, 60 + pw, 116], radius=23, outline=GOLD, width=2); d.text((82, 77), pill, font=fp, fill=GOLD2)
    im.paste(LOGO_S, (W - 60 - LOGO_S.width, 54), LOGO_S)
    d.text((60, 140), f"STEP {shot['ch']} OF {NCH}", font=F(POP_M, 28), fill=GOLD2)
    d.text((58, 172), shot['chapter'], font=F(POP_B, 62), fill=WHITE)
    # phone bezel + screen
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([PX - 22, PY - 18, PX + PW + 22, PY + PH + 30], radius=70, fill=(0, 0, 0, 150))
    im.paste(shadow.filter(ImageFilter.GaussianBlur(24)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([PX - 14, PY - 14, PX + PW + 14, PY + PH + 14], radius=60, fill=(6, 9, 20), outline=(212, 173, 63), width=2)
    scr = Image.open(work('video') / shot['file']).convert('RGB').resize((PW, PH), Image.LANCZOS)
    im.paste(scr, (PX, PY), SCREEN_MASK)
    # caption
    fc = F(INT_S, 40); lines = wrap(d, shot['text'], fc, W - 170)
    cy0 = PY + PH + 44; lh = 54; boxh = len(lines) * lh + 40
    d.rounded_rectangle([60, cy0, W - 60, cy0 + boxh], radius=26, fill=(25, 37, 80))
    d.rounded_rectangle([60, cy0, 68, cy0 + boxh], radius=4, fill=GOLD)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=fc); d.text(((W - tw) / 2 + 4, cy0 + 18 + i * lh), ln, font=fc, fill=WHITE)
    # progress
    d.rounded_rectangle([60, H - 46, W - 60, H - 38], radius=4, fill=(40, 52, 96))
    d.rounded_rectangle([60, H - 46, 60 + (W - 120) * shot['ch'] / NCH, H - 38], radius=4, fill=GOLD)
    return np.array(im)

def ripple(base, tap, k, n=20):
    """Tap marker: expanding gold ring on a soft white dot. k = frame index since ripple start."""
    if tap is None: return base
    x, y = map_tap(*tap); out = base.copy(); ov = base.copy()
    p = min(1.0, k / n)
    cv2.circle(ov, (int(x), int(y)), 30, (255, 255, 255), -1, cv2.LINE_AA)
    out = cv2.addWeighted(ov, 0.42, out, 0.58, 0)
    cv2.circle(out, (int(x), int(y)), 30, GOLD, 4, cv2.LINE_AA)
    if p < 1:
        r = int(32 + 52 * p); a = 1 - p; ring = out.copy()
        cv2.circle(ring, (int(x), int(y)), r, GOLD2, 6, cv2.LINE_AA)
        out = cv2.addWeighted(ring, a, out, 1 - a, 0)
    return out

def centered(d, y, text, font, fill):
    tw = d.textlength(text, font=font); d.text(((W - tw) / 2, y), text, font=font, fill=fill)

def intro_frame():
    im = BG.copy(); d = ImageDraw.Draw(im)
    im.paste(LOGO_L, ((W - LOGO_L.width) // 2, 330), LOGO_L)
    centered(d, 720, 'Kharcha', F(POP_B, 150), WHITE)
    centered(d, 910, 'How to use the app', F(POP_B, 62), GOLD2)
    centered(d, 1010, 'A step-by-step video tutorial', F(INT_M, 40), (210, 216, 235))
    chips = [f'{NCH} short steps', f'about {round(sum(s["dur"] for s in SHOTS) / 60 + 0.2)} minutes', 'version 1.3.0']; fc = F(POP_M, 30)
    widths = [d.textlength(c, font=fc) + 56 for c in chips]; x = (W - sum(widths) - 24 * (len(chips) - 1)) / 2
    for c, w in zip(chips, widths):
        d.rounded_rectangle([x, 1120, x + w, 1182], radius=31, outline=GOLD, width=2); d.text((x + 28, 1131), c, font=fc, fill=GOLD2); x += w + 24
    centered(d, 1640, 'Prepared by', F(INT_M, 34), (190, 198, 222))
    centered(d, 1690, 'Anshuva Samanta', F(POP_B, 52), GOLD2)
    centered(d, 1768, 'me.anshume.com', F(INT_M, 34), (210, 216, 235))
    return np.array(im)

def outro_frame():
    im = BG.copy(); d = ImageDraw.Draw(im)
    im.paste(logo_circle(210), ((W - 226) // 2, 210), logo_circle(210))
    centered(d, 500, 'You’re all set!', F(POP_B, 92), WHITE)
    centered(d, 625, 'A few good habits', F(POP_M, 40), GOLD2)
    tips = [('1', 'Log spends right after you pay'), ('2', 'Set a monthly budget'), ('3', 'Turn on App lock + fingerprint'), ('4', 'Back up on the 1st of every month')]
    y = 740
    for n, t in tips:
        d.rounded_rectangle([110, y, W - 110, y + 118], radius=24, fill=(25, 37, 80))
        d.rounded_rectangle([140, y + 29, 200, y + 89], radius=14, fill=GOLD); tw = d.textlength(n, font=F(POP_B, 38)); d.text((170 - tw / 2, y + 33), n, font=F(POP_B, 38), fill=NAVY)
        d.text((232, y + 36), t, font=F(INT_S, 40), fill=WHITE); y += 142
    centered(d, 1380, 'Full guide & privacy report: see the PDFs', F(INT_M, 34), (190, 198, 222))
    centered(d, 1640, 'Prepared by', F(INT_M, 34), (190, 198, 222))
    centered(d, 1690, 'Anshuva Samanta', F(POP_B, 52), GOLD2)
    centered(d, 1768, 'me.anshume.com', F(INT_M, 34), (210, 216, 235))
    return np.array(im)
