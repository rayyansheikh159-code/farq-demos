#!/usr/bin/env python3
"""Build demo sites: data/<slug>.json -> <slug>/index.html  (photos in <slug>/img/N.jpg, downloaded by the GitHub Action).

Data fields (all optional except slug/name): theme, eyebrow, tagline, highlights[], ctas[{label,url}],
stats[{n,label}], about_title, about, why[], menu[{title,kicker,note,items[{name,desc,price}]}],
gallery_title, reviews[{text,src}], rating, review_count, faq[{q,a}], hours[[day,time]],
phone, email, address | area, map_query, visit_title, social[{label,url}], photos[], use[],
colors{ac,ac2}, logo (url -> img/logo.png), style ("neon"), ticker[], open_hours[[open,close]x7 Sun..Sat, close>24 = next day],
order[{icon,title,text,label,url}], order_title, order_url, menu_title, menu items can have sizes[{s,p}], layers[{name,text}] (pizza layers, top to bottom) + layers_title, drop_title, drop_text, menu[].tab (4+ groups show as tabs).
"""
import json, os, sys, html, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from legal import write_legal, footer_links
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = {  # bg, surface, accent, accent2, text, heading font
 "food":   ("#16100c","#221812","#ea5a2a","#f6b73c","#fbf4ec","'Fraunces',serif"),
 "bakery": ("#fdf7f1","#ffffff","#b8516f","#e3a35a","#3b2a25","'Fraunces',serif"),
 "beauty": ("#fbf6f3","#ffffff","#a5506a","#c9a27e","#2f2427","'Playfair Display',serif"),
 "barber": ("#111316","#1b1e23","#c8a165","#8a6b3e","#f2efe9","'Oswald',sans-serif"),
 "auto":   ("#0c0e12","#161a20","#e63946","#f1c40f","#f1f3f6","'Oswald',sans-serif"),
 "home":   ("#f3f7f1","#ffffff","#2f7d4a","#9cc36b","#1f2a22","'Poppins',sans-serif"),
 "retail": ("#f7f4ef","#ffffff","#1f3a5f","#c79a3b","#1d2430","'Playfair Display',serif"),
 "service":("#f5f7fb","#ffffff","#3157d5","#22b8cf","#1a2033","'Poppins',sans-serif"),
}
FONTS = "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Inter:wght@400;500;600;700&family=Oswald:wght@500;700&family=Playfair+Display:wght@600;800&family=Poppins:wght@500;700&display=swap"
e = lambda s: html.escape(str(s or ""), quote=True)
tel = lambda p: "".join(c for c in p if c.isdigit() or c == "+")
STAR = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8L10 14.9l-5.2 2.7 1-5.8L1.5 7.7l5.9-.8z"/></svg>'
ICONS = {
 "phone": '<svg viewBox="0 0 24 24"><path d="M6.6 10.8a15.1 15.1 0 006.6 6.6l2.2-2.2a1 1 0 011-.25 11.4 11.4 0 003.6.6 1 1 0 011 1V20a1 1 0 01-1 1A17 17 0 013 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.45.6 3.6a1 1 0 01-.25 1z"/></svg>',
 "clock": '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 100 20 10 10 0 000-20zm1 10.4l3.5 2.1-.8 1.3L11 13V7h2z"/></svg>',
 "pin":   '<svg viewBox="0 0 24 24"><path d="M12 2a7 7 0 00-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 00-7-7zm0 9.5a2.5 2.5 0 110-5 2.5 2.5 0 010 5z"/></svg>',
 "mail":  '<svg viewBox="0 0 24 24"><path d="M20 4H4a2 2 0 00-2 2v12a2 2 0 002 2h16a2 2 0 002-2V6a2 2 0 00-2-2zm0 4l-8 5-8-5V6l8 5 8-5z"/></svg>',
 "check": '<svg viewBox="0 0 24 24"><path d="M9 16.2l-3.5-3.5L4 14.2l5 5 11-11-1.4-1.4z"/></svg>',
}

# --- color contrast (WCAG AA 4.5:1 for normal text) ---
def _lum(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True); return (la + .05) / (lb + .05)
def _mix(h, t, k):  # move color h toward t by k (0..1)
    h, t = h.lstrip("#"), t.lstrip("#")
    return "#" + "".join(f"{round(int(h[i:i+2],16)*(1-k)+int(t[i:i+2],16)*k):02x}" for i in (0, 2, 4))
def readable(fg, *bgs, ratio=4.5):
    """fg nudged darker or lighter until it reaches `ratio` against every bg."""
    dark_bg = max(_lum(b) for b in bgs) < .2
    for i in range(41):
        c = _mix(fg, "#ffffff" if dark_bg else "#000000", i / 40)
        if all(contrast(c, b) >= ratio for b in bgs): return c
    return "#ffffff" if dark_bg else "#000000"
def on_white(c, ratio=4.5):  # darken a fill color until white text on it passes
    for i in range(41):
        x = _mix(c, "#000000", i / 40)
        if contrast(x, "#ffffff") >= ratio: return x
    return "#000000"

ASOF = "December 2026"

def photo_source(d):
    hosts = " ".join(d.get("photos", []))
    src = [n for k, n in (("googleusercontent", "Google Maps listing"), ("instagram", "Instagram page"), ("fbcdn", "Facebook page"), ("chowly", "online ordering page")) if k in hosts]
    return "".join(src) if len(src) < 2 else ", ".join(src[:-1]) + " and " + src[-1]

def photos(d, slug):
    out = []
    for i, src in enumerate(d.get("photos", []), 1):
        local = os.path.join(ROOT, slug, "img", f"{i}.jpg")
        out.append(f"img/{i}.jpg" if os.path.exists(local) else src)
    if d.get("use"):  # optional: photo numbers to show, in order (first = hero)
        out = [out[i-1] for i in d["use"] if 0 < i <= len(out)]
    return out

NEON_CSS = """
.hero h1{font-family:'Bungee',sans-serif;font-weight:400;line-height:1.05;color:#fff;text-shadow:0 0 6px #fff,0 0 18px var(--ac),0 0 42px var(--ac),0 0 80px var(--ac);animation:flick 6s infinite}
@keyframes flick{0%,18%,22%,25%,53%,57%,100%{opacity:1}20%,24%,55%{opacity:.55}}
.hero .eyebrow{color:var(--ac2);text-shadow:0 0 12px var(--ac2)}
header.hero:after{background:radial-gradient(900px 500px at 80% 10%,color-mix(in srgb,var(--ac) 35%,transparent),transparent 70%),linear-gradient(180deg,rgba(8,4,20,.55) 0%,rgba(8,4,20,.25) 35%,rgba(8,4,20,.92) 100%)}
header.hero:before{content:"";position:absolute;inset:0;z-index:1;pointer-events:none;background-image:radial-gradient(1.5px 1.5px at 12% 18%,#fff,transparent),radial-gradient(1px 1px at 32% 8%,#fff,transparent),radial-gradient(1.5px 1.5px at 58% 22%,#fff,transparent),radial-gradient(1px 1px at 76% 12%,#fff,transparent),radial-gradient(1.5px 1.5px at 90% 30%,#fff,transparent),radial-gradient(1px 1px at 45% 35%,#fff,transparent);animation:twinkle 4s ease-in-out infinite alternate}
@keyframes twinkle{from{opacity:.25}to{opacity:.9}}
h2{text-shadow:0 0 24px color-mix(in srgb,var(--ac) 40%,transparent)}
.kicker{color:var(--ac2);text-shadow:0 0 10px color-mix(in srgb,var(--ac2) 60%,transparent)}
.card{background:linear-gradient(160deg,color-mix(in srgb,var(--ac) 7%,var(--bg)),var(--bg))}
.card:hover{box-shadow:0 0 0 1px var(--ac),0 0 28px -4px var(--ac);transform:translateY(-5px) rotate(-.4deg)}
.btn{box-shadow:0 0 22px -6px var(--ac)}.btn:hover{box-shadow:0 0 34px -2px var(--ac)}
.mtab.on,.ocard:hover{box-shadow:0 0 22px -2px var(--ac)}
.gi{position:relative}.gi:after{content:"";position:absolute;inset:0;border-radius:16px;transition:box-shadow .4s}.gi:hover:after{box-shadow:inset 0 0 0 2px var(--ac2),0 0 30px var(--ac)}
.band{background:linear-gradient(120deg,var(--ac),#7a1fa2,var(--ac2));background-size:300% 300%}
.band h2{font-family:'Bungee',sans-serif;font-weight:400}
"""

def initials(name):
    w = [x for x in re.split(r"[\s&.'-]+", name) if x and x[0].isalnum()]
    return "".join(x[0] for x in w[:2]).upper()

def build(path):
    d = json.load(open(path)); slug = d["slug"]
    write_legal(d)  # privacy, terms, cookies, (refunds), accessibility pages for every site
    if d.get("custom"): return slug + " (custom page kept; legal pages written)"  # hand-built index.html lives in <slug>/
    bg, sf, ac, ac2, tx, hf = THEMES.get(d.get("theme", "service"), THEMES["service"])
    if d.get("colors"):  # optional brand colors: {"ac": "#hex", "ac2": "#hex"}
        ac = d["colors"].get("ac", ac); ac2 = d["colors"].get("ac2", ac2)
    acb = on_white(ac)                  # fills with white text: buttons, stats, band
    act = readable(ac, bg, sf)          # accent used as text on page backgrounds
    ac2t = readable(ac2, bg, sf)
    neon = d.get("style") == "neon"
    if neon: hf = "'Bungee',sans-serif"
    logo = "img/logo.png" if os.path.exists(os.path.join(ROOT, slug, "img", "logo.png")) else d.get("logo", "")
    dark = bg[1] in "01"
    mu = "rgba(255,255,255,.7)" if dark else "rgba(0,0,0,.62)"
    ln = "rgba(255,255,255,.1)" if dark else "rgba(0,0,0,.08)"
    ph = photos(d, slug); hero = ph[0] if ph else ""
    name = d["name"]; phone = d.get("phone", "")
    is_menu = d.get("theme") in ("food", "bakery")
    menu_label = "Menu" if is_menu else "Services"

    ctas = []
    if phone: ctas.append(f'<a class="btn" href="tel:{tel(phone)}">{ICONS["phone"]}Call {e(phone)}</a>')
    for c in d.get("ctas", []): ctas.append(f'<a class="btn ghost" href="{e(c["url"])}" target="_blank" rel="noopener">{e(c["label"])}</a>')
    if not ctas and d.get("email"): ctas.append(f'<a class="btn" href="mailto:{e(d["email"])}">{ICONS["mail"]}Email us</a>')

    nav = [("about", "About")]
    secs = []
    # stats
    if d.get("stats"):
        st = "".join(f'<div class="stat rv"><b data-count="{e(s["n"])}">{e(s["n"])}</b><span>{e(s["label"])}</span></div>' for s in d["stats"])
        rated = any(re.search(r"(?i)google|facebook|review|rating|recommend", s["label"]) for s in d["stats"])
        secs.append(f'<section class="stats"><div class="wrap statgrid">{st}</div>' + (f'<p class="asof">Ratings and review counts as of {ASOF}.</p>' if rated else '') + '</section>')
    # order options (pickup / delivery / call)
    if d.get("order"):
        oc = "".join(f'<a class="ocard rv" style="--d:{i*90}ms" href="{e(o["url"])}"{"" if o["url"].startswith("tel:") else " target=\"_blank\" rel=\"noopener\""}><span class="oico">{e(o.get("icon",""))}</span><h3>{e(o["title"])}</h3><p>{e(o.get("text",""))}</p><span class="ogo">{e(o.get("label","Go"))} →</span></a>' for i, o in enumerate(d["order"]))
        nav.insert(0, ("order", "Order"))
        secs.append(f'<section id="order"><div class="wrap"><p class="kicker rv">Order</p><h2 class="rv">{e(d.get("order_title","How do you want it?"))}</h2><div class="ogrid">{oc}</div></div></section>')
    # about
    why = "".join(f'<li class="rv">{ICONS["check"]}<span>{e(w)}</span></li>' for w in d.get("why", []))
    aimg = ph[1] if len(ph) > 1 else hero
    secs.append(f'''<section id="about"><div class="wrap two">
<div><p class="kicker rv">About</p><h2 class="rv">{e(d.get("about_title","Who we are"))}</h2><p class="lead rv">{e(d.get("about",""))}</p>{f'<ul class="why">{why}</ul>' if why else ''}</div>
{f'<div class="aboutpic rv"><img src="{e(aimg)}" alt="{e(d.get("about_alt") or ("Photo of " + name))}" loading="lazy"><div class="badge">{e(d.get("badge", d.get("eyebrow","").split("·")[0].strip()))}</div></div>' if aimg else f'<div class="aboutpic mono rv"><span>{e(initials(name))}</span></div>'}
</div></section>''')
    # pizza layers (exploded view) + toppings-drop animation. layers[{name,text}] top to bottom (max 4): toppings, cheese, sauce, dough
    if d.get("layers"):
        L = d["layers"][:4]
        kinds = ["top", "cheese", "sauce", "dough"][-len(L):]
        disks = "".join(f'<div class="lz lz-{k}" style="--i:{i}"><div class="disk"></div></div>' for i, k in enumerate(kinds))
        labs = "".join(f'<div class="ll" style="--i:{i}"><b>{e(x["name"])}</b><span>{e(x.get("text",""))}</span></div>' for i, x in enumerate(L))
        pcs = [("pep",30,32),("pep",62,26),("pep",48,52),("pep",26,62),("pep",68,64),("pep",44,78),("grn",40,20),("grn",76,44),("grn",20,44),("grn",58,72),("oli",52,36),("oli",34,46),("oli",64,52),("oli",40,64),("mush",72,30),("mush",28,30),("mush",54,86)]
        drop = "".join(f'<i class="pc {k}" style="left:{x}%;top:{y}%;--i:{i}"></i>' for i, (k, x, y) in enumerate(pcs))
        secs.append(f'''<section id="layers" class="alt"><div class="wrap"><p class="kicker rv">Made from scratch</p><h2 class="rv">{e(d.get("layers_title","What goes into every pie"))}</h2>
<div class="layers rv" style="--n:{len(L)}"><div class="stack">{disks}</div><div class="labels">{labs}</div></div>
<div class="dropwrap"><div class="dropp rv"><div class="dp">{drop}</div></div><div><p class="kicker rv">Built to order</p><h2 class="rv">{e(d.get("drop_title","Topped fresh, one piece at a time"))}</h2><p class="lead rv">{e(d.get("drop_text",""))}</p></div></div></div></section>''')
    # menu / services
    if d.get("menu"):
        nav.append(("menu", menu_label))
        groups = []; tabbed = len(d["menu"]) >= 4
        for gi, grp in enumerate(d["menu"]):
            items = "".join(f'<div class="card rv" style="--d:{i%6*70}ms"><div class="ct"><h3>{e(it["name"])}</h3>' + (f'<span class="price">{e(it["price"])}</span>' if it.get("price") else "") + '</div>' + (f'<p>{e(it["desc"])}</p>' if it.get("desc") else "") + ('<div class="sizes">' + "".join(f'<span><small>{e(z["s"])}</small>{e(z["p"])}</span>' for z in it["sizes"]) + '</div>' if it.get("sizes") else "") + '</div>' for i, it in enumerate(grp["items"]))
            groups.append(f'<div class="grp{" on" if gi==0 else ""}" data-g="{gi}"><p class="kicker rv">{e(grp.get("kicker", menu_label))}</p><h2 class="rv">{e(grp["title"])}</h2><div class="cards">{items}</div>' + (f'<p class="note rv">{e(grp["note"])}</p>' if grp.get("note") else "") + '</div>')
        tabs = ""
        if tabbed:
            tabs = '<div class="mtabs">' + "".join(f'<button class="mtab{" on" if gi==0 else ""}" data-g="{gi}" type="button" aria-pressed="{"true" if gi==0 else "false"}">{e(grp.get("tab", grp["title"]))}</button>' for gi, grp in enumerate(d["menu"])) + '</div>'
        secs.append(f'<section id="menu" class="alt{" tabbed" if tabbed else ""}"><div class="wrap">{f'<p class="kicker rv">{menu_label}</p><h2 class="rv">{e(d.get("menu_title","Our menu"))}</h2>' if tabbed else ''}{tabs}{"".join(groups)}{f'<div class="ctas center rv" style="margin-top:34px"><a class="btn" href="{e(d["order_url"])}" target="_blank" rel="noopener">Order online now</a>' + (f'<a class="btn ghost" href="tel:{tel(phone)}">{ICONS["phone"]}Call {e(phone)}</a>' if phone else '') + '</div>' if d.get("order_url") else ''}</div></section>')
    # gallery
    if len(ph) > 1:
        nav.append(("gallery", "Gallery"))
        g = "".join(f'<button class="gi rv" style="--d:{i%4*80}ms" data-src="{e(p)}" aria-label="Open photo {i+1}"><img src="{e(p)}" alt="{e((d.get("alts") or {}).get(str(i+2)) or f"{name}: photo {i+1}")}" loading="lazy"></button>' for i, p in enumerate(ph[1:13]))
        secs.append(f'<section id="gallery"><div class="wrap"><p class="kicker rv">Gallery</p><h2 class="rv">{e(d.get("gallery_title","See the work"))}</h2><div class="gallery">{g}</div></div></section>')
    # reviews
    if d.get("reviews"):
        nav.append(("reviews", "Reviews"))
        # honest reviews: no star icons per quote (we don't know each one's stars), source named, rating dated
        head = ""
        if d.get("rating"):
            head = f'<div class="rating rv"><span class="big">{e(d["rating"])}</span><span class="stars">{STAR}</span><span>{e(d.get("review_count",""))} · as of {ASOF}</span></div>'
        r = "".join(f'<figure class="rev{" on" if i==0 else ""}"><blockquote>“{e(x["text"])}”</blockquote><figcaption>{e(x.get("src",""))}</figcaption></figure>' for i, x in enumerate(d["reviews"]))
        dots = "".join(f'<button class="dot{" on" if i==0 else ""}" aria-label="Show review {i+1}"{" aria-current=\"true\"" if i==0 else ""}></button>' for i in range(len(d["reviews"])))
        rl = f' <a href="{e(d["reviews_url"])}" target="_blank" rel="noopener">Read all reviews</a>' if d.get("reviews_url") else ""
        secs.append(f'<section id="reviews" class="alt"><div class="wrap narrow center"><p class="kicker rv">Reviews</p><h2 class="rv">What people say</h2>{head}<div class="slider rv">{r}</div><div class="dots">{dots}</div><p class="note rv">Short excerpts from real public reviews, some shortened. Source shown under each.{rl}</p></div></section>')
    # faq
    if d.get("faq"):
        f = "".join(f'<details class="rv"><summary>{e(x["q"])}</summary><p>{e(x["a"])}</p></details>' for x in d["faq"])
        secs.append(f'<section id="faq"><div class="wrap narrow"><p class="kicker rv">FAQ</p><h2 class="rv">Good to know</h2><div class="faq">{f}</div></div></section>')
    # CTA band
    secs.append(f'<section class="band"><div class="wrap center"><h2 class="rv">{e(d.get("band_title", "Ready when you are"))}</h2><p class="rv">{e(d.get("band_text", "Call, text or message us. We usually reply fast."))}</p><div class="ctas center rv">{"".join(ctas)}</div></div></section>')
    # visit
    nav.append(("visit", "Contact"))
    info = []
    if d.get("hours"):
        info.append(f'<div class="box rv"><h3>{ICONS["clock"]}Hours</h3>' + "".join(f'<p class="hr"><b>{e(k)}</b><span>{e(v)}</span></p>' for k, v in d["hours"]) + '</div>')
    loc = d.get("address") or d.get("area")
    if loc:
        info.append(f'<div class="box rv"><h3>{ICONS["pin"]}{"Find us" if d.get("address") else "Service area"}</h3><p>{e(loc)}</p>' +
                    (f'<p><a href="https://maps.google.com/?q={e(d["address"])}" target="_blank" rel="noopener">Get directions →</a></p>' if d.get("address") else "") + '</div>')
    cont = []
    if phone: cont.append(f'<p><a href="tel:{tel(phone)}">{e(phone)}</a></p>')
    if d.get("email"): cont.append(f'<p><a href="mailto:{e(d["email"])}">{e(d["email"])}</a></p>')
    for s in d.get("social", []): cont.append(f'<p><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["label"])}</a></p>')
    if cont: info.append(f'<div class="box rv"><h3>{ICONS["mail"]}Contact</h3>' + "".join(cont) + '</div>')
    mq = d.get("map_query") or d.get("address") or d.get("area", "")
    # map loads only after a tap: no Google cookies until the visitor asks for the map
    mapf = f'<div class="map rv"><button class="mapbtn" type="button" data-src="https://maps.google.com/maps?q={e(mq)}&amp;z={14 if d.get("address") else 11}&amp;output=embed">{ICONS["pin"]}<span>Show map<small>Loads Google Maps</small></span></button></div>' if mq else ""
    secs.append(f'<section id="visit"><div class="wrap"><p class="kicker rv">Visit</p><h2 class="rv">{e(d.get("visit_title","Get in touch"))}</h2><div class="info">{"".join(info)}</div>{mapf}</div></section>')

    tk = "".join(f'<span>{e(t)}</span><span>✦</span>' for t in d.get("ticker", []))
    ticker = f'<div class="ticker" aria-hidden="true"><div>{tk}{tk}{tk}{tk}</div></div>' if tk else ""
    schema = ""
    if d.get("address") and d.get("theme") == "food":  # local SEO: Restaurant schema (demo itself stays noindex)
        dn = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
        sj = {"@context":"https://schema.org","@type":"Restaurant","name":name,"telephone":phone,"address":d["address"],
              "servesCuisine":d.get("cuisine","Pizza"),"priceRange":d.get("price_range","$$"),"url":d.get("website","")}
        if d.get("open_hours"):
            sj["openingHoursSpecification"]=[{"@type":"OpeningHoursSpecification","dayOfWeek":dn[i],"opens":f"{o%24:02d}:00","closes":f"{c%24:02d}:00"} for i,(o,c) in enumerate(d["open_hours"])]
        if d.get("rating"): sj["aggregateRating"]={"@type":"AggregateRating","ratingValue":d["rating"],"reviewCount":re.sub(r"\D","",str(d.get("review_count","")) or "0")}
        sj = {k:v for k,v in sj.items() if v}
        schema = '<script type="application/ld+json">' + json.dumps(sj).replace("</","<\\/") + '</script>\n'
    navl = "".join(f'<a href="#{k}">{v}</a>' for k, v in nav)
    chips = "".join(f'<span>{e(c)}</span>' for c in d.get("highlights", []))
    call = f'<a class="fab" href="tel:{tel(phone)}" aria-label="Call {e(name)}">{ICONS["phone"]}</a>' if phone else ""
    page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(name)} | Demo website preview</title><meta name="robots" content="noindex,nofollow">
{schema}<meta name="description" content="Demo website preview for {e(name)}, made by Farq LLC. Not the official site.">
<meta property="og:title" content="{e(name)}: demo website preview"><meta property="og:description" content="{e(d.get('tagline',''))}">
{f'<meta property="og:image" content="{e(hero)}">' if hero else ''}
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="{FONTS}" rel="stylesheet">{'<link href="https://fonts.googleapis.com/css2?family=Bungee&display=swap" rel="stylesheet">' if neon else ''}
<style>
:root{{--bg:{bg};--sf:{sf};--ac:{acb};--acx:{ac};--act:{act};--ac2:{ac2};--ac2t:{ac2t};--tx:{tx};--mu:{mu};--ln:{ln};--hf:{hf};--r:18px}}
*{{box-sizing:border-box;margin:0;padding:0}}html{{scroll-behavior:smooth;scroll-padding-top:110px}}
body{{background:var(--bg);color:var(--tx);font:16px/1.65 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:hidden}}
a{{color:var(--act)}}
.skip{{position:absolute;left:12px;top:-60px;z-index:100;background:#fff;color:#111;padding:10px 16px;border-radius:10px;font-weight:700}}.skip:focus{{top:12px}}
a:focus-visible,button:focus-visible,summary:focus-visible{{outline:3px solid var(--act);outline-offset:3px;border-radius:6px}}
.hero a:focus-visible,nav.top a:focus-visible,nav.top button:focus-visible,.band a:focus-visible{{outline-color:#fff}}img{{display:block;max-width:100%}}svg{{width:18px;height:18px;fill:currentColor;flex:none}}
.demo{{background:#111;color:#eee;font-size:12.5px;text-align:center;padding:7px 14px}}.demo b{{color:#ffd166}}
.wrap{{max-width:1120px;margin:0 auto;padding:0 22px}}.narrow{{max-width:820px}}.center{{text-align:center}}
nav.top{{position:sticky;top:0;z-index:20;transition:background .35s,box-shadow .35s,backdrop-filter .35s}}
nav.top .wrap{{display:flex;align-items:center;gap:22px;height:68px}}
nav.top .logo{{font-family:var(--hf);font-weight:800;font-size:21px;color:#fff;text-decoration:none;margin-right:auto;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
nav.top .links a{{color:#fff;text-decoration:none;font-weight:500;font-size:15px;margin-left:22px;opacity:.9}}
nav.top .links a:hover{{opacity:1;text-decoration:underline}}
nav.top .navcall{{background:var(--ac);color:#fff;padding:9px 16px;border-radius:99px;text-decoration:none;font-weight:600;font-size:14px;white-space:nowrap}}
nav.top.solid{{background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);box-shadow:0 1px 0 var(--ln)}}
nav.top.solid .logo,nav.top.solid .links a{{color:var(--tx)}}
.burger{{display:none;background:none;border:0;color:inherit;cursor:pointer}}.burger span{{display:block;width:24px;height:2px;background:#fff;margin:5px 0;transition:.3s}}
nav.top.solid .burger span{{background:var(--tx)}}
header.hero{{position:relative;min-height:calc(100vh - 30px);margin-top:-68px;display:flex;align-items:flex-end;color:#fff;overflow:hidden;background:#111}}
.hero .bgimg{{position:absolute;inset:-4%;background:center/cover no-repeat;animation:kb 22s ease-in-out infinite alternate}}
@keyframes kb{{from{{transform:scale(1)}}to{{transform:scale(1.12) translate(-1.5%,-1.5%)}}}}
header.hero:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.45) 0%,rgba(0,0,0,.15) 35%,rgba(0,0,0,.82) 100%)}}
header.hero.noimg{{background:radial-gradient(1200px 600px at 10% 10%,var(--ac2),transparent 60%),radial-gradient(900px 700px at 90% 80%,var(--ac),transparent 60%),#15151a}}
header.hero.noimg .blob{{position:absolute;width:520px;height:520px;border-radius:50%;filter:blur(70px);opacity:.55;background:var(--ac);animation:float 14s ease-in-out infinite}}
header.hero.noimg .blob.b2{{background:var(--ac2);right:-120px;top:10%;animation-delay:-6s}}
@keyframes float{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(80px,-60px) scale(1.15)}}}}
.hero .wrap{{position:relative;z-index:2;padding-bottom:80px;width:100%}}
.hero .eyebrow{{text-transform:uppercase;letter-spacing:.2em;font-size:13px;opacity:.9}}
.hero h1{{font-family:var(--hf);font-size:clamp(44px,8vw,96px);line-height:1;margin:12px 0 16px;letter-spacing:-.01em}}
.hero p.tag{{font-size:clamp(18px,2.4vw,23px);max-width:680px;opacity:.94}}
.in{{opacity:0;transform:translateY(26px);animation:up .9s cubic-bezier(.2,.7,.2,1) forwards;animation-delay:var(--d,0s)}}
@keyframes up{{to{{opacity:1;transform:none}}}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}}.chips span{{background:rgba(255,255,255,.14);backdrop-filter:blur(8px);border:1px solid rgba(255,255,255,.28);padding:6px 13px;border-radius:99px;font-size:14px}}
.ctas{{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}}.ctas.center{{justify-content:center}}
.btn{{display:inline-flex;align-items:center;gap:9px;background:var(--ac);color:#fff;text-decoration:none;padding:15px 24px;border-radius:14px;font-weight:600;transition:transform .25s,box-shadow .25s}}
.btn:hover{{transform:translateY(-3px);box-shadow:0 12px 30px -10px var(--ac)}}
.btn.ghost{{background:rgba(255,255,255,.08);border:1.5px solid currentColor;color:inherit}}
.scroll{{position:absolute;left:50%;bottom:22px;z-index:2;width:26px;height:42px;border:2px solid rgba(255,255,255,.7);border-radius:20px}}
.scroll:after{{content:"";position:absolute;left:50%;top:8px;width:4px;height:8px;margin-left:-2px;background:#fff;border-radius:2px;animation:sc 1.8s infinite}}
@keyframes sc{{0%{{opacity:0;transform:translateY(0)}}40%{{opacity:1}}100%{{opacity:0;transform:translateY(14px)}}}}
section{{padding:96px 0}}section.alt{{background:var(--sf)}}
.kicker{{color:var(--act);text-transform:uppercase;letter-spacing:.18em;font-size:13px;font-weight:700}}
h2{{font-family:var(--hf);font-size:clamp(32px,4.4vw,50px);line-height:1.08;margin:8px 0 28px}}
.lead{{font-size:19px;color:var(--mu)}}
.rv{{opacity:0;transform:translateY(30px);transition:opacity .8s cubic-bezier(.2,.7,.2,1),transform .8s cubic-bezier(.2,.7,.2,1);transition-delay:var(--d,0ms)}}
.rv.seen{{opacity:1;transform:none}}
.stats{{padding:0;background:var(--ac);color:#fff}}.statgrid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));text-align:center}}
.stat{{padding:34px 10px}}.stat b{{display:block;font-family:var(--hf);font-size:42px;line-height:1}}.stat span{{font-size:14px}}
.two{{display:grid;grid-template-columns:1.1fr .9fr;gap:56px;align-items:center}}
.why{{list-style:none;margin-top:24px;display:grid;gap:12px}}.why li{{display:flex;gap:12px;align-items:flex-start}}.why svg{{color:var(--act);margin-top:4px}}
.aboutpic{{position:relative}}.aboutpic img{{border-radius:24px;aspect-ratio:4/5;object-fit:cover;width:100%;box-shadow:0 30px 60px -30px rgba(0,0,0,.5)}}
.aboutpic .badge{{position:absolute;left:-18px;bottom:28px;background:var(--ac);color:#fff;padding:12px 18px;border-radius:14px;font-weight:600;box-shadow:0 14px 30px -12px rgba(0,0,0,.5)}}
.aboutpic.mono{{aspect-ratio:1;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,var(--ac),var(--ac2));animation:float 12s ease-in-out infinite}}
.aboutpic.mono span{{font-family:var(--hf);font-size:120px;color:#fff;opacity:.9}}
.grp+.grp{{margin-top:70px}}
.layers{{display:grid;grid-template-columns:1.1fr 1fr;gap:40px;align-items:center;margin-top:10px}}
.stack{{position:relative;height:calc(var(--n)*105px + 200px);perspective:1000px}}
.lz{{position:absolute;left:50%;top:50%;width:300px;height:300px;margin:-150px 0 0 -150px;transform:rotateX(64deg) translateZ(0);transform-style:preserve-3d;transition:transform 1.3s cubic-bezier(.2,.8,.2,1.15);transition-delay:calc((3 - var(--i))*.18s)}}
.layers.seen .lz{{transform:rotateX(64deg) translateZ(calc(((var(--n) - 1)/2 - var(--i))*-1*-110px))}}
.disk{{width:100%;height:100%;border-radius:50%;animation:rot 30s linear infinite}}@keyframes rot{{to{{transform:rotate(360deg)}}}}
.lz-dough .disk{{background:radial-gradient(circle,#f3d19c 0 62%,#d9a35a 67%,#b9782f 73%,#8f5520 74%,transparent 75%);box-shadow:0 40px 60px -20px rgba(0,0,0,.7)}}
.lz-sauce .disk{{background:radial-gradient(circle,#c8321f 0 56%,#a3241a 64%,transparent 66%);filter:drop-shadow(0 0 22px rgba(220,50,31,.55))}}
.lz-cheese .disk{{background:radial-gradient(circle at 35% 40%,#fff6cf 0 9%,transparent 10%),radial-gradient(circle at 62% 62%,#fff6cf 0 8%,transparent 9%),radial-gradient(circle at 60% 30%,#ffeaa6 0 7%,transparent 8%),radial-gradient(circle,#ffd65c 0 58%,#f2b93b 62%,transparent 64%)}}
.lz-top .disk{{background:radial-gradient(circle at 30% 35%,#b3261e 0 7%,transparent 7.5%),radial-gradient(circle at 65% 30%,#b3261e 0 7%,transparent 7.5%),radial-gradient(circle at 50% 55%,#b3261e 0 7%,transparent 7.5%),radial-gradient(circle at 28% 66%,#b3261e 0 7%,transparent 7.5%),radial-gradient(circle at 70% 66%,#b3261e 0 7%,transparent 7.5%),radial-gradient(circle at 45% 20%,#3f9b3a 0 3.5%,transparent 4%),radial-gradient(circle at 78% 48%,#3f9b3a 0 3.5%,transparent 4%),radial-gradient(circle at 22% 48%,#3f9b3a 0 3.5%,transparent 4%),radial-gradient(circle at 55% 80%,#222 0 3%,transparent 3.5%),radial-gradient(circle at 40% 45%,#222 0 3%,transparent 3.5%)}}
.labels{{display:grid;gap:18px}}.ll{{border-left:3px solid var(--ac);padding:6px 0 6px 18px;opacity:0;transform:translateX(30px);transition:opacity .8s,transform .8s;transition-delay:calc(.5s + var(--i)*.2s)}}
.layers.seen .ll{{opacity:1;transform:none}}.ll b{{display:block;font-family:var(--hf);font-size:21px;margin-bottom:4px}}.ll span{{color:var(--mu)}}
.dropwrap{{display:grid;grid-template-columns:1fr 1.1fr;gap:50px;align-items:center;margin-top:60px}}
.dropp{{display:grid;place-items:center;padding:30px 0}}
.dp{{position:relative;width:min(340px,78vw);aspect-ratio:1;border-radius:50%;background:radial-gradient(circle at 38% 42%,#fff6cf 0 6%,transparent 7%),radial-gradient(circle at 64% 60%,#fff6cf 0 6%,transparent 7%),radial-gradient(circle,#ffd65c 0 56%,#e9a83a 60%,#c8321f 63%,#d9a35a 66%,#b9782f 72%,#8f5520 73%,transparent 74%);box-shadow:0 30px 60px -20px rgba(0,0,0,.7),0 0 60px -10px var(--ac)}}
.pc{{position:absolute;display:block;transform:translate(-50%,-50%);opacity:0;animation:drop 10s cubic-bezier(.3,.6,.4,1) infinite;animation-delay:calc(var(--i)*.28s)}}
.pc.pep{{width:15%;aspect-ratio:1;border-radius:50%;background:radial-gradient(circle at 35% 35%,#d8423a,#9e1f18 70%);box-shadow:inset 0 0 0 2px rgba(0,0,0,.15)}}
.pc.grn{{width:11%;height:3.2%;border-radius:40%;background:#3f9b3a;border:2px solid #2d7a2a}}
.pc.oli{{width:6.5%;aspect-ratio:1;border-radius:50%;background:radial-gradient(circle,transparent 0 30%,#1d1d1d 33%)}}
.pc.mush{{width:10%;height:7%;border-radius:50% 50% 20% 20%;background:#c9b39a;box-shadow:inset 0 -3px 0 #a08a70}}
@keyframes drop{{0%{{opacity:0;transform:translate(-50%,-420%) scale(1.6) rotate(-40deg)}}6%{{opacity:1}}10%{{transform:translate(-50%,-50%) scale(1) rotate(0)}}12%{{transform:translate(-50%,-62%) scale(1.04)}}14%,86%{{opacity:1;transform:translate(-50%,-50%) scale(1)}}94%,100%{{opacity:0;transform:translate(-50%,-50%) scale(.6)}}}}
@media(max-width:860px){{.layers,.dropwrap{{grid-template-columns:1fr}}.lz{{width:240px;height:240px;margin:-120px 0 0 -120px}}.stack{{height:calc(var(--n)*80px + 180px)}}.layers.seen .lz{{transform:rotateX(64deg) translateZ(calc(((var(--n) - 1)/2 - var(--i))*85px))}}}}
.mtabs{{position:sticky;top:64px;z-index:5;display:flex;gap:8px;overflow-x:auto;padding:12px 0;margin:-6px 0 26px;background:var(--sf);scrollbar-width:none}}.mtabs::-webkit-scrollbar{{display:none}}
.mtab{{flex:none;border:1px solid var(--ln);background:var(--bg);color:var(--tx);padding:10px 18px;border-radius:99px;font:600 14.5px Inter,sans-serif;cursor:pointer;transition:background .25s,color .25s,transform .25s}}
.mtab:hover{{transform:translateY(-2px);border-color:var(--ac)}}.mtab.on{{background:var(--ac);border-color:var(--ac);color:#fff}}
.tabbed .grp{{display:none;margin:0}}.tabbed .grp.on{{display:block;animation:up .5s cubic-bezier(.2,.7,.2,1)}}.tabbed .grp .kicker{{display:none}}.tabbed .grp h2{{font-size:clamp(24px,3vw,32px)}}
.sizes{{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}}.sizes span{{display:inline-flex;align-items:baseline;gap:6px;padding:6px 12px;border-radius:10px;background:color-mix(in srgb,var(--ac) 14%,transparent);color:var(--tx);font-weight:700;font-size:14.5px}}.sizes small{{color:var(--ac2t);font-size:12px;font-weight:800;letter-spacing:.05em}}
@media(min-width:861px){{.mtabs{{flex-wrap:wrap}}}}
.tabbed .grp .card,.tabbed .grp .rv{{opacity:1;transform:none}}
nav.top .logo img{{height:50px;width:auto;display:block}}
.ogrid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}}
.ocard{{display:block;text-decoration:none;color:var(--tx);background:var(--sf);border:1px solid var(--ln);border-radius:22px;padding:30px 26px;transition:transform .3s,box-shadow .3s,border-color .3s}}
.ocard:hover{{transform:translateY(-6px);border-color:var(--ac);box-shadow:0 20px 44px -24px var(--ac)}}.ocard h3{{font-size:24px;margin:12px 0 6px}}.ocard p{{color:var(--mu)}}
.oico{{font-size:40px;display:inline-block;animation:bob 3s ease-in-out infinite}}.ocard:nth-child(2) .oico{{animation-delay:-1s}}.ocard:nth-child(3) .oico{{animation-delay:-2s}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-6px)}}}}.ogo{{display:inline-block;margin-top:16px;font-weight:700;color:var(--act)}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}}
.card{{padding:22px 22px;border:1px solid var(--ln);border-radius:var(--r);background:var(--bg);transition:transform .3s,box-shadow .3s,border-color .3s,opacity .8s}}
.card:hover{{transform:translateY(-5px);box-shadow:0 18px 40px -22px rgba(0,0,0,.45);border-color:var(--ac)}}
.ct{{display:flex;justify-content:space-between;gap:14px;align-items:baseline}}.card h3{{font-size:17.5px}}.card p{{color:var(--mu);font-size:14.5px;margin-top:4px}}
.price{{font-weight:700;color:var(--act);white-space:nowrap}}.note{{margin-top:18px;color:var(--mu);font-size:14px}}
.gallery{{columns:3 260px;column-gap:14px}}.gi{{display:block;width:100%;margin:0 0 14px;border:0;padding:0;border-radius:16px;overflow:hidden;cursor:zoom-in;break-inside:avoid;background:none}}
.gi img{{width:100%;transition:transform .6s}}.gi:hover img{{transform:scale(1.06)}}
.lb{{position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.92);display:none;align-items:center;justify-content:center;padding:30px}}.lb.on{{display:flex}}
.lb img{{max-height:90vh;border-radius:12px;animation:up .4s forwards}}.lb button{{position:absolute;top:18px;right:22px;background:none;border:0;color:#fff;font-size:36px;cursor:pointer}}
.rating{{display:flex;justify-content:center;align-items:center;gap:12px;margin:-8px 0 26px;color:var(--mu)}}.rating .big{{font-family:var(--hf);font-size:44px;color:var(--tx)}}
.stars{{display:inline-flex;gap:2px;color:#f5b301}}.stars svg{{width:20px;height:20px}}
.slider{{position:relative;min-height:230px}}
.rev{{position:absolute;inset:0;opacity:0;transform:translateY(14px);transition:opacity .7s,transform .7s;pointer-events:none}}.rev.on{{opacity:1;transform:none;pointer-events:auto}}
.rev blockquote{{font-family:var(--hf);font-size:clamp(22px,3vw,30px);line-height:1.35;margin:14px 0}}.rev figcaption{{color:var(--mu);font-size:14px}}
.dots{{display:flex;justify-content:center;gap:8px;margin-top:10px}}.dot{{width:10px;height:10px;border-radius:50%;border:0;background:var(--ln);cursor:pointer;transition:.3s}}.dot.on{{background:var(--ac);width:28px;border-radius:6px}}
.faq details{{border-bottom:1px solid var(--ln);padding:18px 0}}.faq summary{{font-weight:600;font-size:18px;cursor:pointer;list-style:none;display:flex;justify-content:space-between}}
.faq summary:after{{content:"+";color:var(--act);font-size:24px;transition:transform .3s}}.faq details[open] summary:after{{transform:rotate(45deg)}}.faq p{{color:var(--mu);margin-top:10px}}
.band{{background:linear-gradient(120deg,var(--ac),color-mix(in srgb,var(--ac) 70%,#000));color:#fff;background-size:200% 200%;animation:grad 10s ease infinite}}
@keyframes grad{{0%,100%{{background-position:0% 50%}}50%{{background-position:100% 50%}}}}
.band p{{font-size:19px;opacity:.95;margin-top:-12px}}.band .btn{{background:#fff;color:#111}}.band .btn.ghost{{background:transparent;color:#fff}}
.info{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}}
.box{{background:var(--sf);border:1px solid var(--ln);border-radius:var(--r);padding:26px}}.box h3{{display:flex;gap:10px;align-items:center;margin-bottom:10px}}.box h3 svg{{color:var(--act)}}.box p{{color:var(--mu)}}
.hr{{display:flex;justify-content:space-between;gap:12px;padding:3px 0}}.hr b{{color:var(--tx);font-weight:600}}
.map{{margin-top:22px;border-radius:var(--r);overflow:hidden;border:1px solid var(--ln);height:340px;background:var(--sf)}}
.mapbtn{{width:100%;height:100%;border:0;background:repeating-linear-gradient(45deg,var(--sf),var(--sf) 14px,var(--bg) 14px,var(--bg) 28px);color:var(--tx);font:600 18px Inter,sans-serif;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:12px}}
.mapbtn svg{{width:30px;height:30px;color:var(--act)}}.mapbtn span{{display:flex;flex-direction:column;text-align:left}}.mapbtn small{{font-weight:500;font-size:14px;color:var(--mu)}}
.asof{{text-align:center;font-size:13px;padding:0 0 14px}}.note{{font-size:14px}}
footer .biz{{margin:0 auto 10px}}footer nav.legal{{display:flex;flex-wrap:wrap;justify-content:center;gap:0 18px;margin:8px 0 12px}}footer nav.legal a{{display:inline-flex;align-items:center;min-height:44px;color:var(--tx)}}
footer .credit{{max-width:640px;margin:0 auto 12px;font-size:13px}}.map iframe{{width:100%;height:100%;border:0;filter:{'invert(.9) hue-rotate(180deg)' if dark else 'none'}}}
footer{{padding:46px 0 80px;text-align:center;font-size:14px;color:var(--mu);border-top:1px solid var(--ln)}}
footer .pitch{{max-width:640px;margin:0 auto 14px;font-size:16px;color:var(--tx)}}
.fab{{display:none;position:fixed;right:18px;bottom:18px;z-index:30;width:60px;height:60px;border-radius:50%;background:var(--ac);color:#fff;place-items:center;box-shadow:0 12px 30px -8px rgba(0,0,0,.5);animation:pulse 2.4s infinite}}
.fab svg{{width:26px;height:26px}}@keyframes pulse{{0%{{box-shadow:0 0 0 0 color-mix(in srgb,var(--ac) 60%,transparent)}}70%{{box-shadow:0 0 0 18px transparent}}100%{{box-shadow:0 0 0 0 transparent}}}}
@media(max-width:860px){{.two{{grid-template-columns:1fr}}section{{padding:68px 0}}
 nav.top .links{{position:fixed;top:68px;left:0;right:0;background:var(--bg);display:flex;flex-direction:column;padding:10px 22px 22px;transform:translateY(-130%);transition:transform .35s;box-shadow:0 20px 40px -20px rgba(0,0,0,.4)}}
 nav.top .links a{{color:var(--tx);margin:0;padding:12px 0;border-bottom:1px solid var(--ln)}}nav.top.open .links{{transform:none}}
 .burger{{display:block}}.navcall{{display:none}}.fab{{display:grid}}.aboutpic .badge{{left:12px}}}}
@media(prefers-reduced-motion:reduce){{*,*:before,*:after{{animation:none!important;transition:none!important}}.rv,.in{{opacity:1;transform:none}}}}
{NEON_CSS if neon else ""}{".open{{display:inline-flex;align-items:center;gap:8px;font-weight:700;font-size:14px;letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px}}.open i{{width:10px;height:10px;border-radius:50%;background:#2ecc71;animation:blink 1.6s infinite}}.open.shut i{{background:#e74c3c;animation:none}}@keyframes blink{{0%{{box-shadow:0 0 0 0 rgba(46,204,113,.7)}}70%{{box-shadow:0 0 0 12px rgba(46,204,113,0)}}100%{{box-shadow:0 0 0 0 rgba(46,204,113,0)}}}}" if d.get("open_hours") else ""}
{".ticker{{background:var(--ac);color:#fff;overflow:hidden;white-space:nowrap;padding:14px 0;font-family:var(--hf);font-size:18px;letter-spacing:.06em;position:relative;z-index:2}}.ticker div{{display:inline-block;animation:tick 40s linear infinite}}.ticker span{{margin:0 22px}}.ticker span:nth-child(even){{opacity:.75}}.ticker:hover div{{animation-play-state:paused}}@keyframes tick{{to{{transform:translateX(-50%)}}}}" if d.get("ticker") else ""}
</style></head><body>
<a class="skip" href="#main">Skip to content</a>
<div class="demo"><b>Demo preview</b> made by Rayyan (Farq LLC) for {e(name)}. Not the official site. Info and photos are from {e(name)}'s public pages.</div>
<nav class="top" id="nav"><div class="wrap"><a class="logo" href="#top">{f'<img src="{e(logo)}" alt="{e(name)}">' if logo else e(name)}</a><div class="links" id="navlinks">{navl}</div>
{f'<a class="navcall" href="{e(d["order_url"])}" target="_blank" rel="noopener">Order now</a>' if d.get("order_url") else (f'<a class="navcall" href="tel:{tel(phone)}">Call now</a>' if phone else '')}<button class="burger" aria-label="Menu" aria-expanded="false" aria-controls="navlinks"><span></span><span></span><span></span></button></div></nav>
<header class="hero{'' if hero else ' noimg'}" id="top">{f'<div class="bgimg" style="background-image:url({e(hero)})"></div>' if hero else '<div class="blob"></div><div class="blob b2"></div>'}<div class="wrap">
{'<p class="open in" id="open" style="--d:.05s"><i></i><span>Open</span></p>' if d.get("open_hours") else ''}<p class="eyebrow in" style="--d:.1s">{e(d.get("eyebrow",""))}</p><h1 class="in" style="--d:.25s">{e(name)}</h1><p class="tag in" style="--d:.45s">{e(d.get("tagline",""))}</p>
<div class="chips in" style="--d:.6s">{chips}</div><div class="ctas in" style="--d:.75s">{"".join(ctas)}</div></div><a class="scroll" href="#about" aria-label="Scroll down"></a></header>
{ticker}<main id="main">{"".join(secs)}</main>
<footer><div class="wrap"><p class="pitch">This is a free demo built from {e(name)}'s public info. Like it? Reply to Rayyan's email and it can go live on your own domain, with your Google profile set up too.</p>
<p class="biz"><b>{e(name)}</b>{(" · " + e(loc)) if loc else ""}{(" · " + e(phone)) if phone else ""}{(" · " + e(d["email"])) if d.get("email") else ""}</p>
{footer_links(d)}
{f'<p class="credit">Photos come from {e(name)}\'s public {e(photo_source(d))}, used only for this preview. Before launch they are swapped for photos {e(name)} owns or approves.</p>' if photo_source(d) else ''}<p>Demo by Rayyan · Farq LLC · Kennesaw, GA</p></div></footer>{call}
<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Photo"><button aria-label="Close photo">×</button><img alt=""></div>
<script>
const nav=document.getElementById('nav');const onS=()=>nav.classList.toggle('solid',scrollY>40);addEventListener('scroll',onS,{{passive:true}});onS();
const bg=nav.querySelector('.burger');bg.onclick=()=>bg.setAttribute('aria-expanded',nav.classList.toggle('open'));nav.querySelectorAll('.links a').forEach(a=>a.onclick=()=>{{nav.classList.remove('open');bg.setAttribute('aria-expanded','false')}});
const io=new IntersectionObserver(es=>es.forEach(x=>{{if(x.isIntersecting){{x.target.classList.add('seen');io.unobserve(x.target);
 const c=x.target.querySelector('[data-count]');if(c){{const t=c.dataset.count,m=t.match(/^([\\d.,]+)(.*)$/);if(m){{const n=parseFloat(m[1].replace(/,/g,'')),dec=(m[1].split('.')[1]||'').length,s=performance.now();
 const f=k=>{{const p=Math.min((k-s)/1400,1),v=n*(1-Math.pow(1-p,3));c.textContent=(dec?v.toFixed(dec):Math.round(v).toLocaleString())+m[2];if(p<1)requestAnimationFrame(f)}};requestAnimationFrame(f)}}}}}}}}),{{threshold:.15}});
document.querySelectorAll('.rv').forEach(el=>io.observe(el));
const lb=document.getElementById('lb');let lbFrom=null;const lbClose=()=>{{lb.classList.remove('on');if(lbFrom)lbFrom.focus()}};
document.querySelectorAll('.gi').forEach(b=>b.onclick=()=>{{const i=b.querySelector('img');lb.querySelector('img').src=b.dataset.src;lb.querySelector('img').alt=i?i.alt:'';lbFrom=b;lb.classList.add('on');lb.querySelector('button').focus()}});lb.onclick=lbClose;
addEventListener('keydown',k=>{{if(k.key==='Escape'&&lb.classList.contains('on'))lbClose()}});
document.querySelectorAll('.mapbtn').forEach(b=>b.onclick=()=>{{const f=document.createElement('iframe');f.title='Map';f.loading='lazy';f.src=b.dataset.src;b.replaceWith(f)}});
const rs=[...document.querySelectorAll('.rev')],ds=[...document.querySelectorAll('.dot')];let ri=0;const show=i=>{{rs.forEach((r,k)=>{{r.classList.toggle('on',k===i);r.setAttribute('aria-hidden',k!==i)}});ds.forEach((d,k)=>{{d.classList.toggle('on',k===i);d.toggleAttribute('aria-current',k===i)}});ri=i}};if(rs.length)show(0);
ds.forEach((d,k)=>d.onclick=()=>show(k));
document.querySelectorAll('.mtab').forEach(t=>t.onclick=()=>{{const g=t.dataset.g;document.querySelectorAll('.mtab').forEach(x=>{{x.classList.toggle('on',x===t);x.setAttribute('aria-pressed',x===t)}});document.querySelectorAll('#menu .grp').forEach(x=>x.classList.toggle('on',x.dataset.g===g));t.scrollIntoView({{block:'nearest',inline:'center',behavior:'smooth'}})}});
{f"""const OH={json.dumps(d["open_hours"])},op=document.getElementById('open');if(op){{const n=new Date(new Date().toLocaleString('en-US',{{timeZone:'America/New_York'}})),h=n.getHours()+n.getMinutes()/60,w=n.getDay();
const pw=(w+6)%7,late=OH[pw][1]>24&&h<OH[pw][1]-24,isO=late||(h>=OH[w][0]&&h<OH[w][1]);const fmt=x=>{{x=x%24;return (x%12||12)+(x<12?' AM':' PM')}};
op.querySelector('span').textContent=isO?'Open now · until '+fmt(late?OH[pw][1]:OH[w][1]):'Closed now · opens '+fmt(OH[w][0]);op.classList.toggle('shut',!isO)}}""" if d.get("open_hours") else ""}
</script></body></html>'''
    os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
    open(os.path.join(ROOT, slug, "index.html"), "w").write(page)
    return slug

if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, "data", "*.json")))
    for f in files: print("built", build(f))
