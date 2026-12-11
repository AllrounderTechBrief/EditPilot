# Vault Studio website

Static website on GitHub Pages (no build step), served at **https://vaultstudio.thestreamic.in**.

## DNS (Cloudflare, thestreamic.in)

Add one record:

| Type | Name | Target | Proxy |
|---|---|---|---|
| CNAME | `vaultstudio` | `allroundertechbrief.github.io` | DNS only (grey cloud) until GitHub shows the certificate, then orange is fine |

Then in GitHub › Settings › Pages tick **Enforce HTTPS** once it is available.

## After it is live

- Google Search Console: add `https://vaultstudio.thestreamic.in`, submit `https://vaultstudio.thestreamic.in/sitemap.xml`. Same in Bing Webmaster Tools.
- `vaultstudio@thestreamic.in`: create it with Cloudflare Email Routing (free) forwarding to your inbox.
- Early access button opens the visitor's email app. Swap in a MailerLite/Buttondown form later if you like.
