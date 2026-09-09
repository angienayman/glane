"""
Forager Score engine.

Implements the 5-pillar weighted scoring model:
  Ingredient Integrity, Material & Sourcing, Transparency,
  Community Trust, Accessibility.

Weights are category/subcategory-specific (see WEIGHT_TABLE). Falls back
to the standard Food weights if no override is defined.

Includes one deliberate guardrail beyond the raw weighted average:
a brand with very weak Ingredient Integrity is capped at the lowest
tier regardless of composite score, so strong Transparency/Accessibility/
Community numbers can't paper over a brand that isn't actually clean.
This directly implements recommendation #2 from the Forager Score
methodology doc (see the project's glane-score-methodology.md).
"""

PILLARS = [
    "ingredient_integrity",
    "material_sourcing",
    "transparency",
    "community_trust",
    "accessibility",
]

# Default weights (standard, category-agnostic).
#
# Rebalanced a second time, at the user's direction, from 40/20/10/20/10.
# The first rebalance (see git history / methodology doc for the
# 30/20/15/20/15 -> 40/20/10/20/10 move) fixed Transparency/Accessibility
# punishing small brands without a compliance budget. This second move is
# about a different problem: the *scoring rubric itself*, not just the
# weights, was treating "absence of synthetic ingredients" as the whole
# ingredient-quality story, with no way to give credit for simple,
# ancestral, minimally-processed, animal-based, pasture-raised, or
# regeneratively-farmed ingredients as a *positive* quality signal in
# their own right. In practice this meant brands built on real whole-food
# inputs (grass-fed tallow, beeswax, bone broth) got the same treatment as
# any other brand as long as they avoided synthetics, while "vegan" or
# "eco-conscious" framing was implicitly treated as a point in a brand's
# favor even with no ingredient-quality evidence behind it. Ingredient
# Integrity and Material & Sourcing were rewritten (see the methodology
# doc's pillar definitions) to explicitly credit ancestral/whole/
# regenerative quality either way — a brand isn't scored up for being
# vegan, or down for not being vegan; it's scored on what's actually in
# it and where it actually came from. Weight moved further onto those two
# pillars (65% combined, up from 60%) and off Community Trust and
# Accessibility, which are real signals but shouldn't outweigh the
# ingredients/sourcing question this app exists to answer.
#
# Also added in this pass: Ingredient Integrity and Transparency now
# explicitly credit NAMED, independently-verifiable third-party testing
# for glyphosate, mycotoxins/mold, heavy metals, and microplastics as a
# strong positive signal (not just "no synthetic ingredients") — and, in
# the other direction, a genuine independent test finding one of these
# contaminants present is treated as a real negative, not something a
# strong Community Trust or Accessibility score can outweigh. A brand's
# own "we test for X" claim, with no named lab and no accessible
# certificate of analysis, is scored as a real but partial signal — not
# equivalent to a brand where that claim is independently confirmable.
# This surfaced during a founder-directed audit of six brands the founder
# expected to be Gold-tier (Primally Pure, Lineage Provisions, Taylor
# Dukes Wellness, Cowboy Colostrum, Equip, MASA Chips) — see database.py
# and the methodology doc's implementation notes for what that audit
# actually found brand-by-brand.
DEFAULT_WEIGHTS = {
    "ingredient_integrity": 0.45,
    "material_sourcing": 0.25,
    "transparency": 0.10,
    "community_trust": 0.15,
    "accessibility": 0.05,
}

# Per-subcategory overrides (slug -> weights dict). Only include pillars
# that differ from the standard model; unlisted pillars are weighted 0
# for that subcategory (matches the "Protein Powder" example in the
# methodology doc, which drops Material & Sourcing entirely).
#
# Rebalanced in the same direction as DEFAULT_WEIGHTS above: whichever
# pillar is the real "is this product actually clean" signal for the
# category (Ingredient Integrity for Protein Powders, Material & Sourcing
# for Clothing, since ingredients aren't the relevant axis there) absorbs
# the zeroed-out pillar's weight, with a modest trim to Accessibility to
# keep Community Trust from becoming disproportionate.
WEIGHT_TABLE = {
    "protein-powders": {
        "ingredient_integrity": 0.55,
        "material_sourcing": 0.0,
        "transparency": 0.15,
        "community_trust": 0.20,
        "accessibility": 0.10,
    },
    # Clothing/textiles: "ingredients" aren't the relevant axis, fabric &
    # supply-chain sourcing is. Matches the Clothing example in the
    # methodology doc.
    "natural-fabrics": {
        "ingredient_integrity": 0.0,
        "material_sourcing": 0.55,
        "transparency": 0.15,
        "community_trust": 0.20,
        "accessibility": 0.10,
    },
}

# Ingredient Integrity floor: below this, tier is capped at "Needs
# Improvement" no matter how high the composite score is.
INTEGRITY_FLOOR = 50

TIERS = [
    (90, "Forager Gold", "#C99A2E"),
    (80, "Forager Approved", "#2F5A3B"),
    (70, "Forager Considered", "#6F8568"),
    (0, "Needs Improvement", "#A8532F"),
]


def weights_for(subcategory_slug):
    return WEIGHT_TABLE.get(subcategory_slug, DEFAULT_WEIGHTS)


def compute_score(pillars: dict, subcategory_slug: str):
    """
    pillars: dict with keys from PILLARS, values 0-100 (None allowed,
             treated as 0 and excluded from the weight normalization).
    Returns: (score:int, tier_name:str, tier_color:str)
    """
    weights = weights_for(subcategory_slug)

    total_weight = 0.0
    weighted_sum = 0.0
    for pillar in PILLARS:
        value = pillars.get(pillar)
        weight = weights.get(pillar, 0.0)
        if value is None or weight == 0:
            continue
        weighted_sum += value * weight
        total_weight += weight

    if total_weight == 0:
        score = 0
    else:
        # normalize in case a pillar was skipped (e.g. missing data)
        score = round(weighted_sum / total_weight)
        score = max(0, min(100, score))

    tier_name, tier_color = "Needs Improvement", "#B8552E"
    for floor, name, color in TIERS:
        if score >= floor:
            tier_name, tier_color = name, color
            break

    # The Integrity Floor only applies where Ingredient Integrity is
    # actually a weighted pillar for this subcategory (e.g. food,
    # personal care). For subcategories like Clothing where it's
    # deliberately weighted at 0 (fabric/sourcing is the relevant axis,
    # not "ingredients"), there's no integrity signal to floor on —
    # treating an n/a pillar as 0 would wrongly cap every brand.
    integrity_weight = weights.get("ingredient_integrity", 0.0)
    integrity = pillars.get("ingredient_integrity")
    if integrity_weight > 0 and (integrity or 0) < INTEGRITY_FLOOR and tier_name != "Needs Improvement":
        tier_name, tier_color = "Needs Improvement", "#B8552E"

    return score, tier_name, tier_color
