import os, io, math
from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_DIR = os.path.join(REPO_DIR, 'site')
IMG_DIR  = os.path.join(SITE_DIR, 'img', 'c')
MAT_DIR  = os.path.join(SITE_DIR, 'img', 'm')
CAD_DIR  = os.path.join(REPO_DIR, 'gen', 'cad')
LOGO_PNG = os.path.join(SITE_DIR, 'img', 'teakline-avatar.png')
OUT_PDF  = os.path.join(SITE_DIR, 'Teakline_Jepara_Lookbook_2026.pdf')

W_MM, H_MM = 420.0, 297.0
PAGE_SIZE = (W_MM * mm, H_MM * mm)

# Register crisp TrueType fonts (embedded as true vector outlines in PDF)
def reg_font(alias, paths):
    for p in paths:
        if os.path.exists(p):
            pdfmetrics.registerFont(TTFont(alias, p))
            return alias
    return 'Helvetica'

F_SERIF   = reg_font('Georgia',  [r'C:\Windows\Fonts\georgia.ttf',  r'C:\Windows\Fonts\times.ttf',  '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'])
F_SERIF_I = reg_font('GeorgiaI', [r'C:\Windows\Fonts\georgiai.ttf', r'C:\Windows\Fonts\timesi.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',  '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf'])
F_SANS    = reg_font('Segoe',    [r'C:\Windows\Fonts\segoeui.ttf',  r'C:\Windows\Fonts\arial.ttf',  '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',                 '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'])
F_SANS_B  = reg_font('SegoeB',   [r'C:\Windows\Fonts\segoeuib.ttf', r'C:\Windows\Fonts\arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',            '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'])

# Colors
NIGHT    = '#191512'
PAPER    = '#F5F2ED'
INK      = '#0A0A0A'
INK_ED   = '#191512'
INK_SUB  = '#2B2B2B'
MUTED    = '#5C5349'
BRASS    = '#8E6B42'
BRASS_LT = '#C9A77A'
IVORY    = '#F3EDE3'
RULE     = '#D8CFC2'
GRID     = '#B8B8B8'
HATCH    = '#8C8C8C'
RED      = '#B91C1C'
BLUE     = '#1D4ED8'
TBL_HDR  = '#F3F1EC'

# ------------------------------------------------------------------------------
# Vector Drawing Primitives (coordinates in mm, bottom-left origin = ReportLab native!)
# ------------------------------------------------------------------------------
def set_stroke(c, col, lw_mm):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(lw_mm * mm)
    c.setLineCap(1)
    c.setLineJoin(1)

def line_w(c, x1, y1, x2, y2, color=INK, lw=0.35):
    set_stroke(c, color, lw)
    c.line(x1*mm, y1*mm, x2*mm, y2*mm)

def rect_w(c, x, y, w, h, outline=INK, fill=None, lw=0.5):
    if fill:
        c.setFillColor(HexColor(fill))
    if outline:
        set_stroke(c, outline, lw)
    c.rect(x*mm, y*mm, w*mm, h*mm, stroke=1 if outline else 0, fill=1 if fill else 0)

def rrect_w(c, x, y, w, h, r, outline=INK, fill=None, lw=0.5):
    if fill:
        c.setFillColor(HexColor(fill))
    if outline:
        set_stroke(c, outline, lw)
    c.roundRect(x*mm, y*mm, w*mm, h*mm, r*mm, stroke=1 if outline else 0, fill=1 if fill else 0)

def poly_w(c, pts, outline=INK, fill=None, lw=0.5):
    p = c.beginPath()
    p.moveTo(pts[0][0]*mm, pts[0][1]*mm)
    for px, py in pts[1:]:
        p.lineTo(px*mm, py*mm)
    p.close()
    if fill:
        c.setFillColor(HexColor(fill))
    if outline:
        set_stroke(c, outline, lw)
    c.drawPath(p, stroke=1 if outline else 0, fill=1 if fill else 0)

def circle_w(c, cx, cy, r, outline=INK, fill=None, lw=0.4):
    if fill:
        c.setFillColor(HexColor(fill))
    if outline:
        set_stroke(c, outline, lw)
    c.circle(cx*mm, cy*mm, r*mm, stroke=1 if outline else 0, fill=1 if fill else 0)

def text_w(c, x, y, txt, font=F_SANS, pt=9, color=INK, align='left', valign='mid'):
    c.setFillColor(HexColor(color))
    c.setFont(font, pt)
    # Adjust vertical baseline cleanly
    dy = 0.0
    if valign == 'mid':
        dy = -pt * 0.33
    elif valign == 'top':
        dy = -pt * 0.78
    s = str(txt)
    if align == 'center':
        c.drawCentredString(x*mm, y*mm + dy, s)
    elif align == 'right':
        c.drawRightString(x*mm, y*mm + dy, s)
    else:
        c.drawString(x*mm, y*mm + dy, s)

def draw_img(c, path, x, y, w, h, fit_px=None, darken=0):
    im = Image.open(path)
    if darken > 0:
        im = im.convert('RGB')
        if fit_px:
            im = ImageOps.fit(im, fit_px, Image.Resampling.LANCZOS)
        ov = Image.new('RGBA', im.size, (20, 16, 13, darken))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    elif im.mode == 'RGBA':
        if fit_px:
            im = im.resize(fit_px, Image.Resampling.LANCZOS)
        c.drawImage(ImageReader(im), x*mm, y*mm, width=w*mm, height=h*mm, mask='auto', preserveAspectRatio=False)
        return
    else:
        im = im.convert('RGB')
        if fit_px:
            im = ImageOps.fit(im, fit_px, Image.Resampling.LANCZOS)
    # Encode as high-quality JPEG stream so ReportLab uses /DCTDecode (tiny PDF, high-res photos!)
    buf = io.BytesIO()
    im.save(buf, format='JPEG', quality=78, optimize=True)
    buf.seek(0)
    c.drawImage(ImageReader(buf), x*mm, y*mm, width=w*mm, height=h*mm, preserveAspectRatio=False)

def wrap_text_vec(c, x, y_top, text, font, pt, color, max_w_mm, line_h_mm=6.2):
    words = text.split()
    line = ''
    yy = y_top
    for w in words:
        test = (line + ' ' + w).strip()
        if pdfmetrics.stringWidth(test, font, pt) > max_w_mm * mm:
            text_w(c, x, yy, line, font=font, pt=pt, color=color, valign='top')
            yy -= line_h_mm
            line = w
        else:
            line = test
    if line:
        text_w(c, x, yy, line, font=font, pt=pt, color=color, valign='top')
        yy -= line_h_mm
    return yy

# ------------------------------------------------------------------------------
# EDITORIAL PAGES 1 - 5 (High-Class Bespoke Architectural Dossier)
# ------------------------------------------------------------------------------
# Convert 1754x1240 design coordinates (top-left origin) -> A3 mm (bottom-left origin)
PX2MM = W_MM / 1754.0
def EX(px): return px * PX2MM
def EY(py): return H_MM - py * PX2MM
def EW(pw): return pw * PX2MM

def build_editorial_pages(c):
    # --- PAGE 1: COVER ---
    draw_img(c, os.path.join(IMG_DIR, 'SR-L-hero.webp'), 0, 0, W_MM, H_MM, fit_px=(1920, 1358), darken=178)
    draw_img(c, LOGO_PNG, EX(99), EY(141), EW(54), EW(54), fit_px=(320, 320))
    text_w(c, EX(168), EY(108), 'TEAKLINE JEPARA', F_SERIF, 16, IVORY, valign='mid')
    text_w(c, EX(168), EY(133), 'BESPOKE ARCHITECTURAL FURNITURE & CUSTOM JOINERY', F_SANS_B, 7.5, BRASS_LT, valign='mid')
    text_w(c, EX(1654), EY(115), 'PRIVATE DOSSIER · 2026', F_SANS_B, 7.5, BRASS_LT, align='right', valign='mid')

    text_w(c, EX(100), EY(500), 'Bespoke Teak.', F_SERIF, 44, IVORY, valign='mid')
    text_w(c, EX(100), EY(588), 'Crafted to your', F_SERIF, 44, IVORY, valign='mid')
    text_w(c, EX(605), EY(588), 'architecture.', F_SERIF_I, 44, BRASS_LT, valign='mid')

    text_w(c, EX(100), EY(690), 'Three signature whole-house collections — Sura, Karta, and Nusa — alongside full custom CAD/OEM', F_SANS, 11.5, '#E2DBD0', valign='mid')
    text_w(c, EX(100), EY(724), 'fabrication for private residences, boutique hotels, and interior design studios worldwide.', F_SANS, 11.5, '#E2DBD0', valign='mid')

    line_w(c, EX(100), EY(1076), EX(1654), EY(1076), color='#59493A', lw=0.25)
    text_w(c, EX(100), EY(1118), 'teakline.site   ·   atelier@teakline.site   ·   +62 813 9317 7004', F_SANS, 9.5, IVORY, valign='mid')
    text_w(c, EX(1654), EY(1118), 'Jepara, Central Java, Indonesia', F_SANS, 9.5, BRASS_LT, align='right', valign='mid')
    c.showPage()

    # --- PAGE 2: ATELIER CAPABILITIES (Built beyond the catalogue.) ---
    rect_w(c, 0, 0, W_MM, H_MM, outline=None, fill=PAPER)
    text_w(c, EX(90), EY(62), 'ATELIER CAPABILITIES  ·  BESPOKE & CONTRACT', F_SANS_B, 7.5, BRASS, valign='mid')
    text_w(c, EX(90), EY(114), 'Built beyond', F_SERIF, 33, INK_ED, valign='mid')
    text_w(c, EX(402), EY(114), 'the catalogue.', F_SERIF_I, 33, BRASS, valign='mid')
    draw_img(c, LOGO_PNG, EX(1396), EY(120), EW(32), EW(32), fit_px=(200, 200))
    text_w(c, EX(1440), EY(104), 'TEAKLINE JEPARA  ·  teakline.site', F_SANS_B, 7.5, MUTED, valign='mid')
    line_w(c, EX(90), EY(166), EX(1664), EY(166), color=RULE, lw=0.28)

    text_w(c, EX(90), EY(210), 'OUR SIGNATURES ARE STARTING POINTS, NEVER LIMITS.', F_SANS_B, 7.5, BRASS, valign='mid')
    yy = wrap_text_vec(c, EX(90), EY(236),
        'Every residence and hospitality project carries its own spatial proportions, lighting, and material language. '
        'You may specify directly from our Sura, Karta, or Nusa collections, modify any dimension or timber finish, '
        'or commission entirely original pieces from architectural CAD drawings, 3D models, or reference sketches.',
        F_SANS, 9.6, INK_ED, max_w_mm=EW(660), line_h_mm=6.2)

    line_w(c, EX(90), yy - 3, EX(760), yy - 3, color=RULE, lw=0.25)
    sy = yy - 12
    steps = [
        ('01 · BRIEF & ADAPTATION', 'Share room schedules, floor plans, or reference images. We adapt proportions, seat heights, and joinery to your exact site conditions.'),
        ('02 · SHOP DRAWINGS & SAMPLE', 'Receive full A3 technical CAD shop drawings (views, sections, joinery details) and timber/finish samples for sign-off before cutting.'),
        ('03 · JEPARA CRAFT & EXPORT', 'Kiln-dried Grade-A teak (8–12% MC) crafted by specialist Jepara workshops, QC-inspected, blanket-wrapped, and loaded for export.'),
    ]
    for title, desc in steps:
        text_w(c, EX(90), sy, title, F_SANS_B, 7.5, BRASS, valign='top')
        sy = wrap_text_vec(c, EX(90), sy - 6.0, desc, F_SANS, 9.3, MUTED, max_w_mm=EW(660), line_h_mm=5.6) - 6.5

    line_w(c, EX(90), EY(940), EX(760), EY(940), color=RULE, lw=0.25)
    text_w(c, EX(90), EY(968), 'CUSTOM & OEM FABRICATION SCOPE', F_SANS_B, 7.5, BRASS, valign='mid')
    text_w(c, EX(90), EY(1002), 'Loose Furniture   ·   Architectural Doors & Louvers   ·   Custom Cabinetry', F_SANS, 9.5, INK_ED, valign='mid')
    text_w(c, EX(90), EY(1032), 'Hospitality Casegoods   ·   Private Villa Turnkey   ·   COM Upholstery & Cane', F_SANS, 9.5, MUTED, valign='mid')
    text_w(c, EX(90), EY(1102), 'Direct Atelier Desk:  atelier@teakline.site   ·   WhatsApp +62 813 9317 7004', F_SANS, 8.2, INK_ED, valign='mid')

    mats = [
        ('teak.webp',  'TIMBER',  'Kiln-Dried Grade-A Teak', '8–12% moisture content · matte oil, natural, smoked, or custom stain'),
        ('cane.webp',  'WEAVE',   'Hand-Woven Rattan & Cord', 'Open hexagonal rattan cane and natural Danish paper cord'),
        ('linen.webp', 'TEXTILE', 'Belgian Linen, Bouclé & COM', 'Performance hospitality weaves or client-supplied upholstery (COM)'),
    ]
    rx, ry, rw, rh, rgap = 830, 204, 834, 240, 34
    for i, (mfile, mtag, mtitle, mdesc) in enumerate(mats):
        py = ry + i * (rh + rgap)
        draw_img(c, os.path.join(MAT_DIR, mfile), EX(rx), EY(py + rh), EW(340), EW(rh), fit_px=(1020, 720))
        text_w(c, EX(rx + 368), EY(py + 40), mtag, F_SANS_B, 7.5, BRASS, valign='mid')
        text_w(c, EX(rx + 368), EY(py + 78), mtitle, F_SERIF, 16, INK_ED, valign='mid')
        wrap_text_vec(c, EX(rx + 368), EY(py + 108), mdesc, F_SANS, 9.5, MUTED, max_w_mm=EW(450), line_h_mm=5.8)
        if i < 2:
            line_w(c, EX(rx), EY(py + rh + 17), EX(rx + rw), EY(py + rh + 17), color=RULE, lw=0.25)

    line_w(c, EX(830), EY(1076), EX(1664), EY(1076), color=RULE, lw=0.25)
    text_w(c, EX(830), EY(1106), 'Dossier Index:  Collections pp. 03–05   ·   Technical CAD Shop Drawings pp. 06–17', F_SANS, 8.2, MUTED, valign='mid')
    c.showPage()

    # --- PAGES 3 - 5: COLLECTIONS ---
    cols_data = [
        ('01', 'Sura', 'Architectural Slatted Teak & Bouclé',
         'Solid honey-brown kiln-dried teak with vertical rounded timber slats, cylindrical turned legs, recessed shadow-gap plinths, and cream textured bouclé.',
         'SR-L-hero.webp',
         [('SR-B01', 'King Bed', '215 × 225 × 112', ''), ('SR-B04', 'Six-Drawer Dresser', '150 × 48 × 78', 'CAD pp. 10–13'),
          ('SR-L01', 'Three-Seat Sofa', '230 × 92 × 74', ''), ('SR-L02', 'Lounge Armchair', '82 × 84 × 74', ''),
          ('SR-D01', 'Dining Table', '240 × 100 × 76', ''), ('SR-D02', 'Dining Chair', '52 × 55 × 80', '')]),
        ('02', 'Karta', 'Slim Tapered Teak & Open Rattan Cane',
         'Medium-brown solid teak with slim tapered square legs, chamfered frames, inset panels of open hexagonal rattan cane, and oatmeal Belgian linen.',
         'KT-L-hero.webp',
         [('KT-B01', 'King Bed', '210 × 220 × 110', ''), ('KT-B02', 'Cane Nightstand', '52 × 42 × 54', 'CAD pp. 06–09'),
          ('KT-L01', 'Three-Seat Sofa', '220 × 88 × 76', ''), ('KT-L02', 'Cane Lounge Chair', '74 × 80 × 75', ''),
          ('KT-D01', 'Dining Table', '220 × 98 × 76', ''), ('KT-D02', 'Cane Dining Chair', '49 × 54 × 82', '')]),
        ('03', 'Nusa', 'Low-Profile Bullnose Teak & Woven Cord',
         'Deep earthy solid teak with thick softly rounded bullnose edges, bridle-jointed sled legs, hand-woven Danish cord, and stone-sand canvas.',
         'NS-L-hero.webp',
         [('NS-B01', 'Platform King Bed', '218 × 228 × 104', ''), ('NS-B04', 'Six-Drawer Dresser', '160 × 48 × 76', ''),
          ('NS-L01', 'Low 3-Seat Sofa', '235 × 95 × 70', ''), ('NS-L02', 'Cord Lounge Chair', '78 × 82 × 72', ''),
          ('NS-D01', 'Bullnose Dining Table', '240 × 105 × 76', 'CAD pp. 14–17'), ('NS-D02', 'Cord Dining Chair', '51 × 53 × 79', '')]),
    ]
    for num, name, subtitle, dna, hero_file, pieces in cols_data:
        rect_w(c, 0, 0, W_MM, H_MM, outline=None, fill=PAPER)
        text_w(c, EX(80), EY(60), f'SIGNATURE {num}  ·  BEDROOM  ·  LIVING  ·  DINING  ·  CUSTOMIZABLE', F_SANS_B, 7.5, BRASS, valign='mid')
        text_w(c, EX(80), EY(112), name, F_SERIF, 34, INK_ED, valign='mid')
        draw_img(c, LOGO_PNG, EX(1396), EY(120), EW(32), EW(32), fit_px=(200, 200))
        text_w(c, EX(1440), EY(104), 'TEAKLINE JEPARA  ·  teakline.site', F_SANS_B, 7.5, MUTED, valign='mid')
        line_w(c, EX(80), EY(162), EX(1674), EY(162), color=RULE, lw=0.28)

        draw_img(c, os.path.join(IMG_DIR, hero_file), EX(80), EY(657), EW(620), EW(465), fit_px=(1200, 900))
        text_w(c, EX(80), EY(698), subtitle, F_SERIF, 16, INK_ED, valign='mid')
        wrap_text_vec(c, EX(80), EY(730), dna, F_SANS, 9.5, MUTED, max_w_mm=EW(620), line_h_mm=6.0)

        line_w(c, EX(80), EY(868), EX(700), EY(868), color=RULE, lw=0.25)
        text_w(c, EX(80), EY(898), 'DYNAMIC SPECIFICATION & BESPOKE ADAPTATION', F_SANS_B, 7.5, BRASS, valign='mid')
        wrap_text_vec(c, EX(80), EY(924),
            'Available as single statement pieces, full-room ensembles (15 designs across Bedroom, Living & Dining), '
            'or tailored to your exact project dimensions, wood stain, and COM textiles.',
            F_SANS, 9.5, INK_ED, max_w_mm=EW(620), line_h_mm=5.8)
        line_w(c, EX(80), EY(1048), EX(700), EY(1048), color=RULE, lw=0.25)
        text_w(c, EX(80), EY(1082), 'Bespoke Quotes:  atelier@teakline.site   ·   WhatsApp +62 813 9317 7004', F_SANS, 8.2, INK_ED, valign='mid')

        gx, gy, cw, ch, gap_x, gap_y = 750, 192, 290, 218, 28, 104
        for idx, (code, pname, dims, cad_tag) in enumerate(pieces):
            col, row = idx % 3, idx // 3
            px = gx + col * (cw + gap_x)
            py = gy + row * (ch + gap_y)
            draw_img(c, os.path.join(IMG_DIR, f'{code}.webp'), EX(px), EY(py + ch), EW(cw), EW(ch), fit_px=(640, 480))
            text_w(c, EX(px), EY(py + ch + 22), pname, F_SERIF, 10.5, INK_ED, valign='mid')
            text_w(c, EX(px), EY(py + ch + 48), f'{code}  ·  {dims} cm', F_SANS, 8.0, MUTED, valign='mid')
            if cad_tag:
                text_w(c, EX(px + cw), EY(py + ch + 48), cad_tag, F_SANS_B, 7.2, BRASS, align='right', valign='mid')
            line_w(c, EX(px), EY(py + ch + 70), EX(px + cw), EY(py + ch + 70), color=RULE, lw=0.22)

        text_w(c, EX(750), EY(1100), 'Technical CAD Dossier attached on pages 06 – 17  (KT-B02 · SR-B04 · NS-D01). Custom CAD prepared per brief.', F_SANS, 8.2, MUTED, valign='mid')
        c.showPage()

# ------------------------------------------------------------------------------
# CAD HELPERS (100% True Vector, Exact 420 x 297 mm Coordinates)
# ------------------------------------------------------------------------------
def hatch_rect(c, x, y, w, h, step=2.4):
    d_val = step
    while d_val < w + h:
        x1 = x + max(0.0, d_val - h)
        y1 = y + min(h, d_val)
        x2 = x + min(w, d_val)
        y2 = y + max(0.0, d_val - w)
        line_w(c, x1, y1, x2, y2, color=HATCH, lw=0.18)
        d_val += step

def hdim(c, x1, x2, y_ref, y_dim, label):
    ext = 2.0 if y_dim >= y_ref else -2.0
    line_w(c, x1, y_ref, x1, y_dim + ext, color=RED, lw=0.28)
    line_w(c, x2, y_ref, x2, y_dim + ext, color=RED, lw=0.28)
    line_w(c, x1 - 1.5, y_dim, x2 + 1.5, y_dim, color=RED, lw=0.28)
    for x in (x1, x2):
        line_w(c, x - 1.2, y_dim - 1.2, x + 1.2, y_dim + 1.2, color=RED, lw=0.45)
    ty = y_dim + (2.5 if y_dim >= y_ref else -2.9)
    text_w(c, (x1 + x2)/2.0, ty, label, F_SANS_B, 7.2, RED, align='center', valign='mid')

def vdim(c, y1, y2, x_ref, x_dim, label, side='auto'):
    is_right = (x_dim >= x_ref) if side == 'auto' else (side == 'right')
    ext = 2.0 if is_right else -2.0
    line_w(c, x_ref, y1, x_dim + ext, y1, color=RED, lw=0.28)
    line_w(c, x_ref, y2, x_dim + ext, y2, color=RED, lw=0.28)
    line_w(c, x_dim, y1 - 1.5, x_dim, y2 + 1.5, color=RED, lw=0.28)
    for y in (y1, y2):
        line_w(c, x_dim - 1.2, y - 1.2, x_dim + 1.2, y + 1.2, color=RED, lw=0.45)
    cy = (y1 + y2) / 2.0
    if is_right:
        text_w(c, x_dim + 2.2, cy, label, F_SANS_B, 7.2, RED, align='left', valign='mid')
    else:
        text_w(c, x_dim - 2.2, cy, label, F_SANS_B, 7.2, RED, align='right', valign='mid')

def view_bubble(c, x, y, num, title, sub_txt, line_len=78):
    circle_w(c, x + 4.4, y + 2.6, 4.4, outline=INK, fill='#FFFFFF', lw=0.45)
    text_w(c, x + 4.4, y + 2.6, str(num), F_SANS_B, 9.0, INK, align='center', valign='mid')
    line_w(c, x + 8.8, y + 2.6, x + line_len, y + 2.6, color=INK, lw=0.45)
    text_w(c, x + 10.6, y + 5.2, title, F_SANS_B, 8.8, INK, align='left', valign='mid')
    text_w(c, x + 10.6, y - 0.3, sub_txt, F_SANS, 6.6, MUTED, align='left', valign='mid')

def callout(c, px, py, tx, ty, label, align='right'):
    circle_w(c, px, py, 0.95, outline=BLUE, fill=BLUE, lw=0.2)
    line_w(c, px, py, tx, ty, color=BLUE, lw=0.32)
    if align == 'right':
        line_w(c, tx, ty, tx + 8, ty, color=BLUE, lw=0.32)
        text_w(c, tx + 9.5, ty, label, F_SANS_B, 6.6, BLUE, align='left', valign='mid')
    else:
        line_w(c, tx, ty, tx - 8, ty, color=BLUE, lw=0.32)
        text_w(c, tx - 9.5, ty, label, F_SANS_B, 6.6, BLUE, align='right', valign='mid')

def tag_leader(c, px, py, bx, by, tag_num, side='left'):
    circle_w(c, px, py, 1.1, outline=INK, fill='#FFFFFF', lw=0.35)
    circle_w(c, px, py, 0.45, outline=INK, fill=INK, lw=0.1)
    line_w(c, px, py, bx, by, color=INK, lw=0.32)
    if side == 'left':
        rect_w(c, bx - 8.5, by - 3.6, 8.5, 7.2, outline=INK, fill='#FFFFFF', lw=0.45)
        text_w(c, bx - 4.25, by, str(tag_num), F_SANS_B, 8.0, INK, align='center', valign='mid')
    else:
        rect_w(c, bx, by - 3.6, 8.5, 7.2, outline=INK, fill='#FFFFFF', lw=0.45)
        text_w(c, bx + 4.25, by, str(tag_num), F_SANS_B, 8.0, INK, align='center', valign='mid')

def shade_hex(hex_col, factor):
    h = hex_col.lstrip('#')
    r, g, b = [max(0, min(255, int(int(h[i:i+2], 16) * factor))) for i in (0, 2, 4)]
    return f'#{r:02x}{g:02x}{b:02x}'

def iso_pt(x, y, z, ox, oy, scale):
    return ox + (x - y) * 0.8660254 * scale, oy + ((x + y) * 0.5 + z) * scale

def draw_iso_box(c, x, y, z, dx, dy, dz, ox, oy, scale, base_color, lw=0.35, striped=False):
    p = lambda a, b, d_z: iso_pt(a, b, d_z, ox, oy, scale)
    b00, b10, b11, b01 = p(x, y, z), p(x+dx, y, z), p(x+dx, y+dy, z), p(x, y+dy, z)
    t00, t10, t11, t01 = p(x, y, z+dz), p(x+dx, y, z+dz), p(x+dx, y+dy, z+dz), p(x, y+dy, z+dz)
    poly_w(c, [b00, b01, t01, t00], outline=INK, fill=shade_hex(base_color, 0.72), lw=lw)
    poly_w(c, [b00, b10, t10, t00], outline=INK, fill=shade_hex(base_color, 0.90), lw=lw)
    poly_w(c, [t00, t10, t11, t01], outline=INK, fill=shade_hex(base_color, 1.12), lw=lw)
    if striped:
        n = max(4, min(14, int(dx / 60)))
        for k in range(1, n):
            t = k / float(n)
            pa, pb = p(x + dx*t, y, z), p(x + dx*t, y, z + dz)
            line_w(c, pa[0], pa[1], pb[0], pb[1], color=shade_hex(base_color, 0.55), lw=0.18)
    return {
        'top': p(x + dx*0.5, y + dy*0.5, z + dz),
        'left': p(x, y + dy*0.5, z + dz*0.5),
        'right': p(x + dx*0.5, y, z + dz*0.5),
    }

def start_cad_sheet(c, sku, title, sheet_title, collection, dims_cm, material, finish, scale_txt, sheet_no):
    rect_w(c, 8, 7, 404, 283, outline=INK, fill='#FFFFFF', lw=0.7)
    tx = 352
    line_w(c, tx, 7, tx, 290, color=INK, lw=0.55)
    draw_img(c, LOGO_PNG, 371.5, 265.0, 21.0, 21.0, fit_px=(240, 240))
    text_w(c, tx + 30, 258, 'TEAKLINE JEPARA', F_SANS_B, 11.5, INK, align='center', valign='mid')
    text_w(c, tx + 30, 250.5, 'teakline.site', F_SANS, 7.5, MUTED, align='center', valign='mid')

    rows = [
        (225, 'COLLECTION', collection),
        (201, 'PRODUCT', f'{sku} · {title}'),
        (177, 'DRAWING', sheet_title),
        (153, 'SIZE (W × D × H)', dims_cm),
        (124, 'MATERIALS', material),
        (98,  'FINISH', finish),
        (70,  'SPECIFICATION', 'Teakline Architectural Spec\nAll Dimensions in mm'),
        (46,  'DRAWN BY', 'Muhammad Rizky'),
        (26,  'DATE / CONTACT', '21 DEC 2026\natelier@teakline.site'),
    ]
    for ry, lbl, val in rows:
        line_w(c, tx, ry, 412, ry, color=INK, lw=0.3)
        text_w(c, tx + 3, ry + 18.0, lbl, F_SANS_B, 5.6, MUTED, valign='mid')
        lines = val.split('\n')
        for idx, ln in enumerate(lines):
            pt = 6.8 if len(ln) > 22 else 7.6
            text_w(c, tx + 3, ry + (10.5 if len(lines) > 1 else 8.8) - idx * 5.2, ln, F_SANS_B if pt == 7.6 else F_SANS, pt, INK, valign='mid')

    line_w(c, tx + 30, 7, tx + 30, 26, color=INK, lw=0.3)
    text_w(c, tx + 3, 21.0, 'SCALE', F_SANS_B, 5.6, MUTED, valign='mid')
    text_w(c, tx + 3, 13.0, scale_txt, F_SANS_B, 7.6, INK, valign='mid')
    text_w(c, tx + 33, 21.0, 'SHEET', F_SANS_B, 5.6, MUTED, valign='mid')
    text_w(c, tx + 33, 13.0, sheet_no, F_SANS_B, 7.6, INK, valign='mid')

def draw_material_box(c, x, y, w, rows):
    rh = 7.2
    th = 9.0 + len(rows) * rh
    rect_w(c, x, y, w, th, outline=INK, fill='#FFFFFF', lw=0.45)
    rect_w(c, x, y + th - 9.0, w, 9.0, outline=INK, fill=TBL_HDR, lw=0.35)
    text_w(c, x + 3, y + th - 4.5, 'MATERIAL / FINISH SUMMARY', F_SANS_B, 6.6, RED, valign='mid')
    for i, (k, v) in enumerate(rows):
        ry = y + th - 9.0 - (i + 1) * rh
        if i < len(rows) - 1:
            line_w(c, x, ry, x + w, ry, color=GRID, lw=0.2)
        text_w(c, x + 3, ry + rh/2, k, F_SANS_B, 6.6, RED, valign='mid')
        text_w(c, x + 28, ry + rh/2, v, F_SANS, 6.6, INK, valign='mid')

def draw_schedule_table(c, x, y, w, rows, color_col=None):
    rh = 7.0
    th = 9.0 + len(rows) * rh
    cols = [14, 18, 66, 52, 20]
    rect_w(c, x, y, w, th, outline=INK, fill='#FFFFFF', lw=0.45)
    rect_w(c, x, y + th - 9.0, w, 9.0, outline=INK, fill=TBL_HDR, lw=0.35)
    cx = x
    headers = ['TAG', 'PART', 'COMPONENT NAME', 'L × W × T (mm)', 'QTY', 'MATERIAL & NOTES']
    for idx, h in enumerate(headers):
        text_w(c, cx + 2.2, y + th - 4.5, h, F_SANS_B, 6.6, RED, valign='mid')
        if idx < len(cols):
            cx += cols[idx]
            line_w(c, cx, y, cx, y + th, color=GRID, lw=0.2)
    for r_i, row in enumerate(rows):
        ry = y + th - 9.0 - (r_i + 1) * rh
        if r_i < len(rows) - 1:
            line_w(c, x, ry, x + w, ry, color=GRID, lw=0.2)
        cx = x
        for c_i, val in enumerate(row):
            if c_i == 0 and color_col and r_i < len(color_col):
                rect_w(c, cx + 1.5, ry + 1.5, 4.0, rh - 3.0, outline=INK, fill=color_col[r_i], lw=0.2)
                text_w(c, cx + 9.5, ry + rh/2, str(val), F_SANS_B, 6.6, INK, align='center', valign='mid')
            else:
                text_w(c, cx + 2.2, ry + rh/2, str(val), F_SANS_B if c_i == 2 else F_SANS, 6.6, INK, valign='mid')
            if c_i < len(cols):
                cx += cols[c_i]

def paste_ref_photo(c, x, y, w, h, ref_file, num, caption):
    rect_w(c, x, y, w, h, outline=INK, fill='#FFFFFF', lw=0.45)
    draw_img(c, os.path.join(CAD_DIR, ref_file), x + 0.6, y + 0.6, w - 1.2, h - 1.2, fit_px=(800, 600))
    view_bubble(c, x, y - 10.5, num, 'PRODUCT REFERENCE', caption, line_len=w)

# ------------------------------------------------------------------------------
# CAD SHEETS (12 pages = KT-B02, SR-B04, NS-D01 x 1.1..1.4)
# ------------------------------------------------------------------------------
def build_kt_b02(c):
    s = 0.175
    W, D, H = 520*s, 420*s, 540*s
    top_t, leg_w, leg_bot = 20*s, 38*s, 26*s
    leg_h, shelf_z, shelf_t, case_h = H - top_t, 110*s, 18*s, 175*s
    case_y, drw_h = H - top_t - case_h, 140*s

    # 1.1
    start_cad_sheet(c, 'KT-B02', 'Cane Nightstand', 'Views & Overall Size', 'Karta Collection', '52 × 42 × 54 cm', 'Solid Teak, Rattan Cane', 'Matte Natural Oil', '1:5.7', '1.1')
    fx, fy = 40, 42
    poly_w(c, [[fx, fy+leg_h], [fx+leg_w, fy+leg_h], [fx+leg_bot, fy], [fx+4*s, fy]], fill='#EFEAE1')
    poly_w(c, [[fx+W-leg_w, fy+leg_h], [fx+W, fy+leg_h], [fx+W-4*s, fy], [fx+W-leg_bot, fy]], fill='#EFEAE1')
    rect_w(c, fx, fy + H - top_t, W, top_t, fill='#EFEAE1')
    cx, cw = fx + leg_w, W - 2*leg_w
    rect_w(c, cx, fy + case_y, cw, case_h, fill='#FFFFFF')
    drw_y = fy + H - top_t - drw_h - 8*s
    rect_w(c, cx + 6*s, drw_y, cw - 12*s, drw_h, fill='#FFFFFF', lw=0.35)
    ix0, iy0, iw, ih = cx + 22*s, drw_y + 18*s, cw - 44*s, drw_h - 36*s
    rect_w(c, ix0, iy0, iw, ih, outline=INK, fill='#F6EFE3', lw=0.35)
    for k in range(1, 10): line_w(c, ix0 + iw*k/10, iy0, ix0 + iw*k/10, iy0 + ih, color='#8C7A60', lw=0.18)
    for k in range(1, 4):  line_w(c, ix0, iy0 + ih*k/4, ix0 + iw, iy0 + ih*k/4, color='#8C7A60', lw=0.18)
    circle_w(c, cx + cw*0.5, drw_y + drw_h*0.5, 2.2, outline=INK, fill='#9E6E42', lw=0.35)
    rect_w(c, fx + leg_w - 6*s, fy + shelf_z, W - 2*leg_w + 12*s, shelf_t, fill='#EFEAE1')
    hdim(c, fx, fx + W, fy, fy - 11, '520 OVERALL WIDTH')
    vdim(c, fy, fy + H, fx, fx - 10, '540', 'left')
    vdim(c, fy, fy + shelf_z, fx + W, fx + W + 8, '110 CLEAR', 'right')
    vdim(c, fy + case_y, fy + H - top_t, fx + W, fx + W + 8, '175 CASE', 'right')
    vdim(c, fy + H - top_t, fy + H, fx + W, fx + W + 8, '20 TOP', 'right')
    view_bubble(c, fx, fy - 24, 1, 'FRONT VIEW', 'Full-height posts · Cane drawer + open shelf', 92)

    px, py = 40, 184
    rect_w(c, px, py, W, D, fill='#F8F6F2')
    rect_w(c, px + leg_w, py + leg_w, W - 2*leg_w, D - 2*leg_w, outline='#666666', lw=0.35)
    hdim(c, px, px + W, py + D, py + D + 9, '520 OVERALL WIDTH')
    vdim(c, py, py + D, px, px - 10, '420', 'left')
    view_bubble(c, px, py - 14, 2, 'TOP VIEW', 'Plan projection', 72)

    sx, sy = 172, 42
    poly_w(c, [[sx, sy+leg_h], [sx+leg_w, sy+leg_h], [sx+leg_bot, sy], [sx+4*s, sy]], fill='#EFEAE1')
    poly_w(c, [[sx+D-leg_w, sy+leg_h], [sx+D, sy+leg_h], [sx+D-4*s, sy], [sx+D-leg_bot, sy]], fill='#EFEAE1')
    rect_w(c, sx, sy + H - top_t, D, top_t, fill='#EFEAE1')
    rect_w(c, sx + leg_w, sy + case_y, D - 2*leg_w, case_h, fill='#FFFFFF')
    rect_w(c, sx + leg_w - 6*s, sy + shelf_z, D - 2*leg_w + 12*s, shelf_t, fill='#EFEAE1')
    hdim(c, sx, sx + D, sy, sy - 11, '420 OVERALL DEPTH')
    vdim(c, sy, sy + H, sx + D, sx + D + 8, '540', 'right')
    view_bubble(c, sx, sy - 24, 3, 'SIDE VIEW', 'Tapered full-height corner posts', 78)

    draw_material_box(c, 232, 146, 108, [('TEAK', 'Grade-A Solid Teak (KD 8-12%)'), ('CANE', 'Natural Hand-Woven Rattan'), ('BOX', '15 mm Solid Teak + 6 mm Ply'), ('SLIDE', 'Soft-Close Undermount 300 mm')])
    paste_ref_photo(c, 240, 204, 100, 75, 'KT-B02-ref.png', 4, 'KT-B02 Cane Nightstand')
    c.showPage()

    # 1.2
    start_cad_sheet(c, 'KT-B02', 'Cane Nightstand', 'Sectional Views', 'Karta Collection', '52 × 42 × 54 cm', 'Solid Teak, Rattan Cane', 'Matte Natural Oil', '1:5.7', '1.2')
    fsx, fsy = 40, 168
    poly_w(c, [[fsx, fsy+leg_h], [fsx+leg_w, fsy+leg_h], [fsx+leg_bot, fsy], [fsx+4*s, fsy]], fill='#EFEAE1')
    poly_w(c, [[fsx+W-leg_w, fsy+leg_h], [fsx+W, fsy+leg_h], [fsx+W-4*s, fsy], [fsx+W-leg_bot, fsy]], fill='#EFEAE1')
    rect_w(c, fsx, fsy + H - top_t, W, top_t, fill='#FFFFFF'); hatch_rect(c, fsx, fsy + H - top_t, W, top_t, 2.0)
    rect_w(c, fsx + leg_w, fsy + case_y, 18*s, case_h, fill='#FFFFFF'); hatch_rect(c, fsx + leg_w, fsy + case_y, 18*s, case_h, 2.0)
    rect_w(c, fsx + W - leg_w - 18*s, fsy + case_y, 18*s, case_h, fill='#FFFFFF'); hatch_rect(c, fsx + W - leg_w - 18*s, fsy + case_y, 18*s, case_h, 2.0)
    rect_w(c, fsx + leg_w + 18*s, fsy + case_y, W - 2*leg_w - 36*s, 18*s, fill='#EAE4D9')
    rect_w(c, fsx + leg_w - 4*s, fsy + shelf_z, W - 2*leg_w + 8*s, shelf_t, fill='#EAE4D9')
    bx0, by0, bw0, bh0 = fsx + leg_w + 30*s, fsy + H - top_t - 130*s, W - 2*leg_w - 60*s, 110*s
    rect_w(c, bx0, by0, 15*s, bh0, fill='#E6D2B5')
    rect_w(c, bx0 + bw0 - 15*s, by0, 15*s, bh0, fill='#E6D2B5')
    rect_w(c, bx0, by0 + 10*s, bw0, 6*s, fill='#C7B8A1')
    rect_w(c, fsx + leg_w + 18*s, by0 - 4*s, 12*s, 12*s, outline=BLUE, fill=BLUE, lw=0.2)
    rect_w(c, fsx + W - leg_w - 30*s, by0 - 4*s, 12*s, 12*s, outline=BLUE, fill=BLUE, lw=0.2)
    hdim(c, fsx + leg_w + 18*s, fsx + W - leg_w - 18*s, fsy + H, fsy + H + 9, '408 OPENING')
    vdim(c, by0, by0 + bh0, fsx, fsx - 9, '110 BOX', 'left')
    callout(c, bx0 + 7*s, by0 + 55*s, fsx + W + 6, fsy + H - 14, '15MM SOLID TEAK BOX', 'right')
    callout(c, fsx + W - leg_w - 24*s, by0, fsx + W + 6, fsy + H - 28, '901 SOFT-CLOSE SLIDE', 'right')
    view_bubble(c, fsx, fsy - 14, 4, "FRONT SECT'L VIEW", 'Full-height posts, drawer bay & lower shelf', 92)

    ssx, ssy = 216, 168
    poly_w(c, [[ssx, ssy+leg_h], [ssx+leg_w, ssy+leg_h], [ssx+leg_bot, ssy], [ssx+4*s, ssy]], fill='#EFEAE1')
    poly_w(c, [[ssx+D-leg_w, ssy+leg_h], [ssx+D, ssy+leg_h], [ssx+D-4*s, ssy], [ssx+D-leg_bot, ssy]], fill='#EFEAE1')
    rect_w(c, ssx, ssy + H - top_t, D, top_t, fill='#FFFFFF'); hatch_rect(c, ssx, ssy + H - top_t, D, top_t, 2.0)
    rect_w(c, ssx + leg_w, ssy + case_y, D - 2*leg_w, 18*s, fill='#EAE4D9')
    rect_w(c, ssx + leg_w - 4*s, ssy + shelf_z, D - 2*leg_w + 8*s, shelf_t, fill='#EAE4D9')
    rect_w(c, ssx + D - leg_w - 9*s, ssy + case_y + 18*s, 9*s, case_h - 18*s, fill='#D8CEBE')
    rect_w(c, ssx + 20*s, ssy + H - top_t - drw_h - 8*s, 20*s, drw_h, fill='#C99A63')
    rect_w(c, ssx + 40*s, ssy + H - top_t - 126*s, 300*s, 110*s, fill='#EFE5D4')
    rect_w(c, ssx + 40*s, ssy + H - top_t - 132*s, 300*s, 6*s, outline=BLUE, fill=BLUE, lw=0.2)
    hdim(c, ssx + 40*s, ssx + D - leg_w - 9*s, ssy + H, ssy + H + 9, '333 CLEAR DEPTH')
    hdim(c, ssx + 40*s, ssx + 40*s + 300*s, ssy + case_y, ssy + case_y - 9, '300 BOX = SLIDE')
    view_bubble(c, ssx, ssy - 14, 5, "SIDE SECT'L VIEW-A", '300 mm slide track & lower shelf', 88)

    tsx, tsy = 40, 40
    rect_w(c, tsx + 20*s, tsy + 20*s, 18*s, D - 40*s, fill='#D9CBB6')
    rect_w(c, tsx + W - 38*s, tsy + 20*s, 18*s, D - 40*s, fill='#D9CBB6')
    rect_w(c, tsx + 38*s, tsy + D - 30*s, W - 76*s, 9*s, fill='#C7B8A1')
    rect_w(c, tsx + 51*s, tsy + 42*s, W - 102*s, 300*s, fill='#EFE5D4')
    rect_w(c, tsx + 20*s, tsy + 20*s, W - 40*s, 22*s, fill='#C99A63')
    hdim(c, tsx + 38*s, tsx + W - 38*s, tsy + D, tsy + D + 9, '444 INNER WIDTH')
    vdim(c, tsy + 42*s, tsy + 42*s + 300*s, tsx, tsx - 9, '300 BOX', 'left')
    view_bubble(c, tsx, tsy - 14, 6, "TOP SECT'L VIEW-C", 'Horizontal cut through drawer', 84)

    rect_w(c, 198, 46, 134, 48, outline=INK, fill=TBL_HDR, lw=0.4)
    text_w(c, 206, 84, 'HOW TO READ SECTIONS:', F_SANS_B, 7.6, INK)
    text_w(c, 206, 74, '• Hatched = cut through solid teak / panel', F_SANS, 6.8, INK_SUB)
    text_w(c, 206, 65, '• Blue bar = concealed soft-close slide (300 mm)', F_SANS, 6.8, BLUE)
    text_w(c, 206, 56, '• Back panel (9 mm) floats inside 5 mm groove', F_SANS, 6.8, INK_SUB)
    c.showPage()

    # 1.3
    start_cad_sheet(c, 'KT-B02', 'Cane Nightstand', 'Blow-Up Joinery Details', 'Karta Collection', '52 × 42 × 54 cm', 'Solid Teak, Rattan Cane', 'Matte Natural Oil', '1:2', '1.3')
    dx, dy, ds = 38, 160, 0.32
    d_dep = 320*ds
    rect_w(c, dx - 6, dy + 158*ds, 370*ds, 24*ds, fill='#F3EDE2'); hatch_rect(c, dx - 6, dy + 158*ds, 370*ds, 24*ds, 2.2)
    rect_w(c, dx, dy, 22*ds, 150*ds, fill='#D4B483'); hatch_rect(c, dx, dy, 22*ds, 150*ds, 2.0)
    rect_w(c, dx + 22*ds, dy + 6*ds, d_dep - 22*ds, 115*ds, fill='#EFE5D4')
    rect_w(c, dx + 22*ds, dy + 16*ds, d_dep - 34*ds, 6*ds, fill='#C7B8A1')
    rect_w(c, dx + d_dep - 15*ds, dy + 6*ds, 15*ds, 115*ds, fill='#E6D2B5')
    rect_w(c, dx + 25*ds, dy, d_dep - 30*ds, 6*ds, outline=BLUE, fill=BLUE, lw=0.2)
    hdim(c, dx, dx + d_dep, dy + 182*ds, dy + 182*ds + 9, '300 mm DRAWER BOX')
    vdim(c, dy, dy + 150*ds, dx, dx - 9, '140', 'left')
    callout(c, dx + 11*ds, dy + 110*ds, dx + 28*ds, dy + 182*ds + 24, 'SOLID TEAK + WOVEN CANE', 'right')
    callout(c, dx + 180*ds, dy + 80*ds, dx + d_dep + 6, dy + 32, '15MM SOLID TEAK BOX + 6MM BASE', 'right')
    callout(c, dx + 180*ds, dy + 3*ds, dx + d_dep + 6, dy + 6, 'HIDDEN SOFT-CLOSE TRACK', 'right')
    view_bubble(c, dx, dy - 18, 7, 'DETAIL-A: DRAWER & SLIDE', 'Scale 1:2 cross-section', 90)

    bx, by = 38, 42
    rect_w(c, bx, by, 16, 68, fill='#F3EDE2'); hatch_rect(c, bx, by, 16, 68, 2.2)
    rect_w(c, bx + 11, by + 48, 86, 8, fill='#D8CEBE')
    rect_w(c, bx + 16, by + 20, 32, 20, fill='#C99A63'); hatch_rect(c, bx + 16, by + 20, 32, 20, 2.2)
    callout(c, bx + 65, by + 52, bx + 106, by + 58, '9MM BACK PANEL IN 5MM GROOVE', 'right')
    callout(c, bx + 38, by + 30, bx + 106, by + 30, '40×25 BACK FRAME + SCREW 4×30', 'right')
    view_bubble(c, bx, by - 14, 8, 'DETAIL-B: BACK PANEL GROOVE', 'Scale 1:2 cross-section', 90)

    paste_ref_photo(c, 240, 196, 100, 75, 'KT-B02-ref.png', 9, 'KT-B02 Cane Nightstand')
    rect_w(c, 224, 96, 116, 48, outline=INK, fill=TBL_HDR, lw=0.4)
    text_w(c, 232, 134, 'KEY PROJECT BENEFITS:', F_SANS_B, 7.6, INK)
    text_w(c, 232, 124, '• Silent soft-close drawer (hotel comfort)', F_SANS, 6.8, INK_SUB)
    text_w(c, 232, 115, '• Natural rattan cane locked in groove', F_SANS, 6.8, INK_SUB)
    text_w(c, 232, 106, '• Kiln-dried 8–12% teak resists cracking', F_SANS, 6.8, INK_SUB)
    c.showPage()

    # 1.4
    start_cad_sheet(c, 'KT-B02', 'Cane Nightstand', 'Keynote & Exploded View', 'Karta Collection', '52 × 42 × 54 cm', 'Solid Teak, Rattan Cane', 'Matte Natural Oil', 'NTS', '1.4')
    colors = ['#C99A63', '#8F623A', '#E3D4B8', '#8BA082', '#6D89A8', '#D9BF96', '#5C4332', '#1D4ED8']
    draw_schedule_table(c, 20, 214, 322, [
        ['1', '601', 'TOP PANEL', '520 × 420 × 20', '1', 'Solid Teak Grade-A, Matte Oil'],
        ['2', '301', 'UPPER CASE SIDE', '175 × 344 × 18', '2', 'Solid Teak / Veneered Panel'],
        ['3', '302', 'UPPER BACK PANEL', '444 × 157 × 9', '1', '9 mm Teak Ply in 5 mm Groove'],
        ['4', '306', 'LOWER OPEN SHELF', '444 × 344 × 18', '1', '110 mm Above Floor Clearance'],
        ['5', '401', 'CANE DRAWER FRONT', '432 × 140 × 20', '1', 'Solid Teak + Woven Cane + Knob'],
        ['6', '402', 'DRAWER BOX', '404 × 300 × 115', '1 SET', '15 mm Solid Teak + 6 mm Base'],
        ['7', '101', 'FULL-HEIGHT LEG POST', '520 × 38 × 38', '4', 'Tapered 38→26 mm, Floor to Top'],
        ['8', '901', 'DRAWER SLIDE', '300 mm', '1 SET', 'Concealed Soft-Close Track'],
    ], color_col=colors)
    ox, oy, sc = 178, 46, 0.140
    draw_iso_box(c, 468, 368, 0, 38, 38, 520, ox, oy, sc, colors[6])
    p3 = draw_iso_box(c, 38, 480, 315, 444, 14, 195, ox, oy, sc, colors[2])
    draw_iso_box(c, 558, 38, 315, 20, 340, 195, ox, oy, sc, colors[1])
    draw_iso_box(c, 38, 38, 305, 444, 340, 18, ox, oy, sc, colors[3])
    p4 = draw_iso_box(c, 38, 38, 95, 444, 340, 20, ox, oy, sc, colors[3])
    draw_iso_box(c, 38, 368, 0, 38, 38, 520, ox, oy, sc, colors[6])
    p1 = draw_iso_box(c, 0, 0, 590, 520, 420, 26, ox, oy, sc, colors[0])
    p2 = draw_iso_box(c, -70, 38, 315, 20, 340, 195, ox, oy, sc, colors[1])
    draw_iso_box(c, 468, 12, 0, 38, 38, 520, ox, oy, sc, colors[6])
    p7 = draw_iso_box(c, 12, 12, 0, 38, 38, 520, ox, oy, sc, colors[6])
    p6 = draw_iso_box(c, 58, -220, 338, 404, 280, 130, ox, oy, sc, colors[5])
    p5 = draw_iso_box(c, 42, -335, 332, 436, 22, 152, ox, oy, sc, colors[4])
    cp = lambda a, b, z0: iso_pt(a, b, z0, ox, oy, sc)
    c_x1, c_x2, c_z1, c_z2 = 72, 448, 356, 460
    poly_w(c, [cp(c_x1, -336, c_z1), cp(c_x2, -336, c_z1), cp(c_x2, -336, c_z2), cp(c_x1, -336, c_z2)], outline=INK, fill='#E6CFA0', lw=0.2)
    for k in range(1, 10):
        xx = c_x1 + (c_x2 - c_x1)*k/10.0
        pa, pb = cp(xx, -336, c_z1), cp(xx, -336, c_z2)
        line_w(c, pa[0], pa[1], pb[0], pb[1], color='#8B6F47', lw=0.18)
    for k in range(1, 4):
        zz = c_z1 + (c_z2 - c_z1)*k/4.0
        pa, pb = cp(c_x1, -336, zz), cp(c_x2, -336, zz)
        line_w(c, pa[0], pa[1], pb[0], pb[1], color='#8B6F47', lw=0.18)
    kx, ky = cp(260, -342, 408)
    circle_w(c, kx, ky, 2.3, outline=INK, fill='#9E6E42', lw=0.35)

    tag_leader(c, p1['top'][0], p1['top'][1], 292, 186, 1, 'right')
    tag_leader(c, p3['left'][0], p3['left'][1], 56, 178, 3, 'left')
    tag_leader(c, p2['left'][0], p2['left'][1], 56, 134, 2, 'left')
    tag_leader(c, p4['left'][0], p4['left'][1], 56, 92, 4, 'left')
    tag_leader(c, p7['left'][0], p7['left'][1], 56, 52, 7, 'left')
    tag_leader(c, p6['right'][0], p6['right'][1], 292, 128, 6, 'right')
    tag_leader(c, p5['right'][0], p5['right'][1], 292, 82, 5, 'right')
    view_bubble(c, 20, 22, 10, 'EXPLODED VIEW — 3D COLOR-CODED PARTS', 'Block colors & numbers match Keynote table above', 120)
    c.showPage()

def build_sr_b04(c):
    s = 0.118
    W, D, H = 1500*s, 480*s, 780*s
    top_t, bot_t, plinth_h, gap = 22*s, 22*s, 56*s, 22*s
    case_h = H - plinth_h
    col_w = (W - 3*gap)/2.0
    row_h = 212*s

    # 2.1
    start_cad_sheet(c, 'SR-B04', 'Six-Drawer Dresser', 'Views & Overall Size', 'Sura Collection', '150 × 48 × 78 cm', 'Solid Honey Teak', 'Matte Natural Oil', '1:8.5', '1.1')
    fx, fy = 36, 46
    rect_w(c, fx + 45*s, fy, W - 90*s, plinth_h, fill='#EFEAE1')
    rect_w(c, fx, fy + plinth_h, W, case_h, fill='#FFFFFF')
    rect_w(c, fx, fy + H - top_t, W, top_t, fill='#EFEAE1')
    rect_w(c, fx, fy + plinth_h, W, bot_t, fill='#EFEAE1')
    for col in range(2):
        dx = fx + gap + col*(col_w + gap)
        for r in range(3):
            dy = fy + plinth_h + bot_t + r*(row_h + gap)
            rect_w(c, dx, dy, col_w, row_h, fill='#F8F3EC', lw=0.35)
            for k in range(1, 16): line_w(c, dx + col_w*k/16.0, dy + 2*s, dx + col_w*k/16.0, dy + row_h - 2*s, color='#8C7A60', lw=0.16)
    hdim(c, fx + gap, fx + gap + col_w, fy, fy - 8, '717 DRAWER')
    hdim(c, fx + 2*gap + col_w, fx + W - gap, fy, fy - 8, '717 DRAWER')
    hdim(c, fx, fx + W, fy, fy - 17, '1500 OVERALL WIDTH')
    vdim(c, fy, fy + H, fx, fx - 9, '780', 'left')
    vdim(c, fy, fy + plinth_h, fx + W, fx + W + 7, '56 PLINTH', 'right')
    vdim(c, fy + plinth_h + bot_t, fy + plinth_h + bot_t + row_h, fx + W, fx + W + 7, '212 FRONT', 'right')
    vdim(c, fy + H - top_t, fy + H, fx + W, fx + W + 7, '22 TOP', 'right')
    view_bubble(c, fx, fy - 29, 1, 'FRONT VIEW', 'Photo-matched proportions · 6 slatted drawers', 92)

    px, py = 36, 188
    rect_w(c, px, py, W, D, fill='#F8F6F2')
    rect_w(c, px + 45*s, py + 45*s, W - 90*s, D - 90*s, outline='#666666', lw=0.35)
    hdim(c, px, px + W, py + D, py + D + 9, '1500 OVERALL WIDTH')
    vdim(c, py, py + D, px, px - 9, '480', 'left')
    view_bubble(c, px, py - 14, 2, 'TOP VIEW', 'Plan projection', 72)

    sx, sy = 258, 46
    rect_w(c, sx + 45*s, sy, D - 90*s, plinth_h, fill='#EFEAE1')
    rect_w(c, sx, sy + plinth_h, D, case_h, fill='#FFFFFF')
    rect_w(c, sx, sy + H - top_t, D, top_t, fill='#EFEAE1')
    hdim(c, sx, sx + D, sy, sy - 17, '480 DEPTH')
    vdim(c, sy, sy + H, sx + D, sx + D + 7, '780', 'right')
    view_bubble(c, sx, sy - 29, 3, 'SIDE VIEW', 'Recessed shadow base', 72)

    draw_material_box(c, 232, 150, 108, [('TEAK', '22 mm Solid Honey Teak'), ('SLATS', '14 mm Vertical Teak Slats'), ('BOXES', '15 mm Solid Teak + 6 mm Ply'), ('SLIDES', '6× Soft-Close 400 mm (35 kg)')])
    paste_ref_photo(c, 240, 200, 100, 75, 'SR-B04-ref.png', 4, 'SR-B04 Six-Drawer Dresser')
    c.showPage()

    # 2.2
    start_cad_sheet(c, 'SR-B04', 'Six-Drawer Dresser', 'Sectional Views', 'Sura Collection', '150 × 48 × 78 cm', 'Solid Honey Teak', 'Matte Natural Oil', '1:8.5', '1.2')
    fsx, fsy = 38, 174
    rect_w(c, fsx, fsy + H - top_t, W, top_t, fill='#FFFFFF'); hatch_rect(c, fsx, fsy + H - top_t, W, top_t, 2.0)
    rect_w(c, fsx, fsy + plinth_h, 22*s, case_h - top_t, fill='#D9CBB6')
    rect_w(c, fsx + W - 22*s, fsy + plinth_h, 22*s, case_h - top_t, fill='#D9CBB6')
    rect_w(c, fsx + W/2 - 10*s, fsy + plinth_h + bot_t, 20*s, case_h - top_t - bot_t, fill='#B5A9C4')
    rect_w(c, fsx + 22*s, fsy + plinth_h, W - 44*s, bot_t, fill='#EAE4D9')
    for col in range(2):
        bx0 = fsx + 34*s + col*(W/2 - 10*s)
        for r in range(3):
            by0 = fsy + plinth_h + bot_t + 12*s + r*(row_h + gap)
            rect_w(c, bx0, by0, col_w - 30*s, 178*s, fill='#EFE5D4', lw=0.35)
            rect_w(c, bx0 - 12*s, by0 - 4*s, 12*s, 12*s, outline=BLUE, fill=BLUE, lw=0.2)
    hdim(c, fsx + 22*s, fsx + W/2 - 10*s, fsy + H, fsy + H + 9, '718 BAY')
    hdim(c, fsx + W/2 + 10*s, fsx + W - 22*s, fsy + H, fsy + H + 9, '718 BAY')
    vdim(c, fsy + plinth_h + bot_t + 12*s, fsy + plinth_h + bot_t + 12*s + 178*s, fsx, fsx - 9, '178 BOX', 'left')
    view_bubble(c, fsx, fsy - 14, 4, "FRONT SECT'L VIEW", 'Dual bay + center structural divider', 88)

    ssx, ssy = 250, 174
    rect_w(c, ssx, ssy + H - top_t, D, top_t, fill='#FFFFFF'); hatch_rect(c, ssx, ssy + H - top_t, D, top_t, 2.0)
    rect_w(c, ssx, ssy + plinth_h, D, bot_t, fill='#EAE4D9')
    rect_w(c, ssx + D - 22*s, ssy + plinth_h + bot_t, 9*s, case_h - top_t - bot_t, fill='#D8CEBE')
    for r in range(3):
        ry = ssy + plinth_h + bot_t + 12*s + r*(row_h + gap)
        rect_w(c, ssx + 30*s, ry, 400*s, 178*s, fill='#EFE5D4', lw=0.35)
        rect_w(c, ssx + 30*s, ry - 5*s, 400*s, 5*s, outline=BLUE, fill=BLUE, lw=0.2)
    hdim(c, ssx + 30*s, ssx + 430*s, ssy + H, ssy + H + 9, '400 BOX = SLIDE')
    view_bubble(c, ssx, ssy - 14, 5, "SIDE SECT'L VIEW-A", '400 mm slide stack', 82)

    tsx, tsy = 38, 42
    rect_w(c, tsx, tsy, 22*s, D, fill='#D9CBB6')
    rect_w(c, tsx + W - 22*s, tsy, 22*s, D, fill='#D9CBB6')
    rect_w(c, tsx + W/2 - 10*s, tsy + 30*s, 20*s, D - 40*s, fill='#B5A9C4')
    for col in range(2):
        bx0 = tsx + 34*s + col*(W/2 - 10*s)
        rect_w(c, bx0, tsy + 32*s, col_w - 30*s, 400*s, fill='#EFE5D4', lw=0.35)
    hdim(c, tsx + 22*s, tsx + W/2 - 10*s, tsy + D, tsy + D + 9, '718 BAY')
    vdim(c, tsy + 32*s, tsy + 32*s + 400*s, tsx, tsx - 9, '400', 'left')
    view_bubble(c, tsx, tsy - 14, 6, "TOP SECT'L VIEW-C", 'Horizontal cut through drawers', 88)
    c.showPage()

    # 2.3
    start_cad_sheet(c, 'SR-B04', 'Six-Drawer Dresser', 'Blow-Up Joinery Details', 'Sura Collection', '150 × 48 × 78 cm', 'Solid Honey Teak', 'Matte Natural Oil', '1:2 / 1:1', '1.3')
    dx, dy, ds = 36, 134, 0.175
    dW, dH, pl_h, bt, tt = 480*ds, 780*ds, 56*ds, 22*ds, 22*ds
    back_x = dx + dW - 22*ds
    rect_w(c, dx + 45*ds, dy, dW - 75*ds, pl_h, fill='#5C4332', lw=0.5)
    rect_w(c, dx + 45*ds, dy, 22*ds, pl_h, fill='#7A5A43', lw=0.35)
    rect_w(c, dx + dW - 52*ds, dy, 22*ds, pl_h, fill='#7A5A43', lw=0.35)
    rect_w(c, dx, dy + pl_h, dW, bt, fill='#EFEAE1', lw=0.5); hatch_rect(c, dx, dy + pl_h, dW, bt, 2.0)
    rect_w(c, dx, dy + dH - tt, dW, tt, fill='#EFEAE1', lw=0.5); hatch_rect(c, dx, dy + dH - tt, dW, tt, 2.0)
    rect_w(c, back_x, dy + pl_h + bt - 6*ds, 9*ds, dH - pl_h - bt - tt + 12*ds, fill='#D8CEBE', lw=0.35)
    rect_w(c, back_x - 25*ds, dy + pl_h + bt, 25*ds, 38*ds, fill='#A68455', lw=0.35)
    rect_w(c, back_x - 25*ds, dy + dH - tt - 38*ds, 25*ds, 38*ds, fill='#A68455', lw=0.35)
    for r in range(3):
        ry = dy + pl_h + bt + r*234*ds
        rect_w(c, dx, ry, 14*ds, 212*ds, fill='#C99A63', lw=0.35)
        rect_w(c, dx + 14*ds, ry, 16*ds, 212*ds, fill='#E6D2B5', lw=0.35)
        bx0, bw0, bh0 = dx + 30*ds, 400*ds, 178*ds
        by0 = ry + 12*ds
        rect_w(c, bx0, by0, bw0, bh0, fill='#EFE5D4', lw=0.35)
        rect_w(c, bx0, by0, 15*ds, bh0, fill='#D9BF96', lw=0.35)
        rect_w(c, bx0 + bw0 - 15*ds, by0, 15*ds, bh0, fill='#D9BF96', lw=0.35)
        rect_w(c, bx0 + 8*ds, by0 + 12*ds, bw0 - 16*ds, 6*ds, fill='#A68455', lw=0.2)
        rect_w(c, bx0, by0 - 8*ds, bw0, 8*ds, outline=BLUE, fill=BLUE, lw=0.2)
    hdim(c, dx, dx + dW, dy + dH, dy + dH + 8, '480 mm DEPTH')
    vdim(c, dy, dy + dH, dx, dx - 9, '780', 'left')
    vdim(c, dy, dy + pl_h, dx + dW, dx + dW + 7, '56', 'right')
    callout(c, dx + 7*ds, dy + pl_h + bt + 575*ds, dx + dW + 20, dy + dH - 12, '14MM SLATS + 16MM CORE (30MM FRONT)', 'right')
    callout(c, back_x + 4*ds, dy + dH - 42, dx + dW + 20, dy + dH - 28, '9MM BACK PANEL + 40×25 FRAME', 'right')
    callout(c, dx + 230*ds, dy + pl_h + bt + 300*ds, dx + dW + 20, dy + dH - 54, '15MM SOLID TEAK BOX + 6MM BASE', 'right')
    callout(c, dx + 230*ds, dy + pl_h + bt + 14*ds, dx + dW + 20, dy + dH - 72, '3× PAIR SOFT-CLOSE SLIDES (400MM)', 'right')
    callout(c, dx + 140*ds, dy + pl_h*0.5, dx + dW + 20, dy - 2, '56MM RECESSED SHADOW PLINTH', 'right')
    view_bubble(c, dx, dy - 16, 7, 'DETAIL-A: ENCLOSED 3-DRAWER SECTION', 'Scale 1:2 · Photo-matched 56 mm plinth', 112)

    sx0, sy0 = 36, 36
    rect_w(c, sx0, sy0, 128, 22, fill='#E6D2B5', lw=0.5); hatch_rect(c, sx0, sy0, 128, 22, 3.0)
    for i in range(8):
        cx_s = sx0 + 8 + i*16
        arc_s = [[cx_s + 8*math.cos(math.radians(a)), sy0 + 22 + 12*math.sin(math.radians(a))] for a in range(0, 181, 6)]
        poly_w(c, [[cx_s - 8, sy0 + 22]] + arc_s + [[cx_s + 8, sy0 + 22]], outline=INK, fill='#C99A63', lw=0.35)
    vdim(c, sy0, sy0 + 34, sx0, sx0 - 9, '30 mm', 'left')
    callout(c, sx0 + 56, sy0 + 33, sx0 + 136, sy0 + 32, 'ROUNDED SOLID TEAK SLATS (14MM)', 'right')
    callout(c, sx0 + 100, sy0 + 11, sx0 + 136, sy0 + 12, '16MM SOLID TEAK CORE BOARD', 'right')
    view_bubble(c, sx0, sy0 - 15, 8, 'DETAIL-B: SLAT FRONT PROFILE (PLAN)', 'Scale 1:1 · Glued & pinned rounded slats', 108)

    paste_ref_photo(c, 240, 196, 100, 75, 'SR-B04-ref.png', 9, 'SR-B04 Six-Drawer Dresser')
    rect_w(c, 224, 112, 116, 48, outline=INK, fill=TBL_HDR, lw=0.4)
    text_w(c, 232, 150, 'BUILT FOR HEAVY DAILY USE:', F_SANS_B, 7.6, INK)
    text_w(c, 232, 140, '• Each drawer rated to 35 kg smooth glide', F_SANS, 6.8, INK_SUB)
    text_w(c, 232, 131, '• Solid teak slats glued & pinned', F_SANS, 6.8, INK_SUB)
    text_w(c, 232, 122, '• Finger-pull gap (no handles to break)', F_SANS, 6.8, INK_SUB)
    c.showPage()

    # 2.4
    start_cad_sheet(c, 'SR-B04', 'Six-Drawer Dresser', 'Keynote & Exploded View', 'Sura Collection', '150 × 48 × 78 cm', 'Solid Honey Teak', 'Matte Natural Oil', 'NTS', '1.4')
    colors = ['#C99A63', '#8F623A', '#8A7E9E', '#E3D4B8', '#6D89A8', '#D9BF96', '#5C4332', '#1D4ED8']
    draw_schedule_table(c, 20, 214, 322, [
        ['1', '601', 'TOP PANEL', '1500 × 480 × 22', '1', 'Solid Honey Teak, Matte Oil'],
        ['2', '301', 'SIDE PANEL', '702 × 480 × 22', '2', 'Solid Teak / Veneered Panel'],
        ['3', '307', 'CENTER DIVIDER', '680 × 450 × 20', '1', '2-Bay Structural Divider'],
        ['4', '302', 'BACK PANEL', '1456 × 680 × 9', '1', '9 mm Teak Ply in Groove'],
        ['5', '401', 'SLATTED DRAWER FRONT', '717 × 212 × 30', '6', '14 mm Slats on 16 mm Core'],
        ['6', '402', 'DRAWER BOX', '653 × 400 × 178', '6', '15 mm Solid Teak + 6 mm Base'],
        ['7', '105', 'RECESSED PLINTH', '1410 × 405 × 56', '1', 'Low 56 mm Shadow-Gap Base'],
        ['8', '901', 'DRAWER SLIDE', '400 mm', '6 SET', 'Concealed Soft-Close Track'],
    ], color_col=colors)
    ox, oy, sc = 178, 54, 0.068
    p7 = draw_iso_box(c, 45, 45, -35, 1410, 405, 56, ox, oy, sc, colors[6])
    draw_iso_box(c, 20, 0, 56, 1460, 480, 22, ox, oy, sc, '#8BA082')
    p4 = draw_iso_box(c, 25, 595, 86, 1450, 18, 680, ox, oy, sc, colors[3])
    draw_iso_box(c, 1555, 0, 86, 24, 480, 702, ox, oy, sc, colors[1])
    p3 = draw_iso_box(c, 740, 0, 86, 24, 450, 680, ox, oy, sc, colors[2])
    p2 = draw_iso_box(c, -75, 0, 86, 24, 480, 702, ox, oy, sc, colors[1])
    p1 = draw_iso_box(c, 0, 0, 900, 1500, 480, 26, ox, oy, sc, colors[0])
    p6, p5 = None, None
    for row_i, z_row in enumerate([105, 340, 575]):
        draw_iso_box(c, 780, -330 - row_i*10, z_row, 653, 390, 178, ox, oy, sc, colors[5])
        p6 = draw_iso_box(c, 30, -330 - row_i*10, z_row, 653, 390, 178, ox, oy, sc, colors[5])
        draw_iso_box(c, 770, -490 - row_i*10, z_row - 10, 717, 30, 212, ox, oy, sc, colors[4], striped=True)
        p5 = draw_iso_box(c, 18, -490 - row_i*10, z_row - 10, 717, 30, 212, ox, oy, sc, colors[4], striped=True)
    tag_leader(c, p1['top'][0], p1['top'][1], 292, 186, 1, 'right')
    tag_leader(c, p4['left'][0], p4['left'][1], 56, 178, 4, 'left')
    tag_leader(c, p3['top'][0], p3['top'][1], 195, 194, 3, 'left')
    tag_leader(c, p2['left'][0], p2['left'][1], 56, 134, 2, 'left')
    tag_leader(c, p7['left'][0], p7['left'][1], 56, 60, 7, 'left')
    tag_leader(c, p6['right'][0], p6['right'][1], 292, 126, 6, 'right')
    tag_leader(c, p5['right'][0], p5['right'][1], 292, 74, 5, 'right')
    view_bubble(c, 20, 22, 9, 'EXPLODED VIEW — 3D COLOR-CODED PARTS', 'Block colors & numbers match Keynote table above', 120)
    c.showPage()

def build_ns_d01(c):
    s = 1.0 / 13.5
    W, D, H = 2400*s, 1050*s, 760*s
    top_t, inset, leg_t = 48*s, 320*s, 70*s
    leg_h, r_top, r_bn = H - top_t, 45*s, top_t * 0.48
    sled_pad = 95*s
    sled_w = D - 2*sled_pad

    # 3.1
    start_cad_sheet(c, 'NS-D01', 'Bullnose Dining Table', 'Views & Overall Size', 'Nusa Collection', '240 × 105 × 76 cm', 'Solid Teak, Bridle Joint', 'Matte Natural Oil', '1:13.5', '1.1')
    fx, fy = 32, 46
    rrect_w(c, fx, fy + leg_h, W, top_t, r_bn, outline=INK, fill='#EFEAE1', lw=0.5)
    for lx in (fx + inset, fx + W - inset - leg_t):
        rrect_w(c, lx, fy, leg_t, leg_h, 12*s, outline=INK, fill='#F8F6F2', lw=0.5)
    rect_w(c, fx + inset + leg_t, fy + leg_h - 40*s, W - 2*inset - 2*leg_t, 40*s, fill='#EFEAE1')
    hdim(c, fx, fx + inset, fy, fy - 8, '320')
    hdim(c, fx + inset + leg_t, fx + W - inset - leg_t, fy, fy - 8, '1620 CLEAR')
    hdim(c, fx + W - inset, fx + W, fy, fy - 8, '320')
    hdim(c, fx, fx + W, fy, fy - 17, '2400 OVERALL LENGTH (8–10 SEATS)')
    vdim(c, fy, fy + H, fx, fx - 8, '760', 'left')
    vdim(c, fy + leg_h, fy + H, fx + W, fx + W + 6, '48 TOP', 'right')
    view_bubble(c, fx, fy - 29, 1, 'FRONT VIEW', '48 mm bullnose top + upper apron rails', 92)

    px, py = 32, 180
    rrect_w(c, px, py, W, D, r_top, outline=INK, fill='#F8F6F2', lw=0.5)
    for k in range(1, 5): line_w(c, px, py + D*k/5.0, px + W, py + D*k/5.0, color='#8C7A60', lw=0.18)
    for lx in (px + inset, px + W - inset - leg_t):
        rrect_w(c, lx, py + 95*s, leg_t, D - 190*s, 12*s, outline='#666666', lw=0.35)
    hdim(c, px, px + W, py + D, py + D + 9, '2400 OVERALL LENGTH')
    vdim(c, py, py + D, px, px - 8, '1050', 'left')
    view_bubble(c, px, py - 14, 2, 'TOP VIEW', 'Rounded-corner 5-plank solid teak top', 90)

    sx, sy = 240, 46
    rrect_w(c, sx, sy + leg_h, D, top_t, r_bn, outline=INK, fill='#EFEAE1', lw=0.5)
    rrect_w(c, sx + sled_pad, sy, sled_w, leg_h, 38*s, outline=INK, fill='#EFEAE1', lw=0.5)
    rrect_w(c, sx + sled_pad + 60*s, sy + 55*s, sled_w - 120*s, leg_h - 55*s, 18*s, outline=INK, fill='#FFFFFF', lw=0.5)
    rect_w(c, sx + sled_pad + 60*s, sy + leg_h - 40*s, sled_w - 120*s, 40*s, outline=INK, fill='#D9CBB6', lw=0.35)
    hdim(c, sx, sx + D, sy, sy - 17, '1050 WIDTH')
    vdim(c, sy, sy + H, sx + D, sx + D + 6, '760', 'right')
    view_bubble(c, sx, sy - 29, 3, 'SIDE / END VIEW', 'Rounded-corner U-loop sled leg', 84)
    paste_ref_photo(c, 240, 196, 100, 75, 'NS-D01-ref.png', 4, 'NS-D01 Bullnose Dining Table')
    c.showPage()

    # 3.2
    start_cad_sheet(c, 'NS-D01', 'Bullnose Dining Table', 'Sectional Views', 'Nusa Collection', '240 × 105 × 76 cm', 'Solid Teak, Bridle Joint', 'Matte Natural Oil', '1:13.5', '1.2')
    fsx, fsy = 32, 174
    rrect_w(c, fsx, fsy + leg_h, W, top_t, r_bn, outline=INK, fill='#FFFFFF', lw=0.5)
    hatch_rect(c, fsx + 4, fsy + leg_h, W - 8, top_t, 2.2)
    for lx in (fsx + inset, fsx + W - inset - leg_t):
        rrect_w(c, lx, fsy, leg_t, leg_h, 12*s, outline=INK, fill='#EFEAE1', lw=0.5)
    rect_w(c, fsx + inset + leg_t, fsy + leg_h - 40*s, W - 2*inset - 2*leg_t, 40*s, fill='#D9CBB6')
    rect_w(c, fsx + inset - 30*s, fsy + leg_h - 18*s, 130*s, 18*s, outline=BLUE, fill=BLUE, lw=0.2)
    rect_w(c, fsx + W - inset - 100*s, fsy + leg_h - 18*s, 130*s, 18*s, outline=BLUE, fill=BLUE, lw=0.2)
    hdim(c, fsx + inset + leg_t, fsx + W - inset - leg_t, fsy, fsy - 9, '1620 KNEE CLEARANCE')
    vdim(c, fsy, fsy + leg_h, fsx, fsx - 8, '712', 'left')
    callout(c, fsx + inset + 20*s, fsy + leg_h - 9*s, fsx + inset + 60*s, fsy + leg_h - 110*s, 'ANTI-WARP CLEAT (SLOTTED)', 'right')
    view_bubble(c, fsx, fsy - 21, 4, "LONGITUDINAL SECT'L VIEW", 'Upper apron rails & anti-warp cleats', 88)

    ssx, ssy = 240, 174
    rrect_w(c, ssx, ssy + leg_h, D, top_t, r_bn, outline=INK, fill='#FFFFFF', lw=0.5)
    hatch_rect(c, ssx + 4, ssy + leg_h, D - 8, top_t, 2.2)
    rrect_w(c, ssx + sled_pad, ssy, sled_w, leg_h, 38*s, outline=INK, fill='#EFEAE1', lw=0.5)
    rrect_w(c, ssx + sled_pad + 60*s, ssy + 55*s, sled_w - 120*s, leg_h - 55*s, 18*s, outline=INK, fill='#FFFFFF', lw=0.5)
    rect_w(c, ssx + sled_pad + 60*s, ssy + leg_h - 40*s, 40*s, 40*s, fill='#A68455')
    rect_w(c, ssx + D - sled_pad - 100*s, ssy + leg_h - 40*s, 40*s, 40*s, fill='#A68455')
    hdim(c, ssx + sled_pad, ssx + D - sled_pad, ssy, ssy - 9, '860 SLED BASE')
    view_bubble(c, ssx, ssy - 21, 5, "CROSS SECT'L VIEW-A", 'Rounded U-frame + 2 upper aprons', 86)

    tsx, tsy = 32, 42
    rrect_w(c, tsx, tsy, W, D, r_top, outline=INK, fill='#F8F6F2', lw=0.5)
    for lx in (tsx + inset, tsx + W - inset - leg_t):
        rrect_w(c, lx, tsy + sled_pad, leg_t, sled_w, 12*s, outline=INK, fill='#5C4332', lw=0.35)
    rect_w(c, tsx + inset + leg_t, tsy + sled_pad + 60*s, W - 2*inset - 2*leg_t, 42*s, fill='#A68455')
    rect_w(c, tsx + inset + leg_t, tsy + D - sled_pad - 102*s, W - 2*inset - 2*leg_t, 42*s, fill='#A68455')
    hdim(c, tsx + inset + leg_t, tsx + W - inset - leg_t, tsy + D, tsy + D + 9, '1620 APRON RAILS')
    view_bubble(c, tsx, tsy - 14, 6, 'REFLECTED UNDER-TOP PLAN', 'Rounded top, sled legs & 2 apron rails', 92)
    c.showPage()

    # 3.3
    start_cad_sheet(c, 'NS-D01', 'Bullnose Dining Table', 'Blow-Up Joinery Details', 'Nusa Collection', '240 × 105 × 76 cm', 'Solid Teak, Bridle Joint', 'Matte Natural Oil', '1:2', '1.3')
    bx, by = 40, 174
    arc_pts = [[bx + 12 + 12*math.cos(math.radians(a)), by + 12 + 12*math.sin(math.radians(a))] for a in range(90, 271, 4)]
    poly_w(c, [[bx + 110, by], [bx + 110, by + 24]] + arc_pts, fill='#EFEAE1', lw=0.5)
    hatch_rect(c, bx + 12, by, 98, 24, 2.5)
    rect_w(c, bx + 56, by - 7, 36, 7, outline=BLUE, fill=BLUE, lw=0.2)
    vdim(c, by, by + 24, bx, bx - 9, '48 mm', 'left')
    callout(c, bx + 2, by + 12, bx + 18, by + 36, 'FULL BULLNOSE EDGE (R24)', 'right')
    callout(c, bx + 74, by - 4, bx + 114, by - 4, 'RECESSED ANTI-WARP BAR', 'right')
    view_bubble(c, bx, by - 22, 7, 'DETAIL-A: BULLNOSE EDGE', 'Scale 1:2 cross-section', 88)

    jx, jy = 40, 38
    rect_w(c, jx, jy + 62, 118, 22, fill='#EFEAE1', lw=0.5); hatch_rect(c, jx, jy + 62, 118, 22, 2.5)
    rect_w(c, jx + 42, jy + 36, 72, 26, fill='#D9BF96', lw=0.35)
    rect_w(c, jx + 56, jy + 54, 24, 8, outline=BLUE, fill=BLUE, lw=0.2)
    rrect_w(c, jx + 8, jy, 34, 62, 8, outline=INK, fill='#C99A63', lw=0.5)
    rect_w(c, jx + 26, jy + 42, 16, 14, outline=BLUE, fill=BLUE, lw=0.2)
    callout(c, jx + 68, jy + 58, jx + 124, jy + 68, 'ELONGATED SCREW SLOT (WOOD BREATHING)', 'right')
    callout(c, jx + 82, jy + 46, jx + 124, jy + 48, '45×40 UPPER APRON RAIL', 'right')
    callout(c, jx + 34, jy + 49, jx + 124, jy + 26, 'MORTISE & TENON + 2× WOOD DOWELS', 'right')
    callout(c, jx + 22, jy + 12, jx + 124, jy + 8, 'ROUNDED U-LOOP SLED LEG (R38)', 'right')
    view_bubble(c, jx, jy - 14, 8, 'DETAIL-B: TOP, APRON & LEG JOINERY', 'Scale 1:2 · Slotted cleat + mortise-tenon post', 102)

    paste_ref_photo(c, 240, 196, 100, 75, 'NS-D01-ref.png', 9, 'NS-D01 Bullnose Dining Table')
    rect_w(c, 236, 114, 106, 48, outline=INK, fill=TBL_HDR, lw=0.4)
    text_w(c, 243, 152, 'ENGINEERED TO STAY FLAT:', F_SANS_B, 7.6, INK)
    text_w(c, 243, 142, '• 48 mm solid teak planks (no veneer)', F_SANS, 6.8, INK_SUB)
    text_w(c, 243, 133, '• Slotted bars allow wood movement', F_SANS, 6.8, INK_SUB)
    text_w(c, 243, 124, '• Rounded U-loop bridle-jointed legs', F_SANS, 6.8, INK_SUB)
    c.showPage()

    # 3.4
    start_cad_sheet(c, 'NS-D01', 'Bullnose Dining Table', 'Keynote & Exploded View', 'Nusa Collection', '240 × 105 × 76 cm', 'Solid Teak, Bridle Joint', 'Matte Natural Oil', 'NTS', '1.4')
    colors = ['#C99A63', '#1D4ED8', '#5C4332', '#A68455', '#8C8C8C']
    draw_schedule_table(c, 20, 228, 322, [
        ['1', '601', 'BULLNOSE TABLETOP', '2400 × 1050 × 48', '1', '5× Solid Planks, R45 Corners, R24 Edge'],
        ['2', '205', 'ANTI-WARP SUPPORT BAR', '860 × 45 × 22', '2', 'Recessed Under Top, Slotted'],
        ['3', '101', 'U-LOOP SLED LEG', '860 × 712 × 60', '2', 'Rounded R38 Bends, Bridle Joint'],
        ['4', '201', 'UPPER APRON RAILS', '1620 × 45 × 40', '2', 'Front & Back Rails Under Top'],
        ['5', '904', 'FELT FLOOR GLIDE', 'D35 × 5', '4', 'Recessed Non-Scratch Pad'],
    ], color_col=colors)
    ox, oy, sc = 178, 54, 0.056
    def draw_curved_u_leg(x0):
        draw_iso_box(c, x0, 155, -50, 68, 740, 58, ox, oy, sc, colors[2])
        draw_iso_box(c, x0, 880, 10, 68, 68, 622, ox, oy, sc, colors[2])
        draw_iso_box(c, x0, 855, -28, 68, 68, 58, ox, oy, sc, shade_hex(colors[2], 0.92))
        draw_iso_box(c, x0, 115, -28, 68, 68, 58, ox, oy, sc, shade_hex(colors[2], 0.92))
        post_f = draw_iso_box(c, x0, 95, 10, 68, 68, 622, ox, oy, sc, colors[2])
        draw_iso_box(c, x0, 95, 632, 68, 853, 58, ox, oy, sc, colors[2])
        return post_f
    draw_curved_u_leg(2010)
    draw_iso_box(c, 388, 883, 642, 1622, 48, 44, ox, oy, sc, colors[3])
    p4 = draw_iso_box(c, 388, 108, 642, 1622, 48, 44, ox, oy, sc, colors[3])
    p3 = draw_curved_u_leg(320)
    draw_iso_box(c, 2035, 95, 810, 56, 860, 32, ox, oy, sc, colors[1])
    p2 = draw_iso_box(c, 320, 95, 810, 56, 860, 32, ox, oy, sc, colors[1])
    p1 = draw_iso_box(c, 0, 0, 1010, 2400, 1050, 54, ox, oy, sc, colors[0], striped=True)
    tag_leader(c, p1['top'][0], p1['top'][1], 292, 194, 1, 'right')
    tag_leader(c, p2['right'][0], p2['right'][1], 56, 158, 2, 'left')
    tag_leader(c, p3['left'][0], p3['left'][1], 56, 98, 3, 'left')
    tag_leader(c, p4['right'][0], p4['right'][1], 292, 118, 4, 'right')
    view_bubble(c, 20, 22, 9, 'EXPLODED VIEW — 3D COLOR-CODED PARTS', 'Block colors & numbers match Keynote table above', 120)
    c.showPage()

c = canvas.Canvas(OUT_PDF, pagesize=PAGE_SIZE)
c.setTitle('Teakline Jepara — 2026 Collection Lookbook & Technical CAD Dossier')
c.setAuthor('Muhammad Rizky — Teakline Jepara')
build_editorial_pages(c)
build_kt_b02(c)
build_sr_b04(c)
build_ns_d01(c)
c.save()
sz = os.path.getsize(OUT_PDF) / (1024 * 1024)
print(f'Built 100% TRUE VECTOR PDF: {OUT_PDF} ({sz:.2f} MB)')
