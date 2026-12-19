"""Generate Teakline collection images with Cloudflare Workers AI (FLUX.2 dev).
Consistency: one shared studio style, one design DNA per collection, fixed seeds,
and room scenes built from the product shots passed as reference images."""
import base64, json, os, sys, time, concurrent.futures as cf
import urllib.request, uuid

ACC = "ee565de3b8e119867c5d0a8a5764392f"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]
OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)

STUDIO = ("Studio catalogue photograph, single piece of furniture only, three-quarter view from front-left, "
          "camera at 1.1 m height, 70mm lens, standing on a seamless warm off-white paper backdrop colour #EDE7DC, "
          "soft diffused window light from the left, gentle soft contact shadow, no props, no plants, no text, "
          "no people, whole piece fully in frame with generous margin, photorealistic, high detail, neutral colour grade.")

DNA = {
  "KL": ("Kalinyamat collection: modern tropical hotel furniture in solid natural oiled teak with straight honey-brown grain, "
         "softly rounded edges, slim tapered square legs, inset panels of natural woven rattan cane, minimal brass-free look."),
  "KR": ("Karimun collection: modern tropical villa furniture in solid natural oiled teak with honey-brown grain, "
         "low and wide proportions, thick rounded solid-wood frames, natural hand-woven rattan weave panels, "
         "upholstery in plain oatmeal linen."),
  "BD": ("Bandengan collection: outdoor resort furniture in solid grade-A teak with a light natural oiled finish, "
         "evenly spaced rounded slats, sturdy square legs, cushions in off-white outdoor canvas."),
}

PRODUCTS = [
  ("KL-01","KL","King bed","king size bed 200 x 200 cm mattress, low teak base frame, tall headboard made of vertical teak slats with a woven rattan cane centre panel, plain white bedding neatly made"),
  ("KL-02","KL","Nightstand","nightstand with one drawer with a woven rattan cane front and an open shelf below, on slim tapered legs"),
  ("KL-03","KL","Writing desk","writing desk 130 cm wide with a slim drawer under the top, slim tapered legs, open and light"),
  ("KL-04","KL","Desk chair","desk chair with teak frame, woven rattan cane backrest, upholstered oatmeal linen seat"),
  ("KL-05","KL","Lounge chair","low lounge armchair with teak frame, woven rattan cane back and sides, thick oatmeal linen seat cushion"),
  ("KL-06","KL","Luggage bench","luggage bench 100 cm wide with a top of evenly spaced teak slats and a lower slatted shelf"),
  ("KL-07","KL","Wardrobe","tall two-door wardrobe 120 cm wide, doors with woven rattan cane panels in teak frames, on a low plinth"),
  ("KR-01","KR","Three-seat sofa","three-seat sofa 230 cm wide with exposed thick teak frame, woven rattan side panels, deep oatmeal linen seat and back cushions"),
  ("KR-02","KR","Armchair","armchair with exposed thick teak frame, woven rattan side panels, deep oatmeal linen cushions"),
  ("KR-03","KR","Coffee table","low rectangular coffee table 120 x 70 cm and 38 cm high, made entirely of solid teak wood: thick teak top with rounded edges, four square teak legs, and a lower shelf panel of woven rattan between the legs, no upholstery, no fabric"),
  ("KR-04","KR","Dining table","long rectangular dining table 240 cm long, 100 cm wide and 76 cm tall (standard dining height), thick solid teak top with softly rounded edges, four straight sturdy square teak legs set in from the corners, no chairs"),
  ("KR-05","KR","Dining chair","dining chair with teak frame, woven rattan backrest and woven rattan seat, curved back rail"),
  ("KR-06","KR","Sideboard","long low sideboard cabinet 200 cm wide and 80 cm tall, solid teak case with a flat bare teak top, four hinged doors with woven rattan cane panels in teak frames, standing on four short tapered teak legs, no cushion, no wheels"),
  ("BD-01","BD","Sun lounger","adjustable sun lounger 200 cm long with teak slats, raised backrest, small wheels at the head end, off-white canvas cushion"),
  ("BD-02","BD","Daybed","outdoor daybed 200 x 200 cm, teak platform with four posts and a teak canopy frame, thick off-white canvas mattress and cushions"),
  ("BD-03","BD","Outdoor dining table","rectangular outdoor dining table 200 x 100 cm, 75 cm tall, top made of parallel teak slats, four straight square teak legs, shown alone with no chairs, no sofa and no cushions"),
  ("BD-04","BD","Outdoor armchair","outdoor dining armchair with slatted teak back and seat, flat wide armrests"),
  ("BD-05","BD","Side table","small square outdoor side table, 50 x 50 cm and 45 cm tall, top of parallel teak slats on four straight square legs, shown alone with no chair, no cushion and no other furniture"),
]

ROOMS = {
  "room-KL": ("KL", ["KL-01","KL-02","KL-05","KL-03"],
    "Photograph of a calm modern tropical hotel guest room furnished with exactly these teak and rattan pieces from the reference images: "
    "the king bed with slatted rattan headboard centred against the wall, a nightstand on each side, the lounge chair near a tall window, "
    "the writing desk on the right. Limewashed warm white walls, pale terrazzo floor, sheer linen curtains, soft late-afternoon sun, "
    "wide angle architectural interior photography, eye level, uncluttered, photorealistic."),
  "room-KR": ("KR", ["KR-01","KR-03","KR-04","KR-05"],
    "Photograph of an open-plan modern tropical villa living and dining room furnished with exactly these pieces from the reference images: "
    "the teak sofa facing the coffee table in the foreground, the long teak dining table with the rattan dining chairs behind. "
    "High timber ceiling, limewashed walls, pale stone floor, large open glass doors to a garden, soft daylight, "
    "wide angle architectural interior photography, uncluttered, photorealistic."),
  "room-BD": ("BD", ["BD-01","BD-02","BD-03","BD-04"],
    "Photograph of a private villa pool terrace furnished with exactly these teak pieces from the reference images: "
    "two sun loungers beside a long rectangular pool, the canopy daybed at the end, the outdoor dining table with armchairs under a pergola. "
    "Pale limestone paving, tropical garden, frangipani tree, late-afternoon light, wide angle architectural photography, photorealistic."),
}

def post(fields, files=()):
    b = uuid.uuid4().hex
    body = b""
    for k, v in fields.items():
        body += f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    for k, path in files:
        body += (f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{os.path.basename(path)}\"\r\n"
                 f"Content-Type: image/jpeg\r\n\r\n").encode() + open(path, "rb").read() + b"\r\n"
    body += f"--{b}--\r\n".encode()
    req = urllib.request.Request(URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {TOKEN}", "Content-Type": f"multipart/form-data; boundary={b}"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            return base64.b64decode(d["result"]["image"])
        except Exception as e:
            err = e.read().decode()[:300] if hasattr(e, "read") else str(e)
            print("retry", attempt, err, flush=True); time.sleep(5 * (attempt + 1))
    raise RuntimeError("failed")

def product(p, seed_off=0):
    code, col, name, desc = p
    path = os.path.join(OUT, f"{code}.jpg")
    if os.path.exists(path) and not seed_off: return path
    prompt = f"{DNA[col]} The piece: a {desc}. {STUDIO}"
    seed = {"KL": 1101, "KR": 2202, "BD": 3303}[col] + seed_off
    open(path, "wb").write(post({"prompt": prompt, "width": 1024, "height": 1024, "steps": 28, "seed": seed}))
    print("ok", code, flush=True); return path

def room(key):
    col, refs, text = ROOMS[key]
    path = os.path.join(OUT, f"{key}.jpg")
    files = [(f"input_image_{i}", os.path.join(OUT, f"{c}.jpg")) for i, c in enumerate(refs)]
    open(path, "wb").write(post({"prompt": f"{DNA[col]} {text} No text, no people.", "width": 1536, "height": 1024,
                                 "steps": 28, "seed": 77}, files))
    print("ok", key, flush=True); return path

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "products"
    if what == "products":
        only = sys.argv[2:] or None
        todo = [p for p in PRODUCTS if not only or p[0] in only]
        with cf.ThreadPoolExecutor(4) as ex: list(ex.map(product, todo))
    elif what == "redo":
        code, off = sys.argv[2], int(sys.argv[3])
        product(next(p for p in PRODUCTS if p[0] == code), off)
    elif what == "rooms":
        keys = sys.argv[2:] or list(ROOMS)
        with cf.ThreadPoolExecutor(3) as ex: list(ex.map(room, keys))
    json.dump([{"code": c, "collection": k, "name": n, "desc": d} for c, k, n, d in PRODUCTS],
              open(os.path.join(OUT, "products.json"), "w"), indent=1)
