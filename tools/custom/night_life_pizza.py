#!/usr/bin/env python3
"""Build the custom Night Life Pizza demo page.

Reads nlp_template.html + nlp_menu.json and writes night-life-pizza-kennesaw/index.html.
The page is marked "custom" in data/night-life-pizza-kennesaw.json, so tools/build.py leaves it alone.
Run by hand after editing the template or the menu:  python3 tools/custom/night_life_pizza.py
"""
import json, math, os, html, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "night-life-pizza-kennesaw", "index.html")
e = lambda s: html.escape(str(s), quote=True)

PLACE = "ChIJx2fZKXpr9YgRSL2rROt3uVM"
ORDER = "https://www.nightlifepizzakennesaw.com/store/22350?service_type=PICKUP"
DELIV = "https://www.nightlifepizzakennesaw.com/store/22350?service_type=delivery"
GMAP = f"https://www.google.com/maps/place/?q=place_id:{PLACE}"
GREVIEW = f"https://search.google.com/local/writereview?placeid={PLACE}"
GDIR = f"https://www.google.com/maps/dir/?api=1&destination=Night+Life+Pizza+Kennesaw&destination_place_id={PLACE}"
PHONEICO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 006.6 6.6l2.2-2.2a1 1 0 011-.25 11.4 11.4 0 003.6.6 1 1 0 011 1V20a1 1 0 01-1 1A17 17 0 013 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.45.6 3.6a1 1 0 01-.25 1z"/></svg>'
CUTTER = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="17" fill="#fff" stroke="#1B1310" stroke-width="3"/><circle cx="20" cy="20" r="5" fill="#D62A1E"/><path d="M20 3v8M20 29v8M3 20h8M29 20h8" stroke="#1B1310" stroke-width="2.4" stroke-linecap="round"/></svg>'
DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
FULLDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
CLOSE = ["3 AM"] * 5 + ["4 AM"] * 2


ICON = {
    "slice": '<svg viewBox="0 0 32 32"><path d="M4 9c8-5 16-5 24 0L16 29z"/><path d="M6.5 12.5c6-3.4 13-3.4 19 0"/><circle cx="13" cy="17" r="1.6"/><circle cx="19" cy="15.5" r="1.6"/><circle cx="16" cy="22" r="1.4"/></svg>',
    "plate": '<svg viewBox="0 0 32 32"><circle cx="17" cy="16" r="8"/><circle cx="17" cy="16" r="4"/><path d="M5 6v8a2 2 0 002 2v10M5 6v6M9 6v8a2 2 0 01-2 2M28 6c-2 2-3 5-3 9h3zm0 9v11"/></svg>',
    "cup": '<svg viewBox="0 0 32 32"><path d="M8 10h16l-2 18H10zM7 10h18M19 10l3-7M10.5 17h11"/></svg>',
}
CATICO = {"deals": "slice", "pizza": "slice", "byo": "slice", "calzones": "slice", "drinks": "cup"}


def wedges():
    """Eight pie slices, drawn flat (no 3D sorting): first every slice's crust side, then every photo top."""
    crust, top = [], []
    for i in range(8):
        a0, a1 = math.radians(i * 45 - 90), math.radians(i * 45 - 45)
        am = (a0 + a1) / 2
        pts = ["50% 50%"] + [f"{50 + 75 * math.cos(a):.2f}% {50 + 75 * math.sin(a):.2f}%" for a in (a0, am, a1)]
        st = f'style="--dx:{math.cos(am):.3f};--dy:{math.sin(am):.3f};--cp:polygon({",".join(pts)})"'
        crust.append(f'<div class="w wc" data-w="{i}" {st}>' + "<i></i>" * 6 + "</div>")
        top.append(f'<div class="w wt" data-w="{i}" {st}></div>')
    return "".join(crust) + "".join(top)


def tops():
    """Real pepperoni cut-outs that drop onto the cheese pie in the scroll scene."""
    out = []
    order = [0, 3, 6, 1, 4, 7, 2, 5]  # outer ring first, in a scattered order, then four inner ones
    spots = [(w, 33) for w in order] + [(w, 17) for w in (0, 2, 4, 6)]
    for i, (w, r) in enumerate(spots):  # each piece sits mid-slice so it travels with that slice
        am = math.radians(w * 45 - 67.5)
        out.append(f'<span class="tp" style="--x:{50 + r * math.cos(am):.1f};--y:{50 + r * math.sin(am):.1f};--dx:{math.cos(am):.3f};--dy:{math.sin(am):.3f};--rr:{(i * 67) % 360}deg;--im:url(a/pep{i % 5 + 1}.webp)"></span>')
    return "".join(out)


def price_html(p):
    return f'<sup>$</sup>{p:.2f}'


def deals(cat):
    cards = ['<article class="tk potd" id="potd"><span class="pimg"></span><span class="tag">Pizza of the day</span><div class="pr"></div><h3></h3><p></p><button class="add" data-add="" data-p="0">Add to order</button></article>']
    for it in cat["items"]:
        timed = "5 PM to 10 PM" in it.get("d", "")
        p = it.get("p") or it["sizes"][0][1]
        name = it["n"] + (f' ({it["sizes"][0][0]})' if it.get("sizes") else "")
        tag = f'<span class="tag t">⏱ <b>5 to 10 PM</b></span>' if timed else (f'<span class="tag">{e(it["tag"])}</span>' if it.get("tag") else '<span class="tag" style="background:var(--cream)">All night</span>')
        desc = it.get("d", "")
        if it.get("sizes"): desc = " · ".join(f"{s} ${v:.2f}" for s, v in it["sizes"]) + ". " + desc
        cards.append(f'<article class="tk">{tag}<div class="pr">{price_html(p)}</div><h3>{e(it["n"])}</h3><p>{e(desc)}</p><button class="add" data-add="{e(name)}" data-p="{p}">Add to order</button></article>')
    return "".join(cards)


def item(it):
    s = e((it["n"] + " " + it.get("d", "")).lower())
    if it.get("img"):
        im = f'<div class="im"><img src="a/{it["img"]}.webp" alt="{e(it["n"])} from Night Life Pizza" loading="lazy" width="520" height="520"></div>'
    else:
        im = f'<div class="im ph" aria-hidden="true">{ICON[it.get("_ico", "plate")]}</div>'
    badge = f'<span class="badge{" g" if it.get("tag") == "House pie" else ""}">{e(it["tag"])}</span>' if it.get("tag") else ""
    desc = f'<p>{e(it["d"])}</p>' if it.get("d") else ""
    if it.get("sizes"):
        sz = '<span class="sz">' + "".join(f'<button type="button" data-p="{v}"{" class=on" if i == 0 else ""}>{e(n)}</button>' for i, (n, v) in enumerate(it["sizes"])) + "</span>"
        p = it["sizes"][0][1]
    else:
        sz, p = "", it["p"]
    return (f'<article class="it" data-s="{s}">{im}<div class="bd">{badge}<h4>{e(it["n"])}</h4>{desc}'
            f'<div class="row">{sz}<span class="price">${p:.2f}</span><button class="plus" data-add="{e(it["n"])}" data-p="{p}" aria-label="Add {e(it["n"])} to order">+</button></div></div></article>')


def main():
    menu = json.load(open(os.path.join(HERE, "nlp_menu.json")))["cats"]
    t = open(os.path.join(HERE, "nlp_template.html")).read()
    for c in menu:
        for x in c["items"]: x["_ico"] = CATICO.get(c["id"], "plate")
    listed = [c for c in menu if c["id"] != "deals"]
    tabs = "".join(f'<button class="tab{" on" if i == 0 else ""}" role="tab" data-c="{c["id"]}">{e(c["tab"])} <small>{len(c["items"])}</small></button>' for i, c in enumerate(listed))
    cats = "".join(f'<div class="cat{" on" if i == 0 else ""}" id="c-{c["id"]}"><div class="cath"><h3>{e(c["title"])}</h3><p>{e(c["sub"])}</p></div><div class="grid">' + "".join(item(x) for x in c["items"]) + "</div>" + (f'<button class="more" type="button">Show all {len(c["items"])} items</button>' if len(c["items"]) > 6 else "") + "</div>" for i, c in enumerate(listed))
    mq = ["Open till 4 AM", "100% halal", "Fresh dough daily", "Ready in 20 to 30 min", "Wings · Calzones · Subs", "Dine-in · Pickup · Delivery", "Kennesaw's late-night slice"]
    mq2 = ["No pork. Ever", "Sauce made in-house", "Hand-tossed to order", "12+ years in Kennesaw", "4.5 stars on Google", "Catering for any crowd"]
    mqh = lambda xs: "".join(f"<span>{e(x)}</span>" for x in xs) * 4
    gal1 = [("p16", "Pepperoni pizza in the box"), ("p11", "The Night Life Pizza crew outside the shop"), ("p14", "A box of garlic knots with marinara"), ("p18", "Chicken Alfradian pizza"), ("p21", "Cheese going on a fresh pizza in the kitchen"), ("p22", "Calzone with marinara"), ("p8", "Night Life Pizza storefront in Kennesaw")]
    gal2 = [("p17", "Veggie pizza"), ("p12", "Tossing dough in the kitchen"), ("p13", "Two topping pizza in the box"), ("p3", "Cheesy baked pasta"), ("p15", "Meatball sub"), ("p20", "BBQ chicken pizza"), ("p1", "Night Life Pizza sign lit up at night"), ("p9", "Mushroom pizza")]
    galh = lambda xs: "".join(f'<button class="gi" data-full="a/{f}.webp" aria-label="Open photo: {e(a)}"><img src="a/{f}.webp" alt="{e(a)}" loading="lazy"></button>' for f, a in xs) * 2
    revs = [("Legitimately Good Pizza from Legitimately Good People.", "Matthew H."),
            ("These guys definitely have the best pizza for the best price. Always my go to on a budget! Plus they're always open late!", "Jovanni A."),
            ("I love getting pizza from here, it's Halal and very convenient to Acworth. The owner is amazing.", "Saherish N."),
            ("Very fast, friendly service! Really appreciate having something open so late!", "Jennifer B."),
            ("The calzones and pizza were just amazing... We have found our favorite spot now!", "Mouse"),
            ("Very good pizza... probably the best pizza we had in a long time. I definitely recommend it.", "Daniel O."),
            ("Was looking for a late night bite... that wasn't from a chain. Discovered this little gem.", "Jesse G."),
            ("The pizza was great!! The chef did a really great job and commendable service.", "J Malcolm")]
    revh = "".join(f'<figure class="rc"><span class="stars">★★★★★</span><p>“{e(q)}”</p><footer><span class="av">{e(n[0])}</span><span>{e(n)}<small>Google review</small></span></footer></figure>' for q, n in revs) * 2
    faq = [("How late are you open?", "Every night from 4 PM. Sunday to Thursday we close at 3 AM. Friday and Saturday we close at 4 AM."),
           ("Is your meat halal?", "Yes. All our meats are halal and pork never enters our kitchen."),
           ("How fast is pickup?", "Most pickup orders are ready in about 20 to 30 minutes. Order online or call (470) 355-8377."),
           ("Do you deliver?", "Yes. Choose delivery when you order online and we'll bring it to your door."),
           ("Can I dine in?", "Yes. Grab a seat at our spot on George Busbee Parkway, near Town Center."),
           ("Do you cater?", "Yes. Office lunches, birthday parties, game nights and corporate events. Send us a request in the catering section or email contact.nightlifepizza@gmail.com."),
           ("Where are you?", "3930 George Busbee Pkwy NW #102, Kennesaw, GA 30144. Easy to reach from Barrett Parkway.")]
    faqh = "".join(f'<details class="rv"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    pros = [("Orders come straight to you", "Order buttons sit on every screen and go to your own ordering page, so more orders skip the delivery-app fees."),
            ("Built for phones first", "Most late-night orders happen on a phone. Call, Menu and Order stay one thumb-tap away the whole time."),
            ("Connected to Google", "Your rating, reviews, map and directions are built in, and a button sends happy customers straight to leave a Google review."),
            ("Shows up in local search", "Page titles, menu text and hidden restaurant data are set up for searches like \"pizza in Kennesaw\" and \"late night pizza near me\"."),
            ("Always shows if you're open", "A live Open now badge and a deal countdown run on Kennesaw time, so nobody calls to ask."),
            ("Bigger orders", "Deals up top, a crew-size helper and best-seller tags nudge people toward combos and add-ons."),
            ("Catering leads", "A simple request form turns office lunches and parties into emails in your inbox."),
            ("Your real food, front and center", "Your own photos, your story and your crew. Nothing generic.")]
    prosh = "".join(f'<div class="pro rv" style="--d:{i % 4 * 70}ms"><b>{e(a)}</b><p>{e(b)}</p></div>' for i, (a, b) in enumerate(pros))
    hrs = "".join(f'<div data-d="{i}"><b>{DAYS[i]}</b>4 PM to {CLOSE[i]}</div>' for i in range(7))
    htab = "".join(f'<div data-d="{i}"><span>{FULLDAYS[i]}</span><span>4:00 PM to {CLOSE[i].replace(" ", ":00 ")}</span></div>' for i in range(7))
    punch = "".join(f'<button type="button" aria-label="Stamp {i + 1}">{i + 1 if i < 9 else "FREE"}</button>' for i in range(10))
    schema = {"@context": "https://schema.org", "@type": "Restaurant", "name": "Night Life Pizza", "telephone": "+1-470-355-8377",
              "address": {"@type": "PostalAddress", "streetAddress": "3930 George Busbee Pkwy NW #102", "addressLocality": "Kennesaw", "addressRegion": "GA", "postalCode": "30144", "addressCountry": "US"},
              "geo": {"@type": "GeoCoordinates", "latitude": 34.0470316, "longitude": -84.581445},
              "servesCuisine": ["Pizza", "Italian", "Halal"], "priceRange": "$$", "hasMap": GMAP,
              "sameAs": ["https://www.instagram.com/nlp_kennesaw/", "https://www.facebook.com/Night.life.pizza.kennesaw"],
              "aggregateRating": {"@type": "AggregateRating", "ratingValue": "4.5", "reviewCount": "542"},
              "potentialAction": {"@type": "OrderAction", "target": ORDER},
              "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": FULLDAYS[i], "opens": "16:00", "closes": "03:00" if i < 5 else "04:00"} for i in range(7)],
              "hasMenu": {"@type": "Menu", "hasMenuSection": [{"@type": "MenuSection", "name": c["title"], "hasMenuItem": [
                  {"@type": "MenuItem", "name": x["n"], **({"description": x["d"]} if x.get("d") else {}),
                   "offers": {"@type": "Offer", "price": f'{(x.get("p") or x["sizes"][0][1]):.2f}', "priceCurrency": "USD"}} for x in c["items"]]} for c in menu]}}
    rep = {"SCHEMA": json.dumps(schema).replace("</", "<\\/"), "ORDER": ORDER, "DELIV": DELIV, "GMAP": GMAP, "GREVIEW": GREVIEW, "GDIR": GDIR,
           "PHONEICO": PHONEICO, "CUTTER": CUTTER, "WEDGES": wedges(), "TOPS": tops(), "MQ": mqh(mq), "MQ2": mqh(mq2),
           "DEALS": deals(menu[0]), "TABS": tabs, "CATS": cats, "HRS": hrs, "HTAB": htab, "GAL1": galh(gal1), "GAL2": galh(gal2),
           "REVS": revh, "FAQ": faqh, "PROS": prosh, "PUNCH": punch,
           "MENUJSON": json.dumps([{"id": c["id"], "items": [{k: x[k] for k in ("n", "d", "p", "sizes") if k in x} for x in c["items"]]} for c in menu if c["id"] == "pizza"], ensure_ascii=False).replace("</", "<\\/")}
    for k, v in rep.items(): t = t.replace(f"@@{k}@@", v)
    left = re.findall(r"@@[A-Z0-9]+@@", t)
    assert not left, left
    open(OUT, "w").write(t)
    print("wrote", OUT, len(t) // 1024, "KB")


if __name__ == "__main__":
    main()
