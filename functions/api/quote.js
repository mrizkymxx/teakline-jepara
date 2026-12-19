// Receives project enquiries (multipart with optional files, or JSON) and forwards them to Telegram.
// Secrets (Pages project settings): TG_TOKEN, TG_CHAT.
const LABELS = {
  name: "Name", role: "Role", company: "Company", email: "Email", phone: "Phone", contact_pref: "Contact via",
  project_type: "Project", location: "Location", opening: "Opening", timeline: "Timeline", budget: "Budget",
  rooms: "Rooms", collections: "Collections", custom: "Changes", links: "Links", message: "Notes",
  buyer_type: "Project", quantity: "Quantity", country: "Location",
};
const MAX_FILES = 6;
const MAX_BYTES = 20 * 1024 * 1024;

export async function onRequestPost({ request, env }) {
  const fields = {};
  const files = [];
  try {
    const ct = request.headers.get("content-type") || "";
    if (ct.includes("multipart/form-data")) {
      const fd = await request.formData();
      for (const [k, v] of fd.entries()) {
        if (typeof v === "string") fields[k] = fields[k] ? `${fields[k]}, ${v}` : v;
        else if (v && v.size) files.push(v);
      }
    } else {
      Object.assign(fields, await request.json());
    }
  } catch {
    return json({ ok: false, error: "bad_request" }, 400);
  }
  if (fields._honey) return json({ ok: true });

  const clean = {};
  for (const [k, v] of Object.entries(fields)) if (k !== "_honey") clean[k] = String(v || "").trim().slice(0, 3000);
  if (!clean.name || !/^\S+@\S+\.\S+$/.test(clean.email || "")) return json({ ok: false, error: "missing_fields" }, 422);
  if (files.length > MAX_FILES || files.some((f) => f.size > MAX_BYTES)) return json({ ok: false, error: "files_too_large" }, 413);

  const order = Object.keys(LABELS).filter((k) => clean[k]);
  const extra = Object.keys(clean).filter((k) => !(k in LABELS) && clean[k]);
  const lines = [...order, ...extra].map((k) => {
    const label = LABELS[k] || k;
    return clean[k].includes("\n") ? `${label}:\n${clean[k]}` : `${label}: ${clean[k]}`;
  });
  const country = request.headers.get("cf-ipcountry") || "?";
  let text = `New Teakline enquiry\n\n${lines.join("\n")}\n\nFiles: ${files.length}\nIP country: ${country}\nTime: ${new Date().toISOString()}`;
  if (text.length > 4000) text = text.slice(0, 3990) + "\n[cut]";

  const api = `https://api.telegram.org/bot${env.TG_TOKEN}`;
  const r = await fetch(`${api}/sendMessage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chat_id: env.TG_CHAT, text, disable_web_page_preview: true }),
  });
  if (!r.ok) return json({ ok: false, error: "notify_failed" }, 502);

  let sent = 0;
  for (const f of files) {
    const body = new FormData();
    body.append("chat_id", env.TG_CHAT);
    body.append("caption", `${clean.name}${clean.company ? `, ${clean.company}` : ""}: ${f.name}`.slice(0, 1000));
    body.append("document", f, f.name);
    const d = await fetch(`${api}/sendDocument`, { method: "POST", body });
    if (d.ok) sent++;
  }
  return json({ ok: true, files: files.length, files_sent: sent });
}

function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
}
