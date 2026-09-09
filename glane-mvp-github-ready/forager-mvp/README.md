# Forager MVP

**Branding history.** The app launched as "Forager," was briefly renamed to
"Glane" after a trademark/domain check turned up a crowded name in this
space (a funded, Danone-backed CPG brand called Forager Project, an
existing same-year "Forager" botanical-discovery app, no available
`.com`/`.app` domain, and multiple unrelated registered FORAGER
trademarks), and has since been renamed back to **Forager** by direct
request — the crowded-name concerns above are still real and worth
resolving with a proper trademark/domain search before this goes anywhere
public, but "Forager" is the name in use in this codebase now. Every page,
the scoring model (`forager_score.py`), and the header logo were reverted
along with the name; the logo returned to the original hand-drawn leaf mark
from the very first prototype (redrawn in the current color palette) rather
than the sun/moon mark built specifically for "Glane." The one thing that
was never touched either way: the SQLite file has stayed named `forager.db`
throughout, so anyone running the app locally never lost data across either
rename — it's an internal filename with no user-facing exposure.

A working (not just a mockup) first slice of Forager: browse **all four**
categories — Food, Household, Personal Care, and Clothing — on the web, see
brands scored with the real Forager Score formula, and click through to real
brand sites via affiliate-style links. Reviews are intentionally not built
yet (see "What's deliberately left out" below).

**Every brand seeded here is now a real, individually researched company —
no fictional placeholders remain.** One subcategory with no
sufficiently-researched real candidate yet (Raw Dairy) is seeded empty rather
than filled with fiction. See "Where the brand data comes from" below for
sourcing and honesty caveats.

Users can also suggest a brand Forager is missing directly from the home
page — see "Suggest a brand" below for how that review queue works.

## Visual design system

The look was redesigned from the original earthy-crunchy palette to a
crisper, more editorial system aimed at the primary audience (women in their
20s–40s), built off a Canva reference the user shared, and deliberately
distinct from typical "vibe-coded" AI-app defaults (no generic purple
gradients, no default shadcn look).

- **Typography:** Playfair Display (serif, headlines/wordmark/brand names —
  high-contrast strokes, ball terminals, matches the Forager logo mark) +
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
  colors re-mapped to the new palette (`forager_score.py`'s `TIERS` list).
- Every hardcoded color in the templates was swept and reassigned to the new
  token set — nothing is still on the old `#FBF7EE`/`#2A2620`/`#B8552E`
  palette.
- **Logo:** a two-leaf sprig mark, `static/img/logo-sprig.png`, referenced
  from `templates/home.html`'s `.brand-lockup` block next to "Forager" set
  in Playfair Display, styled with `.brand-wordmark` /
  `.logo-sprig` in `static/css/style.css`. This replaced an earlier
  hand-inked single-leaf SVG that didn't match the brand reference the user
  provided; several attempts to redraw that reference as SVG (matching its
  leaf silhouette, the U-shaped vein cutouts, the tapered stem) came close
  but kept drifting from the source, so the actual reference image was used
  instead — cropped to just the icon and given a transparent background
  (`static/img/logo-lockup.png` holds the full icon+wordmark version at
  600×600, useful for a future hero/splash placement or favicon source). A
  different mark — a hand-inked sun/moon ring over a water reflection,
  paired with "Glane" in a different serif — was built specifically for the
  brief "Glane" rename and has been removed along with it; it doesn't apply
  to "Forager" and there's nothing left referencing it.
- **Category icons:** the four category tiles (Food/Household/Personal
  Care/Clothing) were redrawn as clean single-concept line icons — leaf,
  spray bottle, droplet, hanger — replacing a generic icon set where the
  Personal Care icon was actually a map pin (a leftover mismatch from
  earlier iteration, not an intentional metaphor).

All source of truth for colors is in `static/css/style.css`'s `:root`
block plus `forager_score.py`'s `TIERS` list — change the design system by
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
maps 1:1 to a page/route, `forager_score.py` and `database.py` are the parts
worth porting as-is), and a fresh session with normal internet access can
scaffold that for you.

## Running it

```
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5050. The database (`forager.db`) is created and
seeded automatically on first run with all four categories active — Food (12
subcategories), Household (4), Personal Care (8), and Clothing (1) — 133 real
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
- **Food › Supplements** (10) — Lineage Provisions, Cowboy Colostrum, Pasture
  Brothers, Prima, Puori, Taylor Dukes Wellness, Arrae, Cymbiotika, Just
  Ingredients, Biohacking Bestie (see "Three brands named directly" below).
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
- **Personal Care › Skin Care** (24) — Ursa Major, Three Ships Beauty, Earth
  Harbor Naturals, A'del Natural Cosmetics, Primally Pure, Native, Rowe
  Casa Organics, Earthley, Nimi, The Ordinary, Evereden, Weleda, VanMan,
  Babo Botanicals, Tubby Todd, Pipette, Mustela, Frøya Organics, Blissoma,
  OSEA Malibu, Chagrin Valley Soap & Salve, Activist Skincare, Young
  Goose, Sun and Moon Natural Skincare (the last two from "Three brands
  named directly" below; the four before that from the Sustainably Kind
  Living batch — see that section below for
  details). The Ordinary/Evereden/
  Weleda/VanMan batch: The Ordinary is scored as a transparency-and-efficacy
  brand rather than a "clean" one (best-in-class ingredient-percentage
  disclosure, but flagged synthetic irritants and a 2.1/5 corporate
  Trustpilot score); Evereden's EWG Verified status is confirmed directly on
  EWG's own database, but the brand tests on animals in mainland China and
  isn't cruelty-free certified; Weleda's NATRUE certification is confirmed
  on both Weleda's and NATRUE's own sites, with its biodynamic-sourcing
  story noted as uncertified; VanMan carries no third-party certification at
  all and isn't vegan (tallow, beeswax, honey), but has a large, genuinely
  positive independent review base. A later baby/family batch (Babo
  Botanicals, Tubby Todd, Pipette, Mustela) came from brands you suggested
  through the live `/suggest` form: Babo Botanicals holds a real,
  independently-confirmed EWG VERIFIED seal, but independent third-party lab
  testing (Lead Safe Mama, 2025) found detectable lead, cadmium, and arsenic
  in three of its EWG-Verified products, including two baby sunscreens —
  worth knowing regardless of the certification; Tubby Todd's flagship
  ointment rates Low Hazard on EWG, but a minority of reviews report rashes
  from its body-wash line, and its claimed Leaping Bunny status couldn't be
  independently re-confirmed (leapingbunny.org returned server errors);
  Pipette is widely described as "EWG Verified" by the brand and third-party
  sites, but that badge did not appear on EWG's own product or
  verified-program pages during this research, so it isn't badged here;
  Mustela has the strongest directly-confirmed certification of the four
  (a dozen-plus EWG VERIFIED products) but PETA states outright it hasn't
  signed PETA's cruelty-free pledge. Frøya Organics (added from a direct
  suggestion) discloses ingredients and runs a public SkinSAFE allergen
  listing, but isn't USDA Organic/Ecocert certified despite its "Organics"
  name, never discloses an actual manufacturing location, and shows a stark
  split between a 4.7/5 Trustpilot average and a 2.4/5 independent
  Thingtesting score plus 50 BBB complaints over three years.
- **Personal Care › Hair Care** (13) — Attitude, Ursa Major, Sienna
  Naturals, Nécessaire, Roz, Prose, Curlsmith, VERB, AG Care, Monat,
  Innersense Organic Beauty, Rahua, OUAI. (Its one fictional brand, Meadow &
  Mane, was removed on request; real brands replaced it across three
  batches.) Ursa Major and Attitude each also appear under Skin Care /
  Non-Toxic Cleaning respectively — same company, a separate real product
  line, scored independently since the ingredients differ. Innersense holds
  real B Corp and Leaping Bunny certifications but has surprisingly thin
  independent review coverage for its market tenure; Rahua's Amazonian
  sourcing story is specific but self-reported (no named third-party
  auditor), and its 2.4/5 Trustpilot rating reflects real, current
  customer-service complaints; OUAI isn't formulated as a clean-ingredient
  brand — EWG's own hazard data for its tracked products comes back
  Moderate rather than Low — and it's now owned by Procter & Gamble
  (acquired 2021).
- **Personal Care › Oral Care** (4) — Redmond, Zebra, Primals, Suri. Primals
  makes bamboo-handled, boar/horse-bristle toothbrushes — a genuinely
  plastic/nylon/BPA/PFAS-free material choice by construction, though its
  "1 million humans, 5,000+ clinicians" marketing stats have no cited source
  and its "ethically sourced" bristle claim has no documentation. Suri is
  the strongest of this pair: a real, B Lab-audited B Corp certification
  (88.9/100), a repairable non-sealed handle, and an actual mail-back
  composting program for brush heads — offset by a documented independent
  test reporting a ~6-month brush failure and a premium price ($122-$142)
  that's the weakest pillar in its score.
- **Personal Care › Makeup** (8) — A'del Natural Cosmetics
  (moved here from Skin Care — same brand, same score), ILIA, OGEE, Araza
  Beauty, Lauren Brooke Cosmetiques, River Organics, Piper Blue, Axiology
  (the last five from the Sustainably Kind Living batch — see that section
  below). ILIA's
  Leaping Bunny status is corroborated by an independent cruelty-free
  directory rather than confirmed directly on leapingbunny.org (which
  returned server errors during research) — worth re-checking before
  treating that one as fully first-party-verified. OGEE's Leaping Bunny
  and NSF/ANSI 305 Organic certifications were both confirmed directly on
  the certifying bodies' own sites.
- **Personal Care › Feminine Products** (4) — Cora, Rael, LOLA, The Honey Pot.
- **Personal Care › Intimacy Products** (3) — Maude, Good Clean Love, Coconu.
- **Personal Care › Fragrance** (new subcategory, 6) — Abel, Henry Rose,
  Heretic Parfum, The 7 Virtues, Vyrao, For Strange Women. From the
  Sustainably Kind Living batch — see that section below for details.
- **Personal Care › Nail Polish** (new subcategory, 16) — Habit Cosmetics,
  786 Cosmetics, Ten Over Ten, Butter London, Nails Inc, Spa Ritual, Kure
  Bazaar, Mischo Beauty, Zoya, Nailtopia, Jolie Vegan, 10 Free Life, Ella +
  Mila, Essie, Sally Hansen Good.Kind.Pure, Pear Nova. From the
  Sustainably Kind Living batch — see that section below for details.
- **Clothing › Natural Fabrics** (7) — Pact, Quince, Ryker, NADS, Woolx, Aizome, Q for Quinn (organic-cotton and Responsible Wool Standard-certified basics — a real, separate company from Quinn Snacks under Food › Clean Snacks, not the same brand under two names).

**133 real brands total** (99 before the Sustainably Kind Living batch, 130
after it, then 3 more named directly — Biohacking Bestie, Young Goose, Sun
and Moon Natural Skincare — see those sections below). An earlier pass
seeded 6 fictional placeholder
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
and Native all land at "Forager Considered" or "Needs Improvement" for
exactly this reason — including Native and The Honey Pot, both mainstream
brands with real independent-review caveats or public controversies behind
their scores — it's the Forager Score doing its job, not a placeholder.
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
rated" until Forager actually has reviews to show. If you want seed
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

## Forager Score weighting was rebalanced

The original weights (Ingredient Integrity 30% / Material & Sourcing 20%
/ Transparency 15% / Community Trust 20% / Accessibility 15%) meant a
brand with genuinely excellent ingredients but no independently-published
proof of it — common for small, newer, or bootstrapped brands — could get
capped in the 70s-low-80s. At your direction, `forager_score.py`'s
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

**No brand currently reaches "Forager Gold" (90+), even after this
rebalance and re-review.** The top score in the dataset is Earth Harbor
Naturals at 86. That's not a bug being left unfixed — it's the honest
result of actually re-checking the highest scorers rather than inflating
numbers to hit a round target. If you'd rather brands be able to reach
Gold more easily, the honest levers are: keep researching until a brand's
real profile is genuinely excellent across all five pillars, or
deliberately lower the Gold cutoff below 90 (a labeling change, not a
correctness one) — happy to do either on your call.

## Forager Score weighting was rebalanced again — this time it's the rubric, not just the weights

Your direction this time was specific: more weight should go to simple,
real ingredients — animal-based, ancestral, high-quality, regenerative,
pasture-raised — not to a brand being "vegan" or "eco-conscious." That's a
different kind of change than the first rebalance above. The weights did
move again — `DEFAULT_WEIGHTS` is now **Ingredient Integrity 45% /
Material & Sourcing 25% / Transparency 10% / Community Trust 15% /
Accessibility 5%**, with the Protein Powders and Clothing/Natural Fabrics
overrides shifted the same direction — but the more important change is to
what Ingredient Integrity and Material & Sourcing actually reward.

Both pillars used to treat "no synthetic ingredients" as the whole
ingredient-quality story, which left no way to give credit for simple,
whole, ancestral, or regeneratively-farmed ingredients as a *positive*
signal — and it meant "vegan" or "plant-based" framing was doing quiet,
unearned work as an implicit clean-signal, while animal-derived
ingredients got flagged as a caveat by default. Both pillars are now
written to score what an ingredient actually is and how it was actually
produced: a grass-fed tallow balm and a seed-oil-laden "vegan" alternative
are judged on those facts, not on which one sounds more modern. This
applies outside food too — tallow, beeswax, wool, leather, and animal-hair
bristles are now scored on traceable/humane sourcing the same way
"grass-fed" is scored for beef, not treated as an ethical minus by
default. Full rubric language is in `claude/glane-score-methodology.md`.

**This required auditing the existing 99-brand dataset, not just brands
added going forward**, since the old framing could have quietly
under-scored brands already in the system. The audit grepped
`database.py` for "vegan," "plant-based," and "seed oil" mentions and
manually reviewed every match — including the entire Protein Powders
subcategory, since animal-vs-plant framing shows up most there — and found
the dataset already well-calibrated except for two brands whose own
`why_clean` copy had framed genuinely ancestral ingredients as something
for "vegan-leaning shoppers" to be cautious about, rather than as the
quality signal they are:

- **VanMan** — Ingredient Integrity 68→78, Material & Sourcing 55→68.
  Grass-fed beef tallow, raw beeswax, and honey were previously scored as
  merely "not synthetic"; now scored as the traditional-fat formulation it
  actually is. Score moved 62→70, crossing from "Needs Improvement" into
  "Forager Considered." Transparency (50, unchanged) is the real remaining
  gap — still no third-party audit behind the "grass-fed" claim, a
  separate issue from ingredient quality itself.
- **Primals** — Ingredient Integrity 58→66, Material & Sourcing 50→58.
  Bamboo-and-animal-hair-bristle construction was previously scored with
  the bristles' animal origin read as a downside; now scored as the
  traditional-materials choice it is. Score moved 57→62 — a real
  improvement, but Transparency (47) still holds it in "Needs
  Improvement": unsourced scale statistics and no documentation for the
  "100% Ethically Sourced" bristle claim specifically.

No other brand needed correction under the new rubric. The new top score
in the dataset is **89** (Earth Harbor Naturals — same brand, same
evidence, moved up by the reweighting itself since its Ingredient
Integrity and Material & Sourcing were already strong). Still no brand
reaches "Forager Gold" (90+).

## Six brands flagged for Gold — real research, not forced scores

A follow-up request named six specific brands expected to score Gold-tier
(Primally Pure, Lineage Provisions, Taylor Dukes Wellness, Cowboy
Colostrum, Equip, MASA Chips) and asked that avoiding/testing for
microplastics, mycotoxins/mold, and glyphosate be explicitly weighted.
That rubric addition is now in Ingredient Integrity and Transparency's
definitions (`claude/glane-score-methodology.md`): named, independently
checkable contaminant testing earns real credit; a self-attested claim
with no named lab earns partial credit; an independently confirmed
contaminant finding is treated as a real negative no other pillar can
outweigh.

Each of the six was then individually researched — not just rescored
against the new rubric on the numbers already in the database. **None
reached Gold, and several moved down on genuine new findings, not just
sideways:**

- **Primally Pure** (85→74, Forager Approved→Forager Considered) — the
  ingredients themselves are genuinely good (EWG Low Hazard), but an
  active FTC referral over unsubstantiated 2025 sunscreen-safety
  marketing (the brand never responded to BBB National Programs' formal
  inquiry) is a real transparency failure, and Community Trust was
  brought down to match a thin, mixed record (BBB C+, unresolved
  complaint).
- **Lineage Provisions** (83→80, stays Forager Approved) — its named lab
  (Light Labs) is confirmed real, but the specific claim that a consumer
  can pull a batch certificate of analysis wasn't confirmable, and
  multiple independent Trustpilot reviewers describe the same checkout
  dark pattern (unwanted items silently added to cart).
- **Taylor Dukes Wellness** (76→~70, stays Forager Considered) — no
  negative findings, but no third-party review platform presence
  anywhere (no Trustpilot, no BBB) and an NSF certification claim that
  couldn't be confirmed on NSF's own site.
- **Cowboy Colostrum** (78→64, Forager Considered→Needs Improvement) — the
  sharpest correction. Independent product-safety advocate Tamara Rubin
  (Lead Safe Mama) lab-tested the Vanilla flavor in early 2026 and found
  detectable lead and arsenic, on exactly the axis this rebalance was
  meant to weight.
- **Equip** (77→71, stays Forager Considered) — its Community Trust
  problem (a 2.1/5 Trustpilot pattern around undisclosed subscriptions)
  turned out to be current and ongoing, with the most recent matching
  complaint dated days before this research, not a resolved legacy
  issue.
- **MASA Chips** (81→73, Forager Approved→Forager Considered) — no USDA
  Organic certification exists despite the "organic corn" claim, and its
  sister product from the same parent company, Vandy Crisps, was
  independently lab-tested and found to contain unsafe lead and cadmium
  levels — not a test of MASA's own chips, but the only independent
  contaminant data that exists for anything this company makes.

**That last finding also triggered a correction to Vandy Crisps itself**
(82→65, Forager Approved→Needs Improvement) — not one of the six named, but
the same research pass that surfaced it made it impossible to leave
unaddressed. SimpleLab testing commissioned by Lead Safe Mama in October
2024 found lead and cadmium in Vandy Crisps exceeding the Baby Food
Safety Act's proposed action levels, with no public brand response found.

The dataset's top score is still **89** (Earth Harbor Naturals) and still
zero brands reach Forager Gold. Full brand-by-brand evidence, sourcing, and
the specific before/after pillar numbers are in
`claude/glane-score-methodology.md`'s implementation notes.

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

## Sustainably Kind Living batch — 31 new brands, two new subcategories

A source scan of sustainablykindliving.com surfaced real, currently-operating
clean-lifestyle brands not yet in Forager. After research (same evidence-first
discipline as everything above, run across 8 parallel research passes plus
follow-up verification), 31 of 32 candidates were added — bringing the total
from 99 brands to 130:

- **Skin Care** (4 new): Blissoma, OSEA Malibu, Chagrin Valley Soap & Salve,
  Activist Skincare.
- **Makeup** (5 new): Araza Beauty, Lauren Brooke Cosmetiques, River
  Organics, Piper Blue, Axiology.
- **Fragrance** (6 brands — new subcategory under Personal Care): Abel,
  Henry Rose, Heretic Parfum, The 7 Virtues, Vyrao, For Strange Women.
- **Nail Polish** (16 brands — new subcategory under Personal Care): Habit
  Cosmetics, 786 Cosmetics, Ten Over Ten, Butter London, Nails Inc, Spa
  Ritual, Kure Bazaar, Mischo Beauty, Zoya, Nailtopia, Jolie Vegan, 10 Free
  Life, Ella + Mila, Essie, Sally Hansen Good.Kind.Pure, Pear Nova.

Both new subcategories use the default pillar weights (45/25/10/15/5) — no
category-specific override, same treatment as Makeup and Oral Care when
they were added.

**One candidate deliberately excluded:** Sana Jardin was researched and
scored, but its own site currently shows it's no longer accepting orders.
Since every brand page links straight to the brand's purchase page, listing
a non-operating brand would actively mislead users — it was left out rather
than force an addition.

**The sharpest findings from this batch** (reported plainly, not softened,
per the project's standing discipline that an independent negative finding
can't be offset by other pillars or by the brand's own marketing):

- **Nails Inc** markets a "silicone-free, 21-free" line, but the brand's own
  published ingredient list for that exact product includes Dimethicone and
  Trimethylsiloxysilicate — both silicones. That's the brand's own
  disclosure contradicting its own marketing, not an unconfirmed claim.
- **Nailtopia** markets itself as clean/non-toxic, but EWG Skin Deep rates 7
  of the 9 Nailtopia products it tracks "High Hazard," with zero rated "Low
  Hazard."
- **Kure Bazaar**'s own authorized retailer states directly that current
  in-stock bottles can't be guaranteed to meet the brand's marketed
  "10-Free" standard — a retailer-confirmed inconsistency, not a critic's
  inference.
- **Essie** and **Sally Hansen Good.Kind.Pure** both market vegan/cruelty-free
  language that an independent cruelty-free reviewer directly disputes;
  Sally Hansen's parent company, Coty, is independently documented as
  testing on animals where legally required.
- **Zoya** has a severe, current Trustpilot pattern (1.5/5 from 34 reviews,
  91% one-star) describing unfulfilled orders and unprocessed refunds —
  independent of ingredient quality, and weighted accordingly.
- **Henry Rose** has the strongest verified certification stack of any
  fragrance brand in this batch (EWG Verified, Leaping Bunny, Cradle to
  Cradle Gold) but also the worst independently-documented Community
  Trust (BBB rates it F).
- Five brands in this batch — 10 Free Life, Essie, Kure Bazaar, Nails Inc,
  Nailtopia, and Sally Hansen Good.Kind.Pure — score below the 50-point
  Ingredient Integrity floor and land in "Needs Improvement" regardless of
  their other pillars.

Several factual corrections were also made against the source roundup's own
claims, where current brand reality differs: Habit Cosmetics is ~90%
plant-based today, not 75%; 786 Cosmetics markets "21-free," not "3-free"
(though the 21 items are never itemized); Essie's current line is 8-free,
not the commonly-repeated 10-free; Zoya has moved from "5-free" to what it
now calls "Big 12 Free."

## Three brands named directly: Biohacking Bestie, Young Goose, Sun and Moon Natural Skincare

A follow-up request named three specific brands (133 brands total now).
All three land at "Needs Improvement" — not because anything bad was
found, but because none of them has much independently verifiable
evidence behind its claims yet:

- **Biohacking Bestie** (Food › Supplements) — a targeted-formula
  supplement line from Aggie Lal, a real, publicly identifiable wellness
  podcast host. On-site badges claim GMP, an "FDA Registered Facility,"
  and "NSF" status, but none names a specific registration number or
  which NSF program applies (NSF runs several distinct certification
  programs — GMP registration and Certified for Sport aren't
  interchangeable), and none could be independently confirmed on NSF's or
  the FDA's own public registries. "Free from the Nasty 12" is the
  brand's own defined exclusion list, not a standardized industry term.
  "3rd Party Tested for Safety" is claimed with no lab named and no
  accessible certificate of analysis. Community Trust is thin and mostly
  unconfirmable (Trustpilot has a page for the brand that couldn't be
  loaded during research; a review aggregator shows only 2 reviews).
  Worth knowing before ordering: a 15% restocking fee on returns, and
  international orders ship with customs/duties unpaid by the brand and
  no refund for customs seizures.
- **Young Goose** (Personal Care › Skin Care) — a premium "longevity
  skincare" line built around NAD+ precursors, peptides, resveratrol, and
  exosomes. EWG Skin Deep independently rates 5 of its products directly
  on EWG's own database: 3 Low Hazard, 2 Moderate Hazard, with EWG itself
  flagging "Fair"/"Limited" underlying data. Worth stating plainly on
  exosomes, its most-marketed ingredient: independent dermatologists
  quoted by NBC News (2026) describe them as promising but
  under-regulated — no exosome cosmetic product has FDA approval, the FDA
  issued a 2020 warning specifically about misleading efficacy claims for
  regenerative products containing exosomes, and whether exosomes even
  stay stable in an over-the-counter formula is called "unknown and
  fairly unlikely" by dermatologists interviewed. No Leaping Bunny or
  PETA cruelty-free certification was found. Independent review coverage
  is thin and mixed — alongside positive before/after write-ups, a
  minority of reviewers report irritation or eczema flare-ups from
  specific products.
- **Sun and Moon Natural Skincare** (Personal Care › Skin Care) — a
  small, handmade line built on grass-fed beef tallow and essential oils
  rather than synthetic preservatives. Under the current rubric (see
  "Forager Score weighting was rebalanced again" above), that ancestral,
  whole-ingredient formulation earns real credit on its own terms, the
  same treatment as VanMan and Primals. It's also the least independently
  documented brand added in any batch so far: no founder name, no named
  farm or sourcing region beyond "grass-fed," no full published INCI
  ingredient list, no EWG listing, no certification, and no Trustpilot,
  BBB, or other independent review-platform presence found anywhere — its
  only visible sales channels are its own Shopify store and a few
  marketplace listings (eBay, Mercari) with no aggregated rating shown.
  Genuinely the most affordable brand added in a while ($6.50–$40).

## Processing-level and seed-oil-free badges (Food category only)

After reviewing a competitor app, Olive (oliveapp.com — see
`claude/olive-methodology-analysis.md` in the project docs), one pattern
was worth adopting on top of Forager's own scoring, not instead of it: a
glanceable badge that tells you at a glance whether a food is whole,
minimally processed, or ultra-processed, and whether it's free of seed
oils — without waiting to read the full "Why it's clean" writeup.

Two new fields were added, `processing_level` and `seed_oil_free`, and
they show up as badges on both the category browse pages and the brand
detail page, styled distinctly from certification badges (sage/forest for
positives, a plain terracotta-tinted caution — not a hazard warning — for
"Ultra-processed" and "Contains Seed Oils").

**This is an editorial display layer, not a scoring change.** Neither
field feeds into `compute_score()` in `forager_score.py`. The Forager Score
itself is unchanged — same five weighted pillars, same formula. These are
just honest, glanceable tags layered on top, the same way a nutrition
label sits next to (not instead of) a store's own quality standards.

**Why Food only, not every category.** The two fields were scoped to the
Food category specifically after researching Blissoma, a Personal Care
brand that uses seed oils deliberately, as a positive whole-plant carrier
oil ingredient. That's the opposite of what "seed oil free" signals in a
food/cooking-oil context. Rather than force a food-specific framework
(NOVA-style processing levels, seed-oil avoidance) onto categories where
it doesn't map cleanly — personal care, clothing, household — both fields
are left `NULL` outside Food, and the badges simply don't render for
those brands.

**Coverage.** All 39 Food-category brands were reviewed; 35 were
confidently classified using evidence already present in their existing
research (`why_clean` and `badges` copy). Four supplement brands —
Arrae, Biohacking Bestie, Cymbiotika, and Puori — were deliberately left
unclassified for `processing_level` rather than guessed, because their
existing research didn't describe ingredient composition in enough
detail to responsibly assign a processing tier. `seed_oil_free` is set
for brands whose research explicitly confirms or contradicts seed-oil
use; it's `NULL` (no badge shown) for brands where that wasn't
established either way.

## Where a low score is about missing proof, not bad ingredients

Brand detail pages now show a distinct callout — separate from the "Why
it's clean" write-up — whenever a real gap in independent verification
(no named testing lab, no third-party certification found, a Trustpilot
score that doesn't match the marketing, etc.) is a material reason the
score isn't higher. 40 brands currently carry this flag, including Q for
Quinn, Arrae, Cora, Rael, LOLA, ILIA, The Ordinary, Evereden, Weleda, VanMan,
Babo Botanicals, Tubby Todd, Pipette, Mustela, Innersense, Rahua, OUAI, and
now Frøya Organics, Primals, and Suri. It's meant to make the "why isn't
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
picks, because it's a real computation over `forager_score.py`'s pillar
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
app: a user telling Forager about a brand is a lead, not a publish trigger.

**The flow has now been used for real, twice**: an initial batch of seven
(Innersense, Rahua, OUAI, Babo Botanicals, Tubby Todd, Pipette, Mustela)
and a follow-up batch of three (Frøya Organics, Primals, Suri) were
submitted through the live `/suggest` form on the deployed app, researched
the same way as every other brand here, and added to Skin Care, Hair Care,
and Oral Care — see "Where the brand data comes from" above for what the
research found on each. The Primals/Suri submission also doubled as a
naming disambiguation exercise: "Primals" isn't an obvious brand name on
its own, and there's a separate, unrelated company ("Primal Life
Organics") that also sells a toothbrush — research confirmed which one the
suggestion actually pointed to (primals.shop, a bamboo/boar-bristle
toothbrush maker) before anything was added.

## What's here

- `app.py` — routes: home, category select (generic — works for any active
  category via `/<category_slug>`), brand browse (with sort) at
  `/<category_slug>/<subcategory_slug>`, brand detail (ranked by real
  composite Forager Score, not a raw pillar), a real **"Start choosing"
  quiz** at `/quiz` (see below), a public **"Suggest a brand"** form at
  `/suggest` (see below), and an **HTTP Basic Auth-gated** admin CRUD at
  `/admin` for adding/editing/deleting brands plus a suggestion review queue
  at `/admin/suggestions` (see "Auth on `/admin`" below for setup).
- `forager_score.py` — the actual scoring engine: 5-pillar weighted average,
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
   `forager-admin-changeme`, which is fine for `python app.py` on your own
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
