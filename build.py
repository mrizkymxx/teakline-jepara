"""Builds site/index.html from collection data. Run: python build.py
Images: site/img/c/<CODE>-hero.webp (2000w), <CODE>-hero-sm.webp, <CODE>-NN.webp (1200w), all 4:3."""
import html, os

COLLECTIONS = [
  dict(id="kalinyamat", code="KL", name="Kalinyamat", room="Hotel guest room",
    lead="Everything one hotel key needs. Slim tapered legs and open rattan cane keep the room light, and the cane repeats on every piece so forty rooms read as one design.",
    package="One guest room", items=[
      ("KL-01", "King bed", "210 × 225 × 110", "Teak, slatted headboard with cane panel. Fits 200 × 200 mattress", 1),
      ("KL-02", "Nightstand", "55 × 42 × 55", "Teak, cane drawer front, open shelf", 2),
      ("KL-03", "Writing desk and chair", "130 × 60 × 76", "Teak desk with slim drawer, cane-back chair", 1),
      ("KL-04", "Lounge chair", "72 × 80 × 75", "Teak, cane back and sides, linen cushion", 1),
      ("KL-05", "Luggage bench", "100 × 50 × 45", "Teak slatted top, cane sides", 1),
      ("KL-06", "Wardrobe", "120 × 60 × 200", "Teak, two cane-panel doors", 1),
    ]),
  dict(id="karimun", code="KR", name="Karimun", room="Villa living room",
    lead="Low, wide pieces for open living pavilions. Thick rounded teak frames, rattan basket weave and deep oatmeal linen cushions.",
    package="One villa living room", items=[
      ("KR-01", "Three-seat sofa", "230 × 92 × 72", "Teak frame, rattan sides, linen cushions", 1),
      ("KR-02", "Armchair", "95 × 92 × 72", "Teak frame, rattan sides, linen cushions", 2),
      ("KR-03", "Coffee table", "120 × 70 × 38", "Solid teak top, rattan lower shelf", 1),
      ("KR-04", "Side table", "Ø 50 × 50", "Teak top on a rattan drum base", 1),
      ("KR-05", "Console table", "180 × 40 × 78", "Teak top, rattan lower shelf", 1),
      ("KR-06", "Media cabinet", "200 × 48 × 60", "Teak case, four rattan-weave doors", 1),
    ]),
  dict(id="mantingan", code="MT", name="Mantingan", room="Villa dining room",
    lead="Thick plank tops, chamfered legs and woven rattan seats, sized for long dinners and daily use. Named after the carving village outside Jepara.",
    package="One dining room for eight", items=[
      ("MT-01", "Dining table", "240 × 100 × 76", "Solid teak plank top, chamfered legs", 1),
      ("MT-02", "Dining chair", "50 × 56 × 82", "Teak frame, woven rattan seat and back", 6),
      ("MT-03", "Carver chair", "58 × 58 × 82", "Teak frame with arms, woven rattan seat and back", 2),
      ("MT-04", "Dining bench", "180 × 40 × 45", "Solid teak top, chamfered legs", 1),
      ("MT-05", "Sideboard", "200 × 48 × 80", "Teak case, four rattan-panel doors", 1),
      ("MT-06", "Bar stool", "Seat height 75", "Teak frame with footrest, woven rattan seat", 3),
    ]),
  dict(id="bandengan", code="BD", name="Bandengan", room="Pool and terrace",
    lead="Grade-A teak for sun, salt and rain, with rounded slats and off-white outdoor canvas. Named after the beach north of Jepara.",
    package="One villa pool terrace", items=[
      ("BD-01", "Sun lounger", "200 × 72 × 35", "Teak slats, adjustable back, wheels", 2),
      ("BD-02", "Canopy daybed", "210 × 210 × 220", "Teak frame and slatted canopy, canvas mattress", 1),
      ("BD-03", "Outdoor dining table", "200 × 100 × 75", "Teak slatted top, square legs", 1),
      ("BD-04", "Outdoor armchair", "60 × 62 × 85", "Teak slats, canvas seat pad", 6),
      ("BD-05", "Outdoor sofa", "210 × 85 × 70", "Teak slatted frame, canvas cushions", 1),
      ("BD-06", "Side table", "50 × 50 × 45", "Teak slatted top", 2),
    ]),
  dict(id="tahunan", code="TH", name="Tahunan", room="Lobby and restaurant",
    lead="Contract-grade teak with woven rattan backs and cognac leather, built for heavy daily use in lobbies, lounges and restaurants.",
    package="One lobby lounge set", items=[
      ("TH-04", "Lobby lounge chair", "80 × 82 × 76", "Teak frame, cognac leather, rattan sides", 4),
      ("TH-05", "Lobby coffee table", "Ø 110 × 40", "Solid teak top, rattan-wrapped base", 1),
      ("TH-03", "Banquette", "240 × 65 × 90", "Teak base, cognac leather seat, rattan back", 1),
      ("TH-01", "Restaurant chair", "48 × 54 × 80", "Teak frame, rattan back, leather seat", 4),
      ("TH-06", "Reception desk", "300 × 80 × 110", "Vertical teak slat front, solid teak counter", 1),
    ]),
]

e = html.escape
ROMAN = ["i.", "ii.", "iii.", "iv.", "v.", "vi.", "vii."]

def collection(c, i):
    total = sum(it[4] for it in c["items"])
    cards = "\n".join(
        f'''<li class="prod rv">
            <div class="im"><img src="img/c/{code}.webp" alt="{e(c['name'])} {e(name.lower())} in teak, in a {e(c['room'].lower())}" width="1200" height="900" loading="lazy"></div>
            <div class="pi"><span class="code">{code}</span><h4>{e(name)}</h4><p>{e(mat)}</p><p class="dim">{dim} cm{f" · × {q}" if q > 1 else ""}</p></div>
          </li>''' for code, name, dim, mat, q in c["items"])
    pack = "".join(f'<li><span>{e(name)}</span><span>{q}</span></li>' for code, name, dim, mat, q in c["items"])
    return f'''
  <section class="col" id="{c['id']}" aria-labelledby="{c['id']}-h">
    <figure class="col-hero rv"><img src="img/c/{c['code']}-hero.webp" alt="{e(c['name'])} collection furnishing a {e(c['room'].lower())}" width="2000" height="1500" loading="lazy"></figure>
    <div class="wrap">
      <div class="col-head">
        <div class="rv">
          <span class="idx">{ROMAN[i]}</span>
          <p class="room">{e(c['room'])}</p>
          <h2 id="{c['id']}-h">{e(c['name'])}</h2>
          <p class="lead">{e(c['lead'])}</p>
        </div>
        <div class="pack rv">
          <p class="pack-h">{e(c['package'])}, {total} pieces</p>
          <ul>{pack}</ul>
          <a class="cta" href="#enquire" data-col="{e(c['name'])}">Quote this package</a>
        </div>
      </div>
      <ul class="grid">
        {cards}
      </ul>
    </div>
  </section>'''

def index_card(c, i):
    return (f'<li class="rv"><a href="#{c["id"]}"><div class="im"><img src="img/c/{c["code"]}-hero-sm.webp" '
            f'alt="{e(c["name"])} collection" width="800" height="600" loading="lazy"></div>'
            f'<span class="idx">{ROMAN[i]}</span><b>{e(c["name"])}</b><small>{e(c["room"])}</small></a></li>')

root = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(root, "template.html"), encoding="utf-8").read()
n = len(COLLECTIONS)
t = t.replace("<!--INDEX-->", "\n".join(index_card(c, i) for i, c in enumerate(COLLECTIONS)))
t = t.replace("<!--COLLECTIONS-->", "\n".join(collection(c, i) for i, c in enumerate(COLLECTIONS)))
t = t.replace("<!--CHECKS-->", "\n".join(
    f'<label><input type="checkbox" name="collections" value="{e(c["name"])}"><span>{e(c["name"])}, {e(c["room"].lower())}</span></label>'
    for c in COLLECTIONS))
t = t.replace("{{N}}", ["", "one", "two", "three", "four", "five", "six", "seven"][n].capitalize())
t = t.replace("{{IDX_CUSTOM}}", ROMAN[n]).replace("{{IDX_PROCESS}}", ROMAN[n + 1])
open(os.path.join(root, "site", "index.html"), "w", encoding="utf-8").write(t)
print("built", n, "collections,", sum(len(c["items"]) for c in COLLECTIONS), "products")
