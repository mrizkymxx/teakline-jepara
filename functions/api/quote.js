// Receives quote requests from the contact form and forwards them to Telegram.
// Secrets (Pages project settings): TG_TOKEN, TG_CHAT.
const FIELDS = ["name", "company", "email", "country", "buyer_type", "quantity", "collections", "message"];

export async function onRequestPost({ request, env }) {
  let data;
  try {
    data = await request.json();
  } catch {
    return json({ ok: false, error: "bad_json" }, 400);
  }
  if (data._honey) return json({ ok: true });

  const clean = {};
  for (const k of FIELDS) clean[k] = String(data[k] || "").trim().slice(0, 3000);
  if (!clean.name || !/^\S+@\S+\.\S+$/.test(clean.email) || !clean.message) {
    return json({ ok: false, error: "missing_fields" }, 422);
  }

  const country = request.headers.get("cf-ipcountry") || "?";
  const text =
    `New Teakline quote request\n\n` +
    FIELDS.filter((k) => clean[k]).map((k) => `${k}: ${clean[k]}`).join("\n") +
    `\n\nIP country: ${country}\nTime: ${new Date().toISOString()}`;

  const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chat_id: env.TG_CHAT, text, disable_web_page_preview: true }),
  });
  if (!r.ok) return json({ ok: false, error: "notify_failed" }, 502);
  return json({ ok: true });
}

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}
