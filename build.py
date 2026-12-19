"""Builds site/index.html from collection data. Run: python build.py"""
import html, os

COLLECTIONS = [
  {
    "id": "kalinyamat", "code": "KL", "name": "Kalinyamat", "room": "Hotel guest room",
    "hero": "KL-01",
    "lead": "Everything one hotel key needs, in teak and woven rattan cane. Slim tapered legs keep the room light, and the cane panels repeat across every piece so a 40-key order reads as one design.",
    "package": "One guest room", "items": [
      ("KL-01", "King bed", "210 × 225 × 110", "Teak, rattan cane headboard. Fits 200 × 200 mattress", 1),
      ("KL-02", "Nightstand", "55 × 42 × 55", "Teak, cane drawer front", 2),
      ("KL-03", "Writing desk", "130 × 60 × 76", "Teak, one slim drawer", 1),
      ("KL-04", "Desk chair", "48 × 52 × 82", "Teak, cane back, linen seat", 1),
      ("KL-05", "Lounge chair", "72 × 80 × 75", "Teak, cane back and sides, linen cushion", 1),
      ("KL-06", "Luggage bench", "100 × 50 × 45", "Teak slatted top, cane sides", 1),
      ("KL-07", "Wardrobe", "120 × 60 × 200", "Teak, two cane-panel doors", 1),
    ],
  },
  {
    "id": "karimun", "code": "KR", "name": "Karimun", "room": "Villa living and dining",
    "hero": "KR-01",
    "lead": "Low, wide pieces for open-plan villas. Thick rounded teak frames, hand-woven rattan sides and deep oatmeal linen cushions.",
    "package": "One villa living and dining room", "items": [
      ("KR-01", "Three-seat sofa", "230 × 92 × 72", "Teak frame, rattan sides, linen cushions", 1),
      ("KR-02", "Armchair", "95 × 92 × 72", "Teak frame, rattan sides, linen cushions", 2),
      ("KR-03", "Coffee table", "120 × 70 × 38", "Solid teak top, rattan lower shelf", 1),
      ("KR-04", "Dining table", "240 × 100 × 76", "Solid teak, seats eight", 1),
      ("KR-05", "Dining chair", "50 × 56 × 82", "Teak frame, woven rattan seat and back", 8),
      ("KR-06", "Sideboard", "200 × 48 × 80", "Teak case, four rattan-panel doors", 1),
    ],
  },
  {
    "id": "bandengan", "code": "BD", "name": "Bandengan", "room": "Pool and terrace",
    "hero": "BD-02",
    "lead": "Grade-A teak for sun and rain, with rounded slats and off-white outdoor canvas. Named after the beach north of Jepara.",
    "package": "One villa pool terrace", "items": [
      ("BD-01", "Sun lounger", "200 × 72 × 35", "Teak slats, adjustable back, wheels", 2),
      ("BD-02", "Canopy daybed", "210 × 210 × 220", "Teak frame and canopy, canvas mattress", 1),
      ("BD-03", "Outdoor dining table", "200 × 100 × 75", "Teak slatted top", 1),
      ("BD-04", "Outdoor armchair", "60 × 62 × 85", "Teak slats, canvas cushion", 6),
      ("BD-05", "Side table", "50 × 50 × 45", "Teak slatted top", 2),
    ],
  },
]

e = html.escape

def collection(c, i):
    roman = ["i.", "ii.", "iii."][i]
    total = sum(it[4] for it in c["items"])
    hero = next(it for it in c["items"] if it[0] == c["hero"])
    cards = "\n".join(
        f'''<li class="prod rv">
          <div class="im"><img src="img/p/{code}.webp" alt="{e(c['name'])} {e(name)} in teak, studio photograph" width="900" height="900" loading="lazy"></div>
          <div class="pi"><span class="code">{code}</span><h4>{e(name)}</h4><p>{e(mat)}</p><p class="dim">{dim} cm</p></div>
        </li>''' for code, name, dim, mat, q in c["items"] if code != c["hero"])
    pack = "\n".join(f'<li><span>{e(name)}</span><span>{q}</span></li>' for code, name, dim, mat, q in c["items"])
    return f'''
  <section class="col" id="{c['id']}" aria-labelledby="{c['id']}-h">
    <div class="wrap">
      <div class="col-head">
        <div class="rv">
          <span class="idx">{roman}</span>
          <p class="room">{e(c['room'])}</p>
          <h2 id="{c['id']}-h">{e(c['name'])}</h2>
        </div>
        <p class="lead rv">{e(c['lead'])}</p>
      </div>
      <div class="feature rv">
        <figure><img src="img/p/{hero[0]}.webp" alt="{e(c['name'])} {e(hero[1])} in teak, studio photograph" width="900" height="900" loading="lazy"></figure>
        <div class="fi">
          <span class="code">{hero[0]}</span>
          <h3>{e(hero[1])}</h3>
          <p>{e(hero[3])}</p>
          <p class="dim">{hero[2]} cm</p>
          <div class="pack">
            <p class="pack-h">{e(c['package'])}, {total} pieces</p>
            <ul>{pack}</ul>
            <a class="cta" href="#enquire" data-col="{e(c['name'])}">Quote this package</a>
          </div>
        </div>
      </div>
      <ul class="grid">
        {cards}
      </ul>
    </div>
  </section>'''

TEMPLATE = open(os.path.join(os.path.dirname(__file__), "template.html"), encoding="utf-8").read()
body = "\n".join(collection(c, i) for i, c in enumerate(COLLECTIONS))
out = TEMPLATE.replace("<!--COLLECTIONS-->", body)
open(os.path.join(os.path.dirname(__file__), "site", "index.html"), "w", encoding="utf-8").write(out)
print("built", sum(len(c["items"]) for c in COLLECTIONS), "products")
