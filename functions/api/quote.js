// Receives project enquiries (multipart with optional files, or JSON) and forwards them to Telegram and email.
// Secrets (Pages project settings): TG_TOKEN, TG_CHAT, RESEND_API_KEY.
const LABELS = {
  name: "Name", role: "Role", company: "Company", email: "Email", phone: "Phone", contact_pref: "Contact via",
  project_type: "Project", location: "Location", opening: "Opening", timeline: "Timeline", budget: "Budget",
  rooms: "Rooms", collections: "Collections", custom: "Changes", links: "Links", message: "Notes",
  buyer_type: "Project", quantity: "Quantity", country: "Location",
};
const MAX_FILES = 6;
const MAX_BYTES = 20 * 1024 * 1024;
const MAX_TOTAL_BYTES = 25 * 1024 * 1024;
const ALLOWED_EXTS = new Set(["pdf", "jpg", "jpeg", "png", "webp", "heic", "dwg", "dxf", "zip", "xlsx", "xls", "docx", "pptx"]);
const ALLOWED_HOSTS = new Set(["teakline.site", "www.teakline.site", "teakline.muhammadrizky.tech"]);
const TO_EMAIL = "atelier@teakline.site";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const oneLine = (s) => String(s || "").replace(/[\r\n\t]+/g, " ").trim();

async function verifyTurnstile(token, ip, secret) {
  if (!secret || typeof token !== "string" || token.length === 0 || token.length > 2048) return false;
  try {
    const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      signal: AbortSignal.timeout(10000),
      body: new URLSearchParams({ secret, response: token, ...(ip ? { remoteip: ip } : {}) }),
    });
    if (!r.ok) return false;
    const res = await r.json();
    return Boolean(res.success && res.action === "enquire" && (!res.hostname || ALLOWED_HOSTS.has(res.hostname)));
  } catch {
    return false;
  }
}

function toBase64(buf) {
  const bytes = new Uint8Array(buf);
  let bin = "";
  for (let i = 0; i < bytes.length; i += 0x8000) {
    bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  }
  return btoa(bin);
}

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

  const tsToken = fields["cf-turnstile-response"];
  const ip = request.headers.get("cf-connecting-ip") || "";
  if (!(await verifyTurnstile(tsToken, ip, env.TURNSTILE_SECRET))) {
    return json({ ok: false, error: "verification_failed" }, 403);
  }

  const clean = {};
  for (const [k, v] of Object.entries(fields)) {
    if (k !== "_honey" && k !== "cf-turnstile-response") clean[k] = String(v || "").trim().slice(0, 3000);
  }
  if (!clean.name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(clean.email || "")) return json({ ok: false, error: "missing_fields" }, 422);
  const totalBytes = files.reduce((s, f) => s + f.size, 0);
  if (files.length > MAX_FILES || files.some((f) => f.size > MAX_BYTES) || totalBytes > MAX_TOTAL_BYTES) {
    return json({ ok: false, error: "files_too_large" }, 413);
  }
  if (files.some((f) => !ALLOWED_EXTS.has((f.name.split(".").pop() || "").toLowerCase()))) {
    return json({ ok: false, error: "unsupported_file_type" }, 415);
  }

  const order = Object.keys(LABELS).filter((k) => clean[k]);
  const extra = Object.keys(clean).filter((k) => !(k in LABELS) && clean[k]);
  const keys = [...order, ...extra];

  const country = request.headers.get("cf-ipcountry") || "?";
  const now = new Date().toISOString();

  // 1. Structured HTML message for Telegram
  const tgRows = keys.map((k) => {
    const label = esc(LABELS[k] || k);
    const val = esc(clean[k]);
    return clean[k].includes("\n") ? `<b>${label}:</b>\n${val}` : `<b>${label}:</b> ${val}`;
  });
  let tgText = `<b>New Teakline Enquiry</b>\n\n${tgRows.join("\n")}\n\n<b>Attachments:</b> ${files.length}\n<b>IP Country:</b> ${esc(country)}\n<b>Time:</b> ${esc(now)}`;
  if (tgText.length > 4000) tgText = tgText.slice(0, 3990) + "\n[cut]";

  const api = `https://api.telegram.org/bot${env.TG_TOKEN}`;
  const tgPromise = fetch(`${api}/sendMessage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chat_id: env.TG_CHAT, text: tgText, parse_mode: "HTML", disable_web_page_preview: true }),
  });

  // 2. Email notification via Resend (with attachments if <= 20 MB total)
  let emailPromise = Promise.resolve({ ok: false, skipped: true });
  if (env.RESEND_API_KEY) {
    const plainRows = keys.map((k) => {
      const label = LABELS[k] || k;
      return clean[k].includes("\n") ? `${label}:\n${clean[k]}` : `${label}: ${clean[k]}`;
    });
    const htmlRows = keys.map((k) => {
      const label = esc(LABELS[k] || k);
      const val = esc(clean[k]).replace(/\n/g, "<br>");
      return `<tr><td style="padding:6px 14px 6px 0;color:#776D62;vertical-align:top;white-space:nowrap"><b>${label}</b></td><td style="padding:6px 0;color:#1D1915">${val}</td></tr>`;
    }).join("");

    const totalSize = files.reduce((s, f) => s + f.size, 0);
    const attachments = totalSize <= 20 * 1024 * 1024
      ? await Promise.all(files.map(async (f) => ({ filename: f.name, content: toBase64(await f.arrayBuffer()) })))
      : [];

    const safeName = oneLine(clean.name).slice(0, 120);
    const safeCo = oneLine(clean.company).slice(0, 120);
    const safeEmail = oneLine(clean.email).slice(0, 254);
    const subject = `New Enquiry — ${safeName}${safeCo ? ` (${safeCo})` : ""}`;
    emailPromise = fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        from: `Teakline Enquiries <${TO_EMAIL}>`,
        to: [TO_EMAIL],
        reply_to: safeEmail,
        subject,
        text: `New Teakline Enquiry\n\n${plainRows.join("\n")}\n\nAttachments: ${files.length}\nIP Country: ${country}\nTime: ${now}`,
        html: `<div style="font-family:Georgia,serif;color:#1D1915;max-width:600px"><h2 style="font-weight:400;margin:0 0 16px">New Teakline Enquiry</h2><table style="border-collapse:collapse;font-family:Arial,sans-serif;font-size:14px">${htmlRows}</table><p style="font-family:Arial,sans-serif;font-size:12px;color:#776D62;margin-top:20px">Attachments: ${files.length} · IP Country: ${esc(country)} · ${esc(now)}</p></div>`,
        ...(attachments.length ? { attachments } : {}),
      }),
    });
  }

  const [tgRes, emailRes] = await Promise.all([tgPromise, emailPromise]);
  if (!tgRes.ok && !emailRes.ok) return json({ ok: false, error: "notify_failed" }, 502);

  let sent = 0;
  if (tgRes.ok) {
    for (const f of files) {
      const body = new FormData();
      body.append("chat_id", env.TG_CHAT);
      body.append("caption", `${clean.name}${clean.company ? `, ${clean.company}` : ""}: ${f.name}`.slice(0, 1000));
      body.append("document", f, f.name);
      const d = await fetch(`${api}/sendDocument`, { method: "POST", body });
      if (d.ok) sent++;
    }
  }
  return json({ ok: true, tg: tgRes.ok, email: Boolean(emailRes.ok), files: files.length, files_sent: sent });
}

function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
}
