"""Teakline Jepara v5 static site builder.
Run: python build.py  ->  site/index.html, site/collections/<id>.html, site/enquire.html
Assets: site/assets/site.css, site/assets/site.js
Images: site/img/c/<CODE>-hero.webp (2000w), <CODE>-NN.webp (1200w), all 4:3; site/img/m/*.webp material crops."""
import html, os

SITE = "https://teakline-jepara.pages.dev"
EMAIL = "muhamrizky00@gmail.com"
WA_NUM, WA_TXT = "6281393177004", "+62 813 9317 7004"

COLLECTIONS = [
  dict(id="kalinyamat", code="KL", name="Kalinyamat", room="Hotel guest room", side="KL-04",
    short="Slim tapered legs and open rattan cane. Everything one hotel key needs, in a single list.",
    lead="Everything a guest room needs, drawn as one family. Slim tapered legs and open rattan cane keep the room light, and the cane repeats on every piece, so forty keys read as one design.",
    origin="Named after Ratu Kalinyamat, the sixteenth-century queen of Jepara.",
    spec=[("Wood", "Solid teak, kiln-dried"), ("Weave", "Open hexagonal rattan cane"), ("Fabric", "Oatmeal linen"), ("Finish", "Natural oil, matte")],
    package="One guest room",
    items=[("KL-01", "King bed", "210 × 225 × 110", "Teak frame, slatted headboard with cane panel. For a 200 × 200 mattress", 1),
           ("KL-02", "Nightstand", "55 × 42 × 55", "Teak, cane drawer front, open shelf", 2),
           ("KL-03", "Writing desk and chair", "130 × 60 × 76", "Teak desk with slim drawer, cane-back chair", 1),
           ("KL-04", "Lounge chair", "72 × 80 × 75", "Teak, cane back and sides, linen cushion", 1),
           ("KL-05", "Luggage bench", "100 × 50 × 45", "Teak slatted top, cane sides", 1),
           ("KL-06", "Wardrobe", "120 × 60 × 200", "Teak, two cane-panel doors", 1)]),
  dict(id="karimun", code="KR", name="Karimun", room="Villa living room", side="KR-02",
    short="Low, wide pieces for open pavilions, in thick rounded teak and rattan basket weave.",
    lead="Low, wide pieces for open living pavilions. Thick rounded teak frames, panels of tight rattan basket weave and deep linen cushions that invite a long afternoon.",
    origin="Named after the Karimunjawa islands, off the Jepara coast.",
    spec=[("Wood", "Solid teak, kiln-dried"), ("Weave", "Rattan basket weave"), ("Fabric", "Oatmeal linen, deep cushions"), ("Finish", "Natural oil, matte")],
    package="One villa living room",
    items=[("KR-01", "Three-seat sofa", "230 × 92 × 72", "Teak frame, rattan sides, linen cushions", 1),
           ("KR-02", "Armchair", "95 × 92 × 72", "Teak frame, rattan sides, linen cushions", 2),
           ("KR-03", "Coffee table", "120 × 70 × 38", "Solid teak top, rattan lower shelf", 1),
           ("KR-04", "Side table", "Ø 50 × 50", "Teak top on a rattan drum base", 1),
           ("KR-05", "Console table", "180 × 40 × 78", "Teak top, rattan lower shelf", 1),
           ("KR-06", "Media cabinet", "200 × 48 × 60", "Teak case, four rattan-weave doors", 1)]),
  dict(id="mantingan", code="MT", name="Mantingan", room="Villa dining room", side="MT-02",
    short="Thick plank tops, chamfered legs and woven rattan seats, sized for long dinners.",
    lead="Thick plank tops, chamfered legs and woven rattan seats. Proportioned for long dinners and built for daily service, from the private villa to the guest house.",
    origin="Named after Mantingan, the village south of Jepara known for its carved stone reliefs.",
    spec=[("Wood", "Solid teak planks, kiln-dried"), ("Weave", "Hand-woven rattan seats and backs"), ("Fabric", "None"), ("Finish", "Natural oil, matte")],
    package="One dining room for eight",
    items=[("MT-01", "Dining table", "240 × 100 × 76", "Solid teak plank top, chamfered legs", 1),
           ("MT-02", "Dining chair", "50 × 56 × 82", "Teak frame, woven rattan seat and back", 6),
           ("MT-03", "Carver chair", "58 × 58 × 82", "Teak frame with arms, woven rattan seat and back", 2),
           ("MT-04", "Dining bench", "180 × 40 × 45", "Solid teak top, chamfered legs", 1),
           ("MT-05", "Sideboard", "200 × 48 × 80", "Teak case, four rattan-panel doors", 1),
           ("MT-06", "Bar stool", "Seat height 75", "Teak frame with footrest, woven rattan seat", 3)]),
  dict(id="bandengan", code="BD", name="Bandengan", room="Pool and terrace", side="BD-01",
    short="Grade-A teak for sun, salt and rain, with rounded slats and outdoor canvas.",
    lead="Grade-A teak for sun, salt and rain. Rounded slats, sturdy square legs and off-white outdoor canvas, for the pool deck, the terrace and the garden pavilion.",
    origin="Named after Bandengan, the beach on the northern edge of Jepara.",
    spec=[("Wood", "Grade-A solid teak"), ("Weave", "None"), ("Fabric", "Off-white outdoor canvas"), ("Finish", "Natural oil, or left to weather silver")],
    package="One villa pool terrace",
    items=[("BD-01", "Sun lounger", "200 × 72 × 35", "Teak slats, adjustable back, wheels", 2),
           ("BD-02", "Canopy daybed", "210 × 210 × 220", "Teak frame and slatted canopy, canvas mattress", 1),
           ("BD-03", "Outdoor dining table", "200 × 100 × 75", "Teak slatted top, square legs", 1),
           ("BD-04", "Outdoor armchair", "60 × 62 × 85", "Teak slats, canvas seat pad", 6),
           ("BD-05", "Outdoor sofa", "210 × 85 × 70", "Teak slatted frame, canvas cushions", 1),
           ("BD-06", "Side table", "50 × 50 × 45", "Teak slatted top", 2)]),
  dict(id="tahunan", code="TH", name="Tahunan", room="Lobby and restaurant", side="TH-04",
    short="Contract-grade teak with cane backs and cognac leather, for lobbies and dining rooms.",
    lead="Contract-grade teak with rattan cane backs and cognac leather. Built for heavy daily use in lobbies, lounges and restaurants, and calm enough to sit beside every other collection.",
    origin="Named after Tahunan, the district where most of Jepara's furniture workshops stand.",
    spec=[("Wood", "Solid teak, contract-grade joinery"), ("Weave", "Rattan cane backs"), ("Fabric", "Cognac leather"), ("Finish", "Natural oil, matte")],
    package="One lobby lounge set",
    items=[("TH-04", "Lobby lounge chair", "80 × 82 × 76", "Teak frame, cognac leather, rattan sides", 4),
           ("TH-05", "Lobby coffee table", "Ø 110 × 40", "Solid teak top, rattan-wrapped base", 1),
           ("TH-03", "Banquette", "240 × 65 × 90", "Teak base, cognac leather seat, rattan back", 1),
           ("TH-01", "Restaurant chair", "48 × 54 × 80", "Teak frame, rattan back, leather seat", 4),
           ("TH-06", "Reception desk", "300 × 80 × 110", "Vertical teak slat front, solid teak counter", 1)]),
]

e = html.escape
N = len(COLLECTIONS)
WORD = ["zero", "one", "two", "three", "four", "five", "six", "seven"]
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;1,6..96,400&family=Jost:wght@400;500&display=swap" rel="stylesheet">')


def head(title, desc, path, og):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#191512">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="/assets/site.css?v=10">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''


def header(over, current=""):
    links = "".join(f'<li><a href="{href}"{" aria-current=page" if current == key else ""}>{label}</a></li>'
                    for key, href, label in [("collections", "/#collections", "Collections"),
                                             ("trade", "/#hospitality", "Hospitality"),
                                             ("atelier", "/#atelier", "Atelier")])
    drawer = "".join(f'<li><a href="/collections/{c["id"]}"><b>{e(c["name"])}</b><small>{e(c["room"])}</small></a></li>' for c in COLLECTIONS)
    return f'''<header class="hd{' over' if over else ' solid'}" id="hd"{' data-over' if over else ''}>
  <div class="wrap">
    <nav aria-label="Main"><ul>{links}</ul></nav>
    <button class="menu-btn" type="button" data-menu aria-controls="drawer">Menu</button>
    <a class="mark" href="/" aria-label="Teakline Jepara, home">Teakline<small>Jepara</small></a>
    <div class="end"><a class="hide-m" href="https://wa.me/{WA_NUM}" rel="noopener">WhatsApp</a><a href="/enquire">Enquire</a></div>
  </div>
</header>
<div class="drawer" id="drawer">
  <button class="close" type="button" data-menu>Close</button>
  <p class="label" style="color:var(--on-night-muted)">Collections</p>
  <ul>{drawer}</ul>
  <ul><li><a href="/#hospitality"><b>Hospitality</b></a></li><li><a href="/#atelier"><b>Atelier</b></a></li><li><a href="/enquire"><b>Enquire</b></a></li></ul>
</div>
'''


def footer():
    cols = "".join(f'<li><a href="/collections/{c["id"]}">{e(c["name"])}</a></li>' for c in COLLECTIONS)
    return f'''<footer class="ft">
  <div class="wrap">
    <a class="mark" href="/">Teakline<small>Jepara</small></a>
    <div class="col"><h4 class="label">Collections</h4><ul>{cols}</ul></div>
    <div class="col"><h4 class="label">House</h4><ul><li><a href="/#hospitality">Hospitality</a></li><li><a href="/#atelier">Atelier</a></li><li><a href="/enquire">Enquire</a></li></ul></div>
    <div class="col wide"><h4 class="label">Contact</h4><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="https://wa.me/{WA_NUM}" rel="noopener">WhatsApp {WA_TXT}</a></li><li style="color:var(--on-night-muted)">Jepara, Central Java, Indonesia</li></ul></div>
    <div class="base"><span>© 2026 Teakline Jepara</span><span>Images are design visualisations of each collection. Dimensions in cm, W × D × H.</span></div>
  </div>
</footer>
<script src="/assets/site.js?v=10" defer></script>
</body>
</html>'''


def img(src, alt, w, h, cls="", lazy=True, extra=""):
    return f'<img src="{src}" alt="{e(alt)}" width="{w}" height="{h}"{" loading=lazy decoding=async" if lazy else ""}{f" class={cls}" if cls else ""}{extra}>'


# ---------- home ----------
def home():
    slides = "".join(img(f"/img/c/{c['code']}-hero.webp", f"{c['name']} collection in a {c['room'].lower()}", 2000, 1500,
                         cls="on" if i == 1 else "", lazy=i != 1, extra=' fetchpriority="high"' if i == 1 else "")
                     for i, c in enumerate(COLLECTIONS))
    picker = "".join(f'<a href="/collections/{c["id"]}"{" class=on" if i == 1 else ""}><span class="num">0{i+1}</span><b>{e(c["name"])}</b><small>{e(c["room"])}</small></a>'
                     for i, c in enumerate(COLLECTIONS))
    rows = []
    for i, c in enumerate(COLLECTIONS):
        flip = " flip" if i % 2 else ""
        rows.append(f'''
    <article class="row{flip}">
      <a class="main ri" href="/collections/{c['id']}" tabindex="-1">{img(f"/img/c/{c['code']}-hero.webp", f"{c['name']} collection furnishing a {c['room'].lower()}", 2000, 1500)}</a>
      <div class="txt">
        <a class="side ri" href="/collections/{c['id']}" tabindex="-1">{img(f"/img/c/{c['side']}.webp", f"{c['name']} piece", 1200, 900)}</a>
        <div class="rv">
          <span class="num">0{i+1} / 0{N}</span>
          <h3>{e(c['name'])}</h3>
          <p class="room label">{e(c['room'])}</p>
          <p class="d">{e(c['short'])}</p>
          <a class="link" href="/collections/{c['id']}">Discover the collection</a>
        </div>
      </div>
    </article>''')
    body = f'''<main id="main">
  <section class="stage" aria-label="Collections">
    <div class="slides">{slides}</div>
    <div class="wrap">
      <h1 class="display rv in">Teak furniture for hotels<br>and <em>private villas.</em></h1>
      <p class="sub rv in d1">{WORD[N].capitalize()} collections in solid teak and hand-woven rattan, made in Jepara, Indonesia, and specified room by room.</p>
      <nav class="picker" aria-label="Choose a collection">{picker}</nav>
    </div>
  </section>

  <section class="intro" id="collections">
    <div class="wrap">
      <p class="label rv">Teakline Jepara</p>
      <p class="lede rv d1">One design language from the guest room to the pool deck. <span>Each collection is drawn as a complete room, built by the workshops of Jepara and delivered as one order, labelled room by room.</span></p>
    </div>
  </section>

  <section class="rows" aria-label="The collections">
    <div class="wrap">{"".join(rows)}
    </div>
  </section>

  <section class="materials" id="atelier">
    <div class="wrap">
      <div class="top">
        <h2 class="h2 rv">The atelier is <em>a town.</em></h2>
        <p class="rv d1">Jepara has built furniture in teak for centuries. Joiners, weavers and finishers work in separate family workshops a few streets apart. We draw the collection, choose the workshops for each part and inspect every piece before it is packed.</p>
      </div>
      <ul>
        <li class="rv"><div class="ri">{img("/img/m/teak.webp?3", "Solid teak dining bench with chamfered legs", 960, 1200)}</div><h3>Solid teak</h3><p>Kiln-dried, joined with mortise and tenon, finished in natural oil.</p></li>
        <li class="rv d1"><div class="ri">{img("/img/m/cane.webp", "Teak dining chair with hand-woven rattan seat and back", 960, 1200)}</div><h3>Hand-woven rattan</h3><p>Open cane and basket weave, woven by hand onto each frame.</p></li>
        <li class="rv d2"><div class="ri">{img("/img/m/linen.webp", "Teak and cane lounge chair with linen cushion", 960, 1200)}</div><h3>Linen, leather, canvas</h3><p>Upholstery in our standard fabrics or in your own, supplied to us.</p></li>
      </ul>
    </div>
  </section>

  <section class="dark trade" id="hospitality">
    <div class="wrap">
      <div class="top">
        <p class="label rv">Hospitality</p>
        <h2 class="h2 rv">From the room list<br>to the <em>sealed container.</em></h2>
        <p class="rv d1">For hotel groups, developers and interior design studios. Send the room types and quantities; we return a package quote per room, then build, inspect and ship the order as one.</p>
      </div>
      <ol class="steps rv">
        <li><span class="num">01</span><h3>Room list</h3><p>Room types, quantities, floor plans and opening date.</p></li>
        <li><span class="num">02</span><h3>Specification</h3><p>Package quote per room type, with drawings for any change in size, finish or fabric.</p></li>
        <li><span class="num">03</span><h3>Sample</h3><p>One finished set for approval, by video call or by shipment.</p></li>
        <li><span class="num">04</span><h3>Production</h3><p>Kiln-dried teak, moisture checks and inspection of every piece against the approved sample.</p></li>
        <li><span class="num">05</span><h3>Export</h3><p>Packed and labelled by room, loaded at Tanjung Emas, Semarang.</p></li>
      </ol>
      <dl class="terms rv">
        <div><dt class="label">Port</dt><dd>Tanjung Emas, Semarang</dd></div>
        <div><dt class="label">Terms</dt><dd>FOB, or CIF on request</dd></div>
        <div><dt class="label">Changes</dt><dd>Size, finish and fabric</dd></div>
        <div><dt class="label">Reply</dt><dd>Within two working days</dd></div>
      </dl>
    </div>
  </section>

  <section class="founder">
    <div class="wrap">
      <figure class="ri">{img("/img/rizky.webp", "Portrait of Muhammad Rizky", 360, 360)}<figcaption>Muhammad Rizky, Teakline Jepara</figcaption></figure>
      <div class="txt rv">
        <blockquote>“You speak with one person, in English, from the first room list to the loaded container.”</blockquote>
        <p>Teakline Jepara is run by Muhammad Rizky, with a background in furniture costing and supply chain. He coordinates the workshops, the finishing, the inspections and the forwarder for every order.</p>
        <a class="link" href="/enquire" style="margin-top:28px">Begin a conversation</a>
      </div>
    </div>
  </section>

  <section class="closing">
    {img("/img/c/MT-hero.webp", "Mantingan dining room in a villa", 2000, 1500)}
    <div class="wrap rv">
      <h2 class="h2">Furnish the <em>whole property.</em></h2>
      <p>Tell us the room types and quantities. You receive a package quote per room, or our questions, within two working days.</p>
      <a class="btn" href="/enquire">Start an enquiry</a>
    </div>
  </section>
</main>
'''
    return (head("Teakline Jepara | Teak furniture collections for hotels and villas",
                 "Teak and rattan furniture collections made in Jepara, Indonesia, for hotel guest rooms, villa living and dining rooms, pool terraces, lobbies and restaurants. Specified and quoted per room.",
                 "/", "/img/c/KR-hero.webp")
            + header(over=True) + body + footer())


# ---------- collection ----------
LAYOUT = ["wide", "", "", "sm", "off", "wide", "", ""]


def collection(i):
    c = COLLECTIONS[i]
    nxt = COLLECTIONS[(i + 1) % N]
    total = sum(it[4] for it in c["items"])
    spec = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in c["spec"])
    cards = "".join(f'''
      <button class="pc {LAYOUT[j]} rv" type="button" data-img="/img/c/{code}.webp" data-alt="{e(c['name'])} {e(name.lower())}" data-code="{code}" data-name="{e(name)}" data-dim="{e(dim)}" data-mat="{e(mat)}" data-qty="{q} per {e(c['package'].lower().replace('one ', ''))}">
        <div class="im">{img(f"/img/c/{code}.webp", f"{c['name']} {name.lower()} in teak", 1200, 900)}</div>
        <div class="meta"><h3>{e(name)}</h3><span class="code num">{code}</span></div>
        <p class="spec">{e(dim)} cm · {e(mat)}</p>
      </button>''' for j, (code, name, dim, mat, q) in enumerate(c["items"]))
    rows = "".join(f'<tr><td>{e(name)}</td><td class="dim">{e(dim)}</td><td class="n">{q}</td></tr>' for code, name, dim, mat, q in c["items"])
    q = f"/enquire?c={c['name']}"
    body = f'''<main id="main">
  <section class="c-hero">
    {img(f"/img/c/{c['code']}-hero.webp", f"{c['name']} collection in a {c['room'].lower()}", 2000, 1500, lazy=False, extra=' fetchpriority="high"')}
    <div class="wrap">
      <p class="label">Collection 0{i+1} · {e(c['room'])}</p>
      <h1 class="display">{e(c['name'])}</h1>
    </div>
  </section>

  <section class="c-intro">
    <div class="wrap">
      <p class="lede rv">{e(c['lead'])} <span class="muted">{e(c['origin'])}</span></p>
      <dl class="rv d1">{spec}</dl>
      <div class="acts rv d2"><a class="link" href="#pieces">View the pieces</a><a class="link" href="{q}">Request a quote</a></div>
    </div>
  </section>

  <section class="pieces" id="pieces">
    <div class="wrap">
      <div class="head"><h2 class="label">The pieces</h2><span class="num muted">{len(c['items'])} designs</span></div>
      <div class="pgrid">{cards}
      </div>
    </div>
  </section>

  <section class="package">
    <div class="wrap">
      <h2 class="h2 rv">{e(c['package'])},<br><em>{WORD[total] if total < len(WORD) else total} pieces.</em></h2>
      <p class="rv d1">The standard package, priced as one unit. Change quantities or swap pieces from other collections, and we quote per room type.</p>
      <table class="rv">
        <thead><tr><th>Piece</th><th>W × D × H cm</th><th class="n">Qty</th></tr></thead>
        <tbody>{rows}</tbody>
        <tfoot><tr><td></td><td class="dim">Total</td><td class="n">{total}</td></tr></tfoot>
      </table>
      <div class="acts rv"><a class="btn solid" href="{q}">Quote this package</a></div>
    </div>
  </section>

  <section class="adapt">
    <div class="wrap">
      <h2 class="h2 rv">Drawn to <em>your plans.</em></h2>
      <dl class="rv d1">
        <div><dt>Size</dt><dd>Every piece can be resized to your room plans, from bed widths to desk lengths.</dd></div>
        <div><dt>Finish</dt><dd>Natural oil as standard. Darker stains, whitewash or lacquer, matched to a signed sample.</dd></div>
        <div><dt>Fabric</dt><dd>Our linen, leather and outdoor canvas, or your own fabric supplied to us.</dd></div>
        <div><dt>Mix</dt><dd>Combine pieces across collections in one order and one container.</dd></div>
      </dl>
    </div>
  </section>

  <a class="next" href="/collections/{nxt['id']}">
    {img(f"/img/c/{nxt['code']}-hero.webp", f"{nxt['name']} collection", 2000, 1500)}
    <div class="wrap"><span class="label">Next collection · {e(nxt['room'])}</span><b>{e(nxt['name'])}</b></div>
  </a>
</main>
<dialog class="lb" id="lb" aria-label="Piece detail">
  <div class="pic"><img src="" alt=""></div>
  <div class="info">
    <span class="code label muted"></span>
    <h2></h2>
    <dl>
      <div><dt>Dimensions</dt><dd data-k="dim"></dd></div>
      <div><dt>Materials</dt><dd data-k="mat"></dd></div>
      <div><dt>In package</dt><dd data-k="qty"></dd></div>
    </dl>
    <p class="note">Size, finish and fabric can be changed to your specification. Image is a design visualisation.</p>
    <a class="btn solid" href="{q}" style="margin-top:32px">Request a quote</a>
  </div>
  <button class="x" type="button">Close</button>
  <div class="nav"><button type="button" data-prev aria-label="Previous piece">‹</button><button type="button" data-next aria-label="Next piece">›</button></div>
</dialog>
'''
    return (head(f"{c['name']} | {c['room']} collection | Teakline Jepara",
                 f"{c['name']}: a teak and rattan {c['room'].lower()} collection made in Jepara, Indonesia. {c['short']}",
                 f"/collections/{c['id']}", f"/img/c/{c['code']}-hero.webp")
            + header(over=True, current="collections") + body + footer())


# ---------- enquire ----------
import json

def chips(name, opts, kind="radio", other=None):
    out = "".join(f'<label class="chip"><input type="{kind}" name="{name}" value="{e(o)}"><span>{e(o)}</span></label>' for o in opts)
    if other:
        out += f'<label class="chip"><input type="{kind}" name="{name}" value="__other" data-other="{name}_other"><span>Other</span></label>'
    html_ = f'<div class="chips">{out}</div>'
    if other:
        html_ += f'<input class="in other-in" name="{name}_other" placeholder="{e(other)}" aria-label="Other, please describe" hidden>'
    return html_


def fld(name, label, ph="", typ="text", req=False, auto="", area=False, cls=""):
    star = ' <i aria-hidden="true">*</i>' if req else ""
    attrs = f' name="{name}" id="f-{name}" placeholder="{e(ph)}"' + (" required" if req else "") + (f' autocomplete="{auto}"' if auto else "")
    ctl = f'<textarea class="in"{attrs}></textarea>' if area else f'<input class="in" type="{typ}"{attrs}>'
    return f'<div class="fld {cls}"><label class="label muted" for="f-{name}">{label}{star}</label>{ctl}</div>'


def combo(name, src, label, ph, auto="off"):
    return (f'<div class="fld"><label class="label muted" for="f-{name}">{label}</label>'
            f'<div class="cb" data-src="{src}"><input id="f-{name}" name="{name}" placeholder="{e(ph)}" autocomplete="{auto}">'
            f'<button class="cb-t" type="button" tabindex="-1" aria-label="Show options"></button></div></div>')


def blk(n, title, hint, body):
    return (f'<section class="blk"><div class="blk-h"><span class="num">{n:02d}</span><h2>{title}</h2>'
            f'{f"<p>{hint}</p>" if hint else ""}</div><div class="blk-b">{body}</div></section>')


def enquire():
    data = {
        "types": [{"v": v} for v in ["New hotel", "Hotel renovation", "Villa or private residence", "Restaurant or club",
                                     "Interior design studio", "Importer or retailer"]],
        "countries": [{"v": v} for v in ["Indonesia", "Maldives", "Singapore", "Thailand", "Vietnam", "Australia", "New Zealand",
                                         "Japan", "United Arab Emirates", "Saudi Arabia", "Qatar", "United Kingdom", "France",
                                         "Netherlands", "Germany", "Spain", "Italy", "United States", "Mexico"]],
    }
    pdata = json.dumps(data).replace("</", "<\\/")
    cols = "".join(f'<label class="chip"><input type="checkbox" name="collections" value="{e(c["name"])}"><span>{e(c["name"])}</span></label>' for c in COLLECTIONS)
    cols += '<label class="chip"><input type="checkbox" name="collections" value="Custom design"><span>Custom design</span></label>'
    body = f'''<main id="main" class="bq-page">
  <div class="bq">
    <header class="bq-head">
      <p class="label muted">Enquire</p>
      <h1 class="display">Tell us about<br><em>your property.</em></h1>
      <p>Share what you know so far. We reply within two working days with a package quote or our questions.</p>
    </header>
    <form id="brief" novalidate>
      <div class="grid2">
        {fld("name", "Name", "Your name", req=True, auto="name")}
        {fld("email", "Email", "email@example.com", typ="email", req=True, auto="email")}
        {fld("company", "Company", "Optional", auto="organization")}
        {combo("location", "countries", "Country", "Optional", auto="country-name")}
      </div>
      {combo("project_type", "types", "Project", "Select or describe your project")}
      <div class="fld"><span class="label muted">Collections</span><div class="chips">{cols}</div></div>
      {fld("message", "Project details", "Room types and quantities, timeline, changes in size or finish. Anything you have.", area=True)}
      <div class="attach">
        <label class="link"><input type="file" id="files" multiple accept=".pdf,.jpg,.jpeg,.png,.webp,.heic,.dwg,.dxf,.zip,.xlsx,.xls,.docx,.pptx">Attach plans or references</label>
        <small class="muted">Optional · up to 6 files, 20 MB each</small>
        <ul class="files" id="file-list"></ul>
      </div>
      <input class="hp" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
      <div class="send">
        <button class="btn solid" type="submit" id="send">Send enquiry</button>
        <p class="direct muted">Or write to <a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="https://wa.me/{WA_NUM}" rel="noopener">WhatsApp</a></p>
      </div>
      <p class="status" id="status" role="status" aria-live="polite"></p>
    </form>
  </div>
  <script type="application/json" id="brief-data">{pdata}</script>
</main>
<script src="/assets/enquire.js?v=3" defer></script>
'''
    return (head("Enquire | Teakline Jepara", "Send your project details for a package quote on Teakline Jepara teak furniture.",
                 "/enquire", "/img/c/KL-hero.webp").replace("</head>", '<link rel="stylesheet" href="/assets/enquire.css?v=5">\n</head>')
            + header(over=False) + body + footer())


root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
os.makedirs(os.path.join(root, "collections"), exist_ok=True)
w = lambda p, s: open(os.path.join(root, p), "w", encoding="utf-8").write(s)
w("index.html", home())
for i, c in enumerate(COLLECTIONS):
    w(f"collections/{c['id']}.html", collection(i))
w("enquire.html", enquire())
print("built: index,", N, "collections, enquire")
