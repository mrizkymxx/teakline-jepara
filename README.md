# Teakline Jepara

B2B site for Jepara furniture sourcing and production. Live: https://teakline-jepara.pages.dev

- `site/` static site (deployed as-is)
- `functions/api/quote.js` Pages Function: quote form -> Telegram (secrets TG_TOKEN, TG_CHAT)

Deploy: `npx wrangler@3 pages deploy site --project-name teakline-jepara --branch main`
