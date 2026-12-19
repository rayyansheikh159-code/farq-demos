# Legal and accessibility rule for every Farq site

Rule from Rayyan, Dec 19 2026: every site we made or will make gets this, **only where that business needs it**.
Not legal advice. Policy pages are plain-language templates for a small Georgia business; the owner reviews them (ideally with a lawyer) before launch.

## What every site gets automatically (`tools/build.py` + `tools/legal.py`)
- `privacy.html`, `terms.html`, `cookies.html`, `accessibility.html`, plus `refunds.html` only when the business takes orders, pre-orders or catering (`legal.sells`, default: food and bakery themes).
- Footer: business name, address or area, phone, email, policy links, and where the photos came from.
- No analytics, ad pixels or tracking cookies. Google Maps only loads after a tap, so **no cookie banner is needed** (US/Georgia law has no cookie-consent rule for a site like this; if analytics or ad pixels are ever added, add consent then).
- Reviews: real public reviews only, source named, no star icons on single quotes (we don't know each one's stars), rating shown as one star plus the number, "as of" date, no auto-rotating slider.
- Accessibility: skip link, visible keyboard focus, labelled buttons, Escape closes photos, accent colors auto-adjusted to WCAG AA contrast, reduced-motion respected.

## Per-site data (`data/<slug>.json` → `legal`)
`sells`, `forms` (what each form collects), `marketing` (deals sign-up → TCPA-style consent text), `map` (`google`/`osm`), `storage`, `platforms` (Vagaro, Goodfynd, Homegrown...), `cottage` (home kitchen), `food`, `vehicles` (as-is / Buyers Guide note).

## Before any site goes live (owner must confirm)
- Read and approve the policy pages; fill in real cancellation / deposit terms on the refunds page.
- Replace photos taken from Google Maps, Facebook or Instagram with photos the owner owns or approves. **Google Maps photos are often posted by customers, who own the copyright.** Unsplash samples are free to use but must not be passed off as the real food.
- Confirm every factual claim (below) and the ratings, which change over time.
- Forms that collect a phone number for deals texts need the consent line (already on Night Life Pizza); keep a record of sign-ups and honor STOP.

### Claims to confirm with each owner
| Site | Confirm |
|---|---|
| Night Life Pizza | "100% halal, no pork", "12+ years", founder story, "ready in 20 to 30 min" |
| Styles BBQ | prices, catering, pickup and payment details; Unsplash food photos are samples |
| Meztelen | "always organic and/or non-GMO": selling as "organic" over $5,000 a year needs USDA certification |
| Meztelen, Cozy Crust Co. | Georgia cottage food rules: product labels, food-safety training |
| Sprucing Up GA | "Licensed and insured", "woman-owned since 2013" |
| Kaitlyn's Color & Cuts | prices ($25 men's cuts) and "ask about $10 off" offer still current |
| Posh Hair Studio | "master stylist" title, free topper consultations |
| Georgia Auto Crew | reviews and 4.9 rating belong to Georgia Auto Painting (labelled); car sales must follow the FTC Used Car Rule (Buyers Guide) and Georgia dealer licensing |
| Goodness & Grace | Facebook 100% recommend (33 reviews), Grace Case hours |
| All with ratings | Google / Facebook rating and review count as of the date shown |

## Changes made Dec 19 2026
- Removed made-up promises: "If a cut isn't right, Angel will fix it" (Angel Dominican); "done by hand" and "100% local" (Sewing & Embroidery).
- Removed the recreated multicolor Google logo (Night Life Pizza).
- Removed 5-star icons from single review quotes on all sites.
