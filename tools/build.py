#!/usr/bin/env python3
"""Build demo sites: data/<slug>.json -> <slug>/index.html  (photos in <slug>/img/N.jpg, downloaded by the GitHub Action)."""
import json, os, sys, html, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = {  # bg, surface, accent, accent2, text, font pair
 "food":   ("#1c1410","#2a1d16","#e2582b","#f3b23c","#fbf4ec","'Fraunces',serif"),
 "bakery": ("#fdf6f0","#ffffff","#c2547a","#e9a35b","#3b2a25","'Fraunces',serif"),
 "beauty": ("#faf5f2","#ffffff","#a8576b","#c9a27e","#2f2427","'Playfair Display',serif"),
 "barber": ("#121417","#1c1f24","#c8a165","#8a6b3e","#f2efe9","'Oswald',sans-serif"),
 "auto":   ("#0f1115","#181b21","#e63946","#f1c40f","#f1f3f6","'Oswald',sans-serif"),
 "home":   ("#f4f7f2","#ffffff","#2f7d4a","#9cc36b","#1f2a22","'Poppins',sans-serif"),
 "retail": ("#f7f4ef","#ffffff","#1f3a5f","#c79a3b","#1d2430","'Playfair Display',serif"),
 "service":("#f5f7fb","#ffffff","#3157d5","#22b8cf","#1a2033","'Poppins',sans-serif"),
}
FONTS = "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Inter:wght@400;500;600&family=Oswald:wght@500;700&family=Playfair+Display:wght@600;800&family=Poppins:wght@500;700&display=swap"
e = lambda s: html.escape(str(s or ""), quote=True)

def tel(p): return "".join(c for c in p if c.isdigit() or c=="+")

def photos(d, slug):
    out = []
    for i, src in enumerate(d.get("photos", []), 1):
        local = os.path.join(ROOT, slug, "img", f"{i}.jpg")
        out.append(f"img/{i}.jpg" if os.path.exists(local) else src)
    if d.get("use"):  # optional: photo numbers to show, in order (first = hero)
        out = [out[i-1] for i in d["use"] if 0 < i <= len(out)]
    return out

def build(path):
    d = json.load(open(path)); slug = d["slug"]
    bg, sf, ac, ac2, tx, hf = THEMES.get(d.get("theme","service"), THEMES["service"])
    dark = bg.startswith("#1") or bg.startswith("#0")
    muted = "rgba(255,255,255,.68)" if dark else "rgba(0,0,0,.6)"
    line = "rgba(255,255,255,.1)" if dark else "rgba(0,0,0,.08)"
    ph = photos(d, slug); hero = ph[0] if ph else ""
    name = d["name"]; phone = d.get("phone","")
    ctas = []
    if phone: ctas.append(f'<a class="btn" href="tel:{tel(phone)}">Call {e(phone)}</a>')
    for c in d.get("ctas", []): ctas.append(f'<a class="btn ghost" href="{e(c["url"])}" target="_blank" rel="noopener">{e(c["label"])}</a>')
    chips = "".join(f"<span>{e(c)}</span>" for c in d.get("highlights", []))
    secs = []
    if d.get("about"):
        secs.append(f'<section id="about"><div class="wrap two"><div><p class="kicker">About</p><h2>{e(d.get("about_title","Who we are"))}</h2><p class="lead">{e(d["about"])}</p></div>' +
                    (f'<img class="aboutimg" src="{e(ph[1] if len(ph)>1 else hero)}" alt="{e(name)}" loading="lazy">' if ph else '') + '</div></section>')
    for grp in d.get("menu", []):
        items = "".join(f'<div class="item"><div><h3>{e(i["name"])}</h3>' + (f'<p>{e(i["desc"])}</p>' if i.get("desc") else "") + '</div>' +
                        (f'<span class="price">{e(i["price"])}</span>' if i.get("price") else "") + '</div>' for i in grp["items"])
        secs.append(f'<section class="alt"><div class="wrap"><p class="kicker">{e(grp.get("kicker","Menu"))}</p><h2>{e(grp["title"])}</h2><div class="grid items">{items}</div>' +
                    (f'<p class="note">{e(grp["note"])}</p>' if grp.get("note") else "") + '</div></section>')
    if len(ph) > 1:
        g = "".join(f'<img src="{e(p)}" alt="{e(name)} photo" loading="lazy">' for p in ph[1:9])
        secs.append(f'<section><div class="wrap"><p class="kicker">Gallery</p><h2>{e(d.get("gallery_title","See the work"))}</h2><div class="gallery">{g}</div></div></section>')
    if d.get("reviews"):
        r = "".join(f'<blockquote>“{e(x["text"])}”<cite>{e(x.get("src",""))}</cite></blockquote>' for x in d["reviews"])
        secs.append(f'<section class="alt"><div class="wrap"><p class="kicker">Reviews</p><h2>What people say</h2><div class="grid reviews">{r}</div></div></section>')
    info = []
    if d.get("hours"): info.append('<div><h3>Hours</h3>' + "".join(f'<p><b>{e(k)}</b> {e(v)}</p>' for k,v in d["hours"]) + '</div>')
    loc = d.get("address") or d.get("area")
    if loc: info.append(f'<div><h3>{"Find us" if d.get("address") else "Service area"}</h3><p>{e(loc)}</p>' +
                        (f'<p><a href="https://maps.google.com/?q={e(d["address"])}" target="_blank" rel="noopener">Get directions →</a></p>' if d.get("address") else "") + '</div>')
    cont = []
    if phone: cont.append(f'<p><a href="tel:{tel(phone)}">{e(phone)}</a></p>')
    if d.get("email"): cont.append(f'<p><a href="mailto:{e(d["email"])}">{e(d["email"])}</a></p>')
    for s in d.get("social", []): cont.append(f'<p><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["label"])}</a></p>')
    if cont: info.append('<div><h3>Contact</h3>' + "".join(cont) + '</div>')
    secs.append(f'<section id="visit"><div class="wrap"><p class="kicker">Visit</p><h2>{e(d.get("visit_title","Get in touch"))}</h2><div class="grid info">{"".join(info)}</div><div class="ctas center">{"".join(ctas)}</div></div></section>')
    page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(name)} | Demo website preview</title><meta name="robots" content="noindex,nofollow">
<meta name="description" content="Demo website preview for {e(name)}, made by Farq LLC. Not the official site.">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="{FONTS}" rel="stylesheet">
<style>
:root{{--bg:{bg};--sf:{sf};--ac:{ac};--ac2:{ac2};--tx:{tx};--mu:{muted};--ln:{line};--hf:{hf}}}
*{{box-sizing:border-box;margin:0}}body{{background:var(--bg);color:var(--tx);font:16px/1.6 Inter,system-ui,sans-serif}}
a{{color:var(--ac)}}img{{display:block;max-width:100%}}
.demo{{position:sticky;top:0;z-index:9;background:#111;color:#fff;font-size:13px;text-align:center;padding:8px 14px}}.demo b{{color:#ffd166}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 22px}}
header.hero{{position:relative;min-height:86vh;display:flex;align-items:flex-end;color:#fff;background:#222 center/cover no-repeat}}
header.hero:before{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15),rgba(0,0,0,.78))}}
header.hero.noimg{{background:linear-gradient(135deg,var(--ac),var(--ac2))}}
.hero .wrap{{position:relative;padding-bottom:64px;width:100%}}
.hero .eyebrow{{text-transform:uppercase;letter-spacing:.18em;font-size:13px;opacity:.85}}
.hero h1{{font-family:var(--hf);font-size:clamp(42px,7vw,84px);line-height:1.02;margin:10px 0 14px}}
.hero p.tag{{font-size:clamp(18px,2.3vw,22px);max-width:640px;opacity:.92}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}}.chips span{{background:rgba(255,255,255,.14);backdrop-filter:blur(6px);border:1px solid rgba(255,255,255,.25);padding:6px 12px;border-radius:99px;font-size:14px}}
.ctas{{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}}.ctas.center{{justify-content:center;margin-top:36px}}
.btn{{background:var(--ac);color:#fff;text-decoration:none;padding:14px 22px;border-radius:12px;font-weight:600}}
.btn.ghost{{background:transparent;border:1.5px solid currentColor;color:inherit}}
section{{padding:84px 0}}section.alt{{background:var(--sf)}}
.kicker{{color:var(--ac);text-transform:uppercase;letter-spacing:.16em;font-size:13px;font-weight:600}}
h2{{font-family:var(--hf);font-size:clamp(30px,4vw,44px);line-height:1.1;margin:6px 0 26px}}
.lead{{font-size:19px;color:var(--mu)}}
.two{{display:grid;grid-template-columns:1.1fr .9fr;gap:44px;align-items:center}}.aboutimg{{border-radius:20px;aspect-ratio:4/5;object-fit:cover;width:100%}}
.grid{{display:grid;gap:16px}}.items{{grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}}
.item{{display:flex;justify-content:space-between;gap:16px;padding:18px 20px;border:1px solid var(--ln);border-radius:14px;background:var(--bg)}}
.item h3{{font-size:17px}}.item p{{color:var(--mu);font-size:14.5px}}.price{{font-weight:700;color:var(--ac);white-space:nowrap}}
.note{{margin-top:16px;color:var(--mu);font-size:14px}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}}.gallery img{{aspect-ratio:1;object-fit:cover;border-radius:14px;width:100%}}
.reviews{{grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}}
blockquote{{background:var(--bg);border:1px solid var(--ln);border-radius:16px;padding:22px;font-size:17px}}blockquote cite{{display:block;margin-top:10px;font-size:13px;color:var(--mu);font-style:normal}}
.info{{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}}.info>div{{background:var(--sf);border:1px solid var(--ln);border-radius:16px;padding:24px}}.info h3{{margin-bottom:8px}}.info p{{color:var(--mu)}}
footer{{padding:40px 0 60px;text-align:center;font-size:14px;color:var(--mu);border-top:1px solid var(--ln)}}
footer .pitch{{max-width:620px;margin:0 auto 14px;font-size:16px;color:var(--tx)}}
@media(max-width:760px){{.two{{grid-template-columns:1fr}}section{{padding:60px 0}}}}
</style></head><body>
<div class="demo"><b>Demo preview</b> made by Rayyan (Farq LLC) for {e(name)}. Not the official site. Info and photos are from {e(name)}'s public pages.</div>
<header class="hero{'' if hero else ' noimg'}" {f'style="background-image:url({e(hero)})"' if hero else ''}><div class="wrap">
<p class="eyebrow">{e(d.get("eyebrow",""))}</p><h1>{e(name)}</h1><p class="tag">{e(d.get("tagline",""))}</p>
<div class="chips">{chips}</div><div class="ctas">{"".join(ctas)}</div></div></header>
{"".join(secs)}
<footer><div class="wrap"><p class="pitch">This is a free demo built from {e(name)}'s public info. Like it? Reply to Rayyan's email and it can go live on your own domain, with your Google profile set up too.</p>
<p>Demo by Rayyan · Farq LLC · Kennesaw, GA</p></div></footer></body></html>'''
    os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
    open(os.path.join(ROOT, slug, "index.html"), "w").write(page)
    return slug

if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, "data", "*.json")))
    for f in files: print("built", build(f))
