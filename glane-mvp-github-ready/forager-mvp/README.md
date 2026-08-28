# Glane MVP

**Renamed from "Forager."** "Forager" turned out to be a crowded name for
this space — a funded, Danone-backed CPG brand (Forager Project), an
existing "Forager" botanical-discovery app that launched the same year, no
available `.com`/`.app` domain, and multiple unrelated registered FORAGER
trademarks. **Glane** — from the French *glaner*, "to glean," the same
"gather what's worth keeping" idea — cleared a quick trademark/domain check
with no conflicts found in this space, so the app, the scoring model, and
every page were renamed. This was a fast web-search-based check, not a
formal attorney-run clearance search — do that before this goes anywhere
public.

A working (not just a mockup) first slice of Glane: browse **all four**
categories — Food, Household, Personal Care, and Clothing — on the web, see
brands scored with the real Glane Score formula, and click through to real
brand sites via affiliate-style links. Reviews are intentionally not built
yet (see "What's deliberately left out" below).

**Every brand seeded here is now a real, individually researched company —
no fictional placeholders remain.** One subcategory with no
sufficiently-researched real candidate yet (Raw Dairy) is seeded empty rather
than filled with fiction. See "Where the brand data comes from" below for
sourcing and honesty caveats.

Users can also suggest a brand Glane is missing directly from the home
page — see "Suggest a brand" below for how that review queue works.

## Visual design system

The look was redesigned from the original earthy-crunchy palette to a
crisper, more editorial system aimed at the primary audience (women in their
20s–40s), built off a Canva reference the user shared, and deliberately
distinct from typical "vibe-coded" AI-app defaults (no generic purple
gradients, no default shadcn look).

- **Typography:** Playfair Display (serif, headlines/wordmark/brand names —
  high-contrast strokes, ball terminals, matches the Glane logo mark) +
  Work Sans (sans, body/UI — unchanged from before).
- **Color:** a refined version of the original nature palette — warm cream
  surfaces (`#FAF6EC` / `#FDF1DA`), soft sage tints for section bands
  (`#E7ECE0` / `#DBE5D4`), a deep forest-green ink (`#212922` / `#24402C`)
  instead of the old warm brown-black, and one confident terracotta accent
  (`#CD6E48`) reserved for primary CTAs — same restraint as the reference
  (one accent color, not several competing ones).
- **Editorial rhythm:** small uppercase letter-spaced "eyebrow" labels above
  section headers (a pattern lifted directly from the Canva reference),
  full-bleed color "bands" alternating cream/sage/dark-forest within the
  mobile shell for visual rhythm instead of one flat background end to end,
  and a dark closing band on Home echoing the reference's rust/dark CTA
  sections.
- **Components:** cards moved to thin hairline borders + larger radii
  (18–20px) instead of heavier shadows, pill-shaped buttons, tier/badge
  colors re-mapped to the new palette (`glane_score.py`'s `TIERS` list).
- Every hardcoded color in the templates was swept and reassigned to the new
  token set — nothing is still on the old `#FBF7EE`/`#2A2620`/`#B8552E`
  palette.
- **Logo:** `static/img/logo-wordmark.png` is a from-scratch mark built in
  code (no Canva reference exists for "Glane" specifically). It pairs a
  hand-inked sun/moon ring — deliberately irregular rather than a perfect
  circle, sitting on a gently uneven horizon line with a soft, fading water
  reflection underneath — with "Glane" set in Utopia, a warm humanist serif,
  mixed case rather than tracked-out caps. Earlier passes used a precise
  geometric circle-over-horizon and a formal wide-tracked all-caps wordmark;
  both read as corporate/financial (a common motif in bank and insurance
  branding) rather than lifestyle, so the mark was loosened into something
  more hand-crafted and the type warmed up. A small soft gold droplet sits
  above the "a," echoing the water motif.
- **Category icons:** the four category tiles (Food/Household/Personal
  Care/Clothing) were redrawn as clean single-concept line icons — leaf,
  spray bottle, droplet, hanger — replacing a generic icon set where the
  Personal Care icon was actually a map pin (a leftover mismatch from
  earlier iteration, not an intentional metaphor).

All source of truth for colors is in `static/css/style.css`'s `:root`
block plus `glane_score.py`'s `TIERS` list — change the design system by
editing those two places.

## Why Flask + SQLite, not Next.js/React

This was built inside a sandboxed session with no access to the npm package
registry, so a Next.js/Prisma/Tailwind stack couldn't actually be installed
here — `npm install` fails outright. Flask and Python's built-in `sqlite3`
module ship with the environment, so this is what could be built into a
genuinely *runnable* app right now rather than an empty scaffold. It is a
legitimate MVP stack on its own merits (fast to build, one process, zero
external services to provision) — but if you want this on Next.js/React
long-term, the page templates and CSS translate directly (each `templates/*.html`
maps 1:1 to a page/route, `glane_score.py` and `database.py` are the parts
worth porting as-is), and a fresh session with normal internet access can
scaffold that for you.

## Running it

```
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5050. The database (`forager.db`) is created and
seeded automatically on first run with all four categories active — Food (12
subcategories), Household (4), Personal Care (6), and Clothing (1) — 85 real
brands total. One subcategory (Raw Dairy) is seeded empty to show the
empty-subcategory state, rather than filled with fiction — see "Where the
brand data comes from" below.

To wipe and reseed: delete `forager.db` and restart, or run
`python -c "from database import init_db; init_db(reseed=True)"`.

## Deploying it for a permanent link (Render, free tier)

`gunicorn` is already in `requirements.txt` and the app initializes its
database at import time (not just under `python app.py`'s `__main__`
block), so it's ready to hand to a real WSGI server without code changes.
Render's free tier is the easiest path for a first deploy:

1. Push this folder to a GitHub repo (Render deploys from git).
2. On render.com, "New +" → "Web Service" → connect that repo.
3. Runtime: Python 3. Build command: `pip install -r requirements.txt`.
   Start command: `gunicorn app:app`.
4. Under "Environment," add `ADMIN_USERNAME` and `ADMIN_PASSWORD` with real
   values of your choosing — this is what locks down `/admin` (see
   "Before this goes anywhere public" below). Skipping this step leaves the
   admin panel open behind a well-known default password.
5. Deploy. Render gives you a permanent `https://<your-app>.onrender.com`
   URL as soon as the build finishes.

Two things worth knowing about the free tier: it spins down after 15
minutes of no traffic, so the first visit after a quiet stretch takes
~30-60 seconds to wake back up (later visits are fast); and the SQLite
file resets to the original seed data on redeploys/restarts, so anything
added through `/admin` while live isn't guaranteed to stick — fine for
collecting feedback on the app itself, not fine yet for real user data
(see "Move off SQLite" below).

## Where the brand data comes from

Every subcategory now carries either real, individually researched brands,
or nothing at all (the empty-state UI) — no fictional placeholders remain
anywhere in the seed data. By subcategory:

- **Food › Clean Snacks** (9 real) — MASA Chips, VACA Chips, Rosie's Chips,
  HU Kitchen, Seven Sundays, Simple Mills, LesserEvil, Quinn, Siete Family
  Foods.
- **Food › No Seed Oils** (1) — Primal Kitchen.
- **Food › Supplements** (9) — Lineage Provisions, Cowboy Colostrum, Pasture
  Brothers, Prima, Puori, Taylor Dukes Wellness, Arrae, Cymbiotika, Just
  Ingredients.
- **Food › Protein Powders** (2) — Equip, Promix Nutrition.
- **Food › Protein** (2) — Wild Pastures, Amylu.
- **Food › Beverages** (4) — Pique Tea, Olipop, Poppi, Spindrift.
- **Food › Frozen Treats** (2) — Alec's Ice Cream, Ice Cream for Bears.
- **Food › Sides & Swaps** (new subcategory, 1) — Jesse & Ben's.
- **Food › Baby & Toddler Food** (new subcategory, 1) — Little Spoon.
- **Food › Candy & Treats** (new subcategory, 1) — Unreal.
- **Food › Raw Dairy & Electrolytes** — seeded empty; no researched
  candidates yet.
- **Household › Non-Toxic Cleaning** (category newly activated, 3) —
  Puracy, Branch Basics, Attitude.
- **Household › Beeswax Candles** (1) — Natural Sloth.
- **Household › Laundry** (4) — Molly's Suds, Attitude, Branch Basics, Truly
  Free. (Attitude and Branch Basics each also appear under Non-Toxic
  Cleaning — same company, a separate laundry-specific product scored
  independently. Branch Basics' laundry powder in particular scores a notch
  below its flagship Concentrate: EWG rates it "B," not the "Verified"
  status its top products hold.)
- **Household › Medications** (new subcategory, 1) — Genexa.
- **Personal Care › Skin Care** (9) — Ursa Major, Three Ships Beauty, Earth
  Harbor Naturals, A'del Natural Cosmetics, Primally Pure, Native, Rowe
  Casa Organics, Earthley, Nimi.
- **Personal Care › Hair Care** (10) — Attitude, Ursa Major, Sienna
  Naturals, Nécessaire, Roz, Prose, Curlsmith, VERB, AG Care, Monat. (Its
  one fictional brand, Meadow & Mane, was removed on request; real brands
  replaced it across two batches.) Ursa Major and Attitude each also appear
  under Skin Care / Non-Toxic Cleaning respectively — same company, a
  separate real product line, scored independently since the ingredients
  differ.
- **Personal Care › Oral Care** (new subcategory, 2) — Redmond, Zebra.
- **Personal Care › Makeup** (new subcategory, 3) — A'del Natural Cosmetics
  (moved here from Skin Care — same brand, same score), ILIA, OGEE. ILIA's
  Leaping Bunny status is corroborated by an independent cruelty-free
  directory rather than confirmed directly on leapingbunny.org (which
  returned server errors during research) — worth re-checking before
  treating that one as fully first-party-verified. OGEE's Leaping Bunny
  and NSF/ANSI 305 Organic certifications were both confirmed directly on
  the certifying bodies' own sites.
- **Personal Care › Feminine Products** (4) — Cora, Rael, LOLA, The Honey Pot.
- **Personal Care › Intimacy Products** (3) — Maude, Good Clean Love, Coconu.
- **Clothing › Natural Fabrics** (7) — Pact, Quince, Ryker, NADS, Woolx, Aizome, Q for Quinn (organic-cotton and Responsible Wool Standard-certified basics — a real, separate company from Quinn Snacks under Food › Clean Snacks, not the same brand under two names).

**85 real brands total.** An earlier pass seeded 6 fictional placeholder
brands (Wildroot Provisions, Hearth & Honey, Sunstead Kitchen, Amber Grove
in Clean Snacks; Meadow & Mane in Hair Care; Willow Cycle Co. in Feminine
Products) left over from the original prototyping round — these were
removed entirely on request rather than replaced. Hair Care, briefly empty
as a result, now has 10 real brands of its own; Clean Snacks and Feminine
Products have fewer entries than before the removal, but every remaining
one is real. Home's "Top-scoring picks" now surfaces only real brands as a
result (Pact, Earth Harbor Naturals, and Primal Kitchen are the current top
3, versus fictional entries before the removal). A later pass filled the
two previously-empty Household subcategories — Laundry (Molly's Suds,
Attitude, Branch Basics, Truly Free) and Medications (Genexa) — leaving Raw
Dairy as the only subcategory still seeded empty.

Sourcing: the original Clothing and Skin Care/Supplements real-brand pass
came from researching [livehealthillie.com](https://livehealthillie.com/)'s
picks plus brands you named directly (Pact, Quince, NADS, Ryker, Woolx). A
later, much larger pass added the rest from a long list of brands named
directly, researched individually (official sites, EWG's Skin Deep and
Cleaners databases, Leaping Bunny/GOTS/MADE SAFE certification listings,
independent reviews, and news coverage where relevant).

**A few naming/sourcing calls worth knowing about:** "MASA Chips" and
"Ancient Crunch" turned out to be the same underlying product — Ancient
Crunch Inc. is the parent/wholesale company, MASA is the consumer-facing
chip brand — so this is seeded as one entry, not two. "Alex's Ice Cream" is
seeded as **Alec's Ice Cream**, its actual spelling. A brand named
"Lovebird" wasn't added at all — repeated searches only turned up an
unrelated wedding-website company and pet-bird supplements, no matching
clean-lifestyle brand. And **"Organic Bunny" wasn't added either** — it
turned out to be a curated retailer (theorganicbunny.com) reselling other
brands' products rather than a manufacturer with its own ingredient line,
so there wasn't a single consistent product to score the way every other
brand here is scored. If you have a specific product/manufacturer in mind
from their catalog, or a link for Lovebird, send it and it can be added
properly. "AG Naturals" is seeded as **AG Care** (also sold as AG Hair) —
Naturals is that brand's specific product line/collection, not a separate
company, so it's seeded under the parent brand that actually carries the
vegan/cruelty-free certifications. **Monat** was added as requested and is
a real, verified company, but its score (36, "Needs Improvement") reflects
real, documented issues — a consolidated federal class-action MDL alleging
undisclosed petrochemical ingredients despite "safe for all hair types"
marketing, plus widespread hair-loss complaints and pyramid-scheme
allegations. It's included because it's real and frequently searched, not
as a clean-brand endorsement — see its brand page for the specifics and
sources.

**Scores are honest, not flattering** — where a brand's own claims were
vague ("whenever possible," no named testing lab, no third-party
certification) or where independent reviews were more skeptical than the
brand's own marketing, the score and the "why it's clean" copy say so
directly. Quince, Woolx, Cymbiotika, Just Ingredients, Arrae, Prima, Poppi,
and Native all land at "Glane Considered" or "Needs Improvement" for
exactly this reason — including Native and The Honey Pot, both mainstream
brands with real independent-review caveats or public controversies behind
their scores — it's the Glane Score doing its job, not a placeholder.
Prose, VERB, and Monat are this batch's versions of the same pattern:
real independent-review gaps (Prose, VERB) or a documented class-action
and MLM controversy (Monat) pull the score down rather than the "clean"
marketing language being taken at face value.

## Two corrections worth flagging

**Star ratings were fabricated and have been removed.** Every brand
originally shipped with a `rating_avg`/`rating_count` (e.g. "4.6, 312
reviews"), and the brand list said "Star ratings are from real users."
That was wrong — this MVP has no review-submission flow (see "What's
deliberately left out" below), so those numbers were estimates made
during research, not real user reviews. Every brand now shows "Not yet
rated" until Glane actually has reviews to show. If you want seed
ratings back for demo purposes, they should be clearly labeled as
placeholder data, not presented as real.

**Lineage Provisions was under-scored in an earlier pass** — the original
research missed that the brand publishes a named third-party testing
partner (Light Labs) that runs every batch through ICP-MS/LC-MS/GC-MS for
heavy metals, pesticides, glyphosate, mycotoxins, and more. Corrected
Ingredient Integrity 82→90 and Transparency 68→85 (score 75→81) once that
was found. The MASA Chips and Lineage Provisions score-breakdown questions
in this conversation are what surfaced both the missing research and,
separately, that the weighting itself was too punishing toward small
brands without a compliance budget for published lab reports — see the
next section.

## Glane Score weighting was rebalanced

The original weights (Ingredient Integrity 30% / Material & Sourcing 20%
/ Transparency 15% / Community Trust 20% / Accessibility 15%) meant a
brand with genuinely excellent ingredients but no independently-published
proof of it — common for small, newer, or bootstrapped brands — could get
capped in the 70s-low-80s. At your direction, `glane_score.py`'s
`DEFAULT_WEIGHTS` now reads **Ingredient Integrity 40% / Material &
Sourcing 20% / Transparency 10% / Community Trust 20% / Accessibility
10%**, and the two category overrides (Protein Powders, Clothing/Natural
Fabrics) were rebalanced the same direction and magnitude so the shift is
consistent everywhere, not just the default table.

Before changing anything, we re-reviewed the highest-scoring brands to
check whether Transparency/Accessibility were genuinely conservative
(the Lineage Provisions pattern) rather than just retuning the formula
until something hit 90. That re-review cut both ways, honestly:

- **Primal Kitchen** — added a real fact the original research missed:
  Kraft Heinz completed its acquisition of Primal Kitchen in 2019. The
  Whole30/Paleo certifications are unaffected, but we flagged the
  corporate ownership and nudged Transparency down slightly to match how
  we treat the same situation for Siete (PepsiCo).
- **Pact** — this one moved down significantly (86→76). Independent
  reviews found real, current problems the earlier research missed:
  some products are now cotton-polyester blends rather than 100% organic
  cotton, and the brand hasn't added Oeko-Tex or bluesign certification,
  a published sustainability report, or a supplier list the way
  competitors now do. Its GOTS/Fair Trade certifications are real, but
  "GOTS-certified organic cotton across the line" (the original why_clean
  copy) overstated it.
- **Branch Basics** — Community Trust brought down to match a real,
  findable data point: the brand sits at "Average" (3.7/5) on Trustpilot,
  which is more mixed than its EWG Verified ingredient certification
  alone would suggest.

**No brand currently reaches "Glane Gold" (90+), even after this
rebalance and re-review.** The top score in the dataset is Earth Harbor
Naturals at 86. That's not a bug being left unfixed — it's the honest
result of actually re-checking the highest scorers rather than inflating
numbers to hit a round target. If you'd rather brands be able to reach
Gold more easily, the honest levers are: keep researching until a brand's
real profile is genuinely excellent across all five pillars, or
deliberately lower the Gold cutoff below 90 (a labeling change, not a
correctness one) — happy to do either on your call.

## Brand review batch — corrections and additions

A follow-up round of individual brand reviews (evidence-based, same
discipline as everything above — corrections move only when a concrete
finding supports it, in either direction):

- **Corrected with new evidence:** Wild Pastures, Equip (Ingredient
  Integrity up on closer sourcing research; Community Trust down — a real,
  documented ~2.1/5 Trustpilot pattern around subscription auto-enrollment
  and refund handling), Cowboy Colostrum, Just Ingredients, and Ice Cream
  for Bears (now scored above Alec's Ice Cream — simpler, cleaner ingredient
  list on closer comparison).
- **Recategorized:** Prima (CBD skincare, prima.co) moved from Food ›
  Supplements to Personal Care › Skin Care, where its actual product line
  belongs.
- **Multi-subcategory brands added** (same real company, separate product
  line, scored independently — the established Ursa Major/Attitude
  pattern): Lineage Provisions and Taylor Dukes Wellness now also appear
  under Protein Powders; Redmond now also appears under Electrolytes (in
  addition to Oral Care).
- **New real brands added:** Redmond Relyte and Minerals & Chill
  (Electrolytes — previously an empty subcategory), Vandy Crisps (a potato
  chip brand under the same parent company as MASA, but a distinct product
  — MASA makes tortilla chips), and Prima Protein Bars (eatprima.com — an
  unrelated company from the Prima CBD/skincare brand above despite the
  shared name; kept distinguishable by name and slug).

## Where a low score is about missing proof, not bad ingredients

Brand detail pages now show a distinct callout — separate from the "Why
it's clean" write-up — whenever a real gap in independent verification
(no named testing lab, no third-party certification found, a Trustpilot
score that doesn't match the marketing, etc.) is a material reason the
score isn't higher. 26 brands currently carry this flag, including Q for
Quinn, Arrae, Cora, Rael, LOLA, and now ILIA. It's meant to make the "why isn't
this brand scoring higher" question answerable from the product page
itself, not just from asking directly the way you did with MASA Chips
and Lineage Provisions.

## The "Start choosing" quiz

Home's "Ready to choose better?" card now leads to a real 3-question flow,
not a dead link — `/quiz`:

1. **What do you want to improve first?** — pick a category (only
   categories with at least one real brand show up).
2. **Where specifically?** — pick a subcategory within it (same rule —
   empty subcategories are skipped so the quiz can never dead-end).
3. **What matters most to you right now?** — Cleanest ingredients, Real
   community trust, or Budget-friendly.

The result page isn't scripted — it queries the live brand data and
re-ranks the brands in that subcategory by whichever pillar (or price
tier) you picked, then shows the top match plus two runners-up. Try the
same subcategory with different priorities (e.g. `/quiz/food/clean-snacks`
→ Cleanest ingredients vs. Budget-friendly) and you'll get different top
picks, because it's a real computation over `glane_score.py`'s pillar
data, not a canned recommendation.

## Suggest a brand

A card at the bottom of the home page ("Know a brand we're missing?") links
to a real, working `/suggest` form — not a mailto link or a dead button.
Visitors can submit a brand name (required), a URL, a category guess, and a
free-text note on why they think it's clean.

Submissions are stored in a new `suggestions` table, entirely separate from
the live `brands` table — **nothing is added to the app automatically.**
Every submission lands as `status = 'pending'` and only becomes visible on
the site if and when someone manually researches it the same way every other
brand here was researched, then adds it through the normal `/admin` brand
form. `/admin/suggestions` (linked from the main `/admin` brand list) shows
the queue and lets you dismiss a suggestion once it's been reviewed
(duplicate, not a real company, added already, etc.) — dismissing doesn't
delete the row, it just marks it handled so it drops out of the "next to
review" view.

This intentionally mirrors the same honesty discipline as the rest of the
app: a user telling Glane about a brand is a lead, not a publish trigger.

## What's here

- `app.py` — routes: home, category select (generic — works for any active
  category via `/<category_slug>`), brand browse (with sort) at
  `/<category_slug>/<subcategory_slug>`, brand detail (ranked by real
  composite Glane Score, not a raw pillar), a real **"Start choosing"
  quiz** at `/quiz` (see below), a public **"Suggest a brand"** form at
  `/suggest` (see below), and an **unauthenticated** admin CRUD at `/admin`
  for adding/editing/deleting brands plus a suggestion review queue at
  `/admin/suggestions`.
- `glane_score.py` — the actual scoring engine: 5-pillar weighted average,
  per-subcategory weight overrides (Protein Powders and Clothing/Natural
  Fabrics are wired up as the two examples from the methodology doc), tier
  assignment (Gold/Approved/Considered/Needs Improvement), and an Ingredient
  Integrity floor that caps the tier at "Needs Improvement" if that pillar is
  too weak — regardless of the composite score. The floor only applies where
  Ingredient Integrity is actually a weighted pillar for the subcategory, so
  it doesn't wrongly punish Clothing brands (where fabric sourcing, not
  "ingredients," is the relevant axis and the pillar is intentionally unused).
- `database.py` — SQLite schema + seed data.
- `templates/` — server-rendered pages, mobile-first, matching the design
  system from the clickable prototype (earthy palette, rust "action" color,
  Lora + Work Sans).
- `static/css/style.css` — all styling, same design tokens as the prototype.

## What's deliberately left out of this MVP (per your call on scope)

- **Reviews/ratings input.** Brands carry a `rating_avg`/`rating_count` field
  and the UI handles both states (rated vs. "Not yet rated"), but there's no
  way for a user to submit a review yet. Add this once there's real traffic.
- **User accounts.** Nothing needs login yet (no reviews, no saved items) —
  the "Saved" and "Profile" nav items are visibly disabled placeholders.
- **Full real-brand coverage, no fiction.** All four categories are active
  and every seeded brand is real; subcategories without a researched real
  candidate yet (Raw Dairy, Electrolytes) are seeded empty instead — see
  "Where the brand data comes from" above. New real brands go in through
  `/admin`.

## Before this goes anywhere public

This is an MVP for iterating on, not a deployable product as-is. In rough
priority order:

1. ~~**Auth on `/admin`.**~~ **Done.** `/admin` and `/admin/suggestions` now
   require HTTP Basic Auth (`app.py`'s `require_admin_auth` decorator).
   **Set real credentials before deploying anywhere public** — `ADMIN_USERNAME`
   and `ADMIN_PASSWORD` as environment variables on your host (see "Deploying
   it" above). Without them set, it falls back to `admin` /
   `glane-admin-changeme`, which is fine for `python app.py` on your own
   machine but not safe to leave in place on a real URL. This is Basic Auth
   over HTTP, not a real login system — adequate for keeping casual visitors
   and search crawlers out of the admin panel during a feedback round, not a
   substitute for real auth if this becomes a multi-admin product.
2. **A real WSGI server**, not Flask's dev server (`debug=True`) — `gunicorn`
   is already wired up (see "Deploying it" above); for real traffic, put it
   behind nginx or a managed host's own load balancer rather than relying on
   a single free-tier instance.
3. **Move off SQLite** if you expect concurrent writes at any real scale
   (Postgres is the natural next step; the `database.py` queries are plain
   SQL and port over with minor syntax changes).
4. **Real affiliate tracking params.** Every brand link now points straight
   at that brand's actual site with no affiliate program behind it yet —
   swap in your real affiliate/referral URLs once you're enrolled.
5. **Legal basics**: an affiliate-disclosure notice, privacy policy, and
   terms of service — flagged in the product brief, not yet built here.
6. **Fill the remaining empty subcategories** with real, researched brands
   — Raw Dairy and Electrolytes currently show the empty-state UI rather
   than any brands (see "Where the brand data comes from" above).
