// Safe domain-native click tracker: https://teakline.site/d/<client-slug>
// Optional ?to=pdf | enquire (defaults to the main website https://teakline.site/).
// Uses context.waitUntil so the client redirect is instant, and filters link-preview bots.

const BOT_UA = /bot|crawl|spider|slurp|facebookexternalhit|whatsapp|telegram|slack|discord|linkedin|twitter|preview|googleimageproxy|bingpreview|outlook|apple-pubsub|curl|wget|python/i;

const TARGETS = {
  pdf: "https://teakline.site/Teakline_Jepara_Lookbook_2026.pdf",
  web: "https://teakline.site/",
  enquire: "https://teakline.site/enquire",
};

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

export async function onRequestGet(context) {
  const { request, env, params, waitUntil } = context;
  const url = new URL(request.url);
  const rawSlug = Array.isArray(params.slug) ? params.slug.join("-") : String(params.slug || "direct");
  const slug = rawSlug.replace(/[^a-zA-Z0-9._-]/g, "").slice(0, 80) || "direct";
  const toKey = (url.searchParams.get("to") || "web").toLowerCase();
  const dest = TARGETS[toKey] || TARGETS.web;

  const ua = request.headers.get("user-agent") || "";
  const purpose = request.headers.get("purpose") || request.headers.get("sec-purpose") || "";
  const isBot = !ua || BOT_UA.test(ua) || /prefetch|preview/i.test(purpose);

  if (!isBot && env.TG_TOKEN && env.TG_CHAT) {
    const country = request.headers.get("cf-ipcountry") || "?";
    const city = request.cf?.city || "";
    const loc = city ? `${city}, ${country}` : country;
    const label = toKey === "web" ? "Website" : toKey === "enquire" ? "Enquire Page" : "Lookbook PDF";
    const msg = `<b>Client Click — ${label}</b>\n<b>Client:</b> <code>${esc(slug)}</code>\n<b>Location:</b> ${esc(loc)}\n<b>Time:</b> ${esc(new Date().toISOString())}`;

    waitUntil(
      fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_id: env.TG_CHAT, text: msg, parse_mode: "HTML", disable_web_page_preview: true }),
      }).catch(() => {})
    );
  }

  return new Response(null, {
    status: 302,
    headers: {
      Location: dest,
      "Cache-Control": "no-store, no-cache, must-revalidate",
      "X-Robots-Tag": "noindex, nofollow",
    },
  });
}
