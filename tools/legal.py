#!/usr/bin/env python3
"""Legal + accessibility pages for every Farq site (Rayyan's rule, Dec 19 2026).

write_legal(d) writes into <slug>/:
  privacy.html, terms.html, cookies.html, accessibility.html  (every site)
  refunds.html                                                 (only sites that take orders, pre-orders or catering)
and returns the footer link list. Pages are plain-language templates for a small Georgia business.
They are NOT legal advice: each page says so and asks the owner to review before launch.

Data fields used (all optional except slug/name):
  phone, email, address | area, theme
  legal: {
    sells: bool            # takes orders / pre-orders / catering -> refunds page (default: theme food or bakery)
    forms: [str]           # what each on-site form collects, e.g. "catering request: name, phone, event date, guests, notes"
    marketing: bool        # a deals / text club sign-up exists -> consent wording
    map: "google"|"osm"|"" # embedded map (google loads only after a tap)
    storage: str           # what is kept in the browser's local storage, if anything
    platforms: [str]       # outside ordering / booking platforms the site links to
    cottage: bool          # home kitchen (Georgia cottage food) business
    food: bool             # serves food -> allergen + menu notes (default: theme food or bakery)
    vehicles: bool         # sells vehicles -> as-is / Buyers Guide note
  }
"""
import os, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPDATED = "December 19, 2026"
e = lambda s: html.escape(str(s or ""), quote=True)
tel = lambda p: "".join(c for c in p if c.isdigit() or c == "+")

def _cfg(d):
    L = dict(d.get("legal") or {})
    food = d.get("theme") in ("food", "bakery")
    L.setdefault("sells", food); L.setdefault("food", food)
    L.setdefault("forms", []); L.setdefault("platforms", [])
    L.setdefault("map", "google" if (d.get("map_query") or d.get("address") or d.get("area")) and not d.get("custom") else "")
    return L

def pages(d):
    """[(file, label)] in footer order."""
    p = [("privacy.html", "Privacy"), ("terms.html", "Terms"), ("cookies.html", "Cookies")]
    if _cfg(d)["sells"]: p.append(("refunds.html", "Refunds"))
    p.append(("accessibility.html", "Accessibility"))
    return p

def contact_lines(d):
    out = []
    if d.get("phone"): out.append(f'Phone: <a href="tel:{tel(d["phone"])}">{e(d["phone"])}</a>')
    if d.get("email"): out.append(f'Email: <a href="mailto:{e(d["email"])}">{e(d["email"])}</a>')
    loc = d.get("address") or d.get("area")
    if loc: out.append(("Address: " if d.get("address") else "Area: ") + e(loc))
    return "<br>".join(out) or "Use the contact details on our home page."

CSS = """*{box-sizing:border-box}body{margin:0;background:#fbfaf8;color:#1d1d1f;font:17px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
.demo{background:#111;color:#eee;font-size:13px;text-align:center;padding:8px 14px}.demo b{color:#ffd166}
main{max-width:760px;margin:0 auto;padding:28px 20px 70px}a{color:#1a56c4}a:focus-visible,button:focus-visible{outline:3px solid #1a56c4;outline-offset:3px}
.back{display:inline-flex;align-items:center;min-height:44px;font-weight:600}
h1{font-size:clamp(30px,6vw,40px);line-height:1.15;margin:8px 0 4px}h2{font-size:21px;margin:30px 0 6px}
.upd{color:#555;font-size:15px}.note{background:#fff7e0;border:1px solid #e9cf7f;border-radius:12px;padding:14px 16px;font-size:15px;margin:18px 0 6px}
ul{padding-left:22px}li{margin:4px 0}nav.legal{margin-top:40px;padding-top:18px;border-top:1px solid #ddd;font-size:15px;display:flex;flex-wrap:wrap;gap:4px 18px}
nav.legal a{display:inline-flex;align-items:center;min-height:44px}"""

def _page(d, fname, title, body):
    name = e(d["name"]); links = "".join(f'<a href="{f}">{l}</a>' for f, l in pages(d))
    doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | {name}</title><meta name="robots" content="noindex,nofollow"><style>{CSS}</style></head><body>
<div class="demo"><b>Demo preview</b> made by Farq LLC for {name}. Not the official site.</div>
<main><a class="back" href="./">&larr; Back to {name}</a>
<h1>{title}</h1><p class="upd">Last updated: {UPDATED}</p>
<p class="note"><b>Draft for {name} to review.</b> This is a plain-language template written for a small Georgia business, not legal advice. {name} should read it, fix anything that doesn't match how they work, and ideally have a lawyer check it before this site goes live. While this is a Farq LLC demo preview, the site itself collects no personal information; it is hosted on GitHub Pages, which may keep basic visit logs such as IP addresses for security.</p>
{body}
<h2>Contact</h2><p>{name}<br>{contact_lines(d)}</p>
<nav class="legal" aria-label="Policies">{links}</nav></main></body></html>'''
    open(os.path.join(ROOT, d["slug"], fname), "w").write(doc)

def _privacy(d, L):
    n = e(d["name"])
    forms = "".join(f"<li>{e(f)}</li>" for f in L["forms"])
    collect = (f"<p>We only ask for what we need to answer you. Our forms collect:</p><ul>{forms}</ul>" if forms else
               "<p>This website has no sign-up or contact forms. If you call, text or email us, we get the details you choose to share, such as your name, number and message.</p>")
    send = ("<p>Some forms don't send anything on their own: they open your phone's text or email app with your message filled in, and you decide whether to send it.</p>" if L["forms"] else "")
    mk = ("<h2>Deals and text messages</h2><p>We only send deals or promo texts and emails if you sign up and agree. Message and data rates may apply; message frequency varies. Reply STOP to stop texts or HELP for help, or use the unsubscribe link in any email. Signing up is never a condition of buying anything. We don't share your number for others' marketing.</p>" if L.get("marketing") else
          "<h2>Text messages</h2><p>If you text us, we'll only text you back about your request. We don't send marketing texts unless you ask to join a list.</p>")
    third = ["<li><b>Google Fonts</b>: your browser downloads the site's fonts from Google, which receives your IP address.</li>"]
    if L["map"] == "google": third.append("<li><b>Google Maps</b>: the map only loads if you tap to show it. Google then receives your IP address and may set its own cookies.</li>")
    if L["map"] == "osm": third.append("<li><b>OpenStreetMap</b>: the map is loaded from openstreetmap.org, which receives your IP address.</li>")
    for p in L["platforms"]: third.append(f"<li><b>{e(p)}</b>: if you follow our link there, its own privacy policy and terms apply.</li>")
    third.append("<li><b>Social media links</b> (Facebook, Instagram, Google reviews): these sites have their own privacy policies.</li>")
    st = f"<p>{e(L['storage'])} This stays on your device; we can't see it.</p>" if L.get("storage") else ""
    return f'''<p>This policy explains what personal information {n} collects through this website, how we use it, and your choices.</p>
<h2>What we collect</h2>{collect}{send}<p>We do <b>not</b> use analytics, advertising pixels or tracking cookies on this site.</p>{st}
<h2>How we use it</h2><ul><li>To answer your question, confirm an order, booking or quote, and follow up on it.</li><li>To keep basic records our business needs, such as order history for taxes.</li></ul>
<h2>Who we share it with</h2><p>We do <b>not</b> sell or rent your personal information. We share it only with services that help us run the business (such as our phone, email or payment providers), or when the law requires it.</p>
{mk}
<h2>Outside services on this site</h2><ul>{"".join(third)}</ul>
<h2>Keeping it safe</h2><p>We keep what you send us only as long as we need it, and take reasonable steps to protect it. No website or phone is 100% secure.</p>
<h2>Your choices</h2><p>You can ask us to show, correct or delete the information you've sent us. Just contact us below.</p>
<h2>Do Not Track</h2><p>We don't track you across other websites, so browser "Do Not Track" signals don't change anything here.</p>
<h2>Children</h2><p>This site is for a general audience and is not meant for children under 13. We don't knowingly collect their information.</p>
<h2>Changes</h2><p>If we change this policy, we'll update it here and change the date at the top.</p>'''

def _terms(d, L):
    n = e(d["name"])
    food = ('<h2>Food and allergies</h2><p>Our food may contain or come into contact with common allergens such as wheat, milk, eggs, soy, peanuts, tree nuts, fish and shellfish. If you have a food allergy, please tell us before you order and ask us about ingredients. We can\'t guarantee any item is allergen-free.</p>' if L["food"] else "")
    cottage = ('<p>Our products are made in a home kitchen (a Georgia cottage food business).</p>' if L.get("cottage") else "")
    cars = ('<h2>Vehicles</h2><p>Vehicle listings, prices and availability can change and may contain errors. The Buyers Guide on each vehicle and your signed sales paperwork are what count; they control over anything on this website. Taxes, title and fees may be extra.</p>' if L.get("vehicles") else "")
    plat = (f"<h2>Ordering and booking</h2><p>Some buttons take you to outside services ({e(', '.join(L['platforms']))}). Their terms and policies apply to anything you do there.</p>" if L["platforms"] else "")
    return f'''<p>By using this website you agree to these terms. If you don't agree, please don't use the site.</p>
<h2>About the information here</h2><p>We work to keep our menu, services, prices, hours and photos accurate, but they can change and mistakes happen. Prices and hours are confirmed when you order or book. Some photos show examples and may not match exactly what you get.</p>
{food}{cottage}{cars}{plat}
<h2>Orders, bookings and quotes</h2><p>Nothing on this site is a binding offer. An order, booking or quote is only confirmed once we confirm it with you directly (in person, by phone, text or email).</p>
<h2>Reviews and ratings</h2><p>Reviews shown here are short excerpts of real public reviews, with the source named. Ratings and review counts are as of the date shown and change over time.</p>
<h2>Our content</h2><p>The text, logo, photos and design of this site belong to {n} or are used with permission. Please don't copy them for commercial use without asking.</p>
<h2>Links to other sites</h2><p>We link to other websites (maps, social media, ordering or booking services). We don't control them and aren't responsible for their content or policies.</p>
<h2>No warranties</h2><p>This site is provided "as is". To the fullest extent the law allows, {n} isn't liable for indirect or consequential losses from using this website. Nothing here limits rights you have under Georgia or U.S. consumer law.</p>
<h2>Governing law</h2><p>These terms are governed by the laws of the State of Georgia, USA.</p>
<h2>Changes</h2><p>We may update these terms; the date at the top shows the latest version.</p>'''

def _cookies(d, L):
    rows = ["<li><b>No tracking cookies.</b> We don't use analytics, advertising or social media tracking cookies.</li>"]
    if L["map"] == "google": rows.append("<li><b>Google Maps</b>: only if you tap \"Show map\". Google may then set its own cookies. See Google's privacy policy.</li>")
    if L["map"] == "osm": rows.append("<li><b>OpenStreetMap</b>: the map is loaded from openstreetmap.org; it doesn't use the map to track you for ads.</li>")
    rows.append("<li><b>Google Fonts</b>: fonts are downloaded from Google. Google says this doesn't set cookies, but it does see your IP address.</li>")
    if L.get("storage"): rows.append(f"<li><b>Your device's storage</b>: {e(L['storage'])} You can clear it in your browser settings.</li>")
    return f'''<p>Cookies are small files a website saves in your browser. Here's what this site uses.</p><ul>{"".join(rows)}</ul>
<h2>Do you need to accept cookies?</h2><p>No. Because this site sets no tracking cookies of its own, and outside services only load when you choose to use them, there's no cookie banner. If we ever add analytics or ad tracking, we'll update this page and ask for your consent where the law requires it.</p>
<h2>How to control cookies</h2><p>You can block or delete cookies in your browser settings at any time. The site still works without them.</p>'''

def _refunds(d, L):
    n = e(d["name"])
    plat = (f"<p>If you ordered or paid through {e(', '.join(L['platforms']))}, that service's own refund rules may also apply.</p>" if L["platforms"] else "")
    return f'''<p>We want you to be happy with your order. Because food is made fresh for you, here's how we handle problems.</p>
<h2>Something wrong with your order?</h2><p>Contact us as soon as possible, ideally the same day, with your name, order details and a photo if you can. We'll look at each case and work with you to make it right, for example with a correction, replacement or refund.</p>
<h2>Cancellations</h2><p>Please let us know as early as you can if you need to cancel or change an order. Once food has been made, we may not be able to cancel it.</p>
<h2>Catering, custom and large orders</h2><p>For catering, custom or large orders, any deposit, cancellation deadline and refund terms will be told to you in writing (text or email) when you book, and those written terms apply.</p>
{plat}
<h2>How refunds are paid</h2><p>Approved refunds go back the same way you paid, when possible. Card refunds can take a few business days to show up.</p>
<p><i>Owner note: {n} should confirm or change the cancellation and deposit details above before launch.</i></p>'''

def _a11y(d, L):
    n = e(d["name"])
    return f'''<p>{n} wants everyone to be able to use this website, including people who use screen readers, keyboards or zoom.</p>
<h2>What we do</h2><ul><li>We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.1 level AA.</li><li>Images have text descriptions, text has strong color contrast, and everything works with a keyboard.</li><li>Animations stop if your device is set to reduce motion.</li><li>Maps and outside services that we link to are run by others and may not be fully accessible.</li></ul>
<h2>Need help or found a problem?</h2><p>If anything on this site is hard to use, please tell us. We'll help you by phone or email and work to fix it.</p>'''

def write_legal(d):
    L = _cfg(d)
    os.makedirs(os.path.join(ROOT, d["slug"]), exist_ok=True)
    _page(d, "privacy.html", "Privacy Policy", _privacy(d, L))
    _page(d, "terms.html", "Terms of Use", _terms(d, L))
    _page(d, "cookies.html", "Cookie Policy", _cookies(d, L))
    if L["sells"]: _page(d, "refunds.html", "Orders, Cancellations &amp; Refunds", _refunds(d, L))
    elif os.path.exists(os.path.join(ROOT, d["slug"], "refunds.html")): os.remove(os.path.join(ROOT, d["slug"], "refunds.html"))
    _page(d, "accessibility.html", "Accessibility", _a11y(d, L))
    return pages(d)

def footer_links(d, cls=""):
    """HTML <nav> of policy links for a page footer."""
    return f'<nav class="legal{(" " + cls) if cls else ""}" aria-label="Policies">' + "".join(f'<a href="{f}">{l}</a>' for f, l in pages(d)) + "</nav>"
