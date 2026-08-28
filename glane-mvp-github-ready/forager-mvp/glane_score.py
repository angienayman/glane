"""
Glane Score engine.

Implements the 5-pillar weighted scoring model:
  Ingredient Integrity, Material & Sourcing, Transparency,
  Community Trust, Accessibility.

Weights are category/subcategory-specific (see WEIGHT_TABLE). Falls back
to the standard Food weights if no override is defined.

Includes one deliberate guardrail beyond the raw weighted average:
a brand with very weak Ingredient Integrity is capped at the lowest
tier regardless of composite score, so strong Transparency/Accessibility/
Community numbers can't paper over a brand that isn't actually clean.
This directly implements recommendation #2 from the Glane Score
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
# Rebalanced from the original 30/20/15/20/15 at the user's request:
# Transparency (proof of testing/certification) and Accessibility were
# pulling down brands with genuinely strong ingredients just because
# they're small enough not to have a compliance/PR budget for published
# lab reports. Ingredient Integrity — the actual "is this clean" signal —
# now carries the largest single weight, so a well-formulated indie brand
# can reach Gold without a third-party audit trail. Transparency and
# Accessibility still count, just as secondary signals rather than
# co-equal with the ingredients themselves. Community Trust is untouched:
# real reviews are a different kind of validation than brand-published
# proof, worth preserving at its original weight.
DEFAULT_WEIGHTS = {
    "ingredient_integrity": 0.40,
    "material_sourcing": 0.20,
    "transparency": 0.10,
    "community_trust": 0.20,
    "accessibility": 0.10,
}

# Per-subcategory overrides (slug -> weights dict). Only include pillars
# that differ from the standard model; unlisted pillars are weighted 0
# for that subcategory (matches the "Protein Powder" example in the
# methodology doc, which drops Material & Sourcing entirely).
#
# Rebalanced in the same direction and for the same reason as
# DEFAULT_WEIGHTS above: whichever pillar is the real "is this product
# actually clean" signal for the category (Ingredient Integrity for
# Protein Powders, Material & Sourcing for Clothing, since ingredients
# aren't the relevant axis there) gets weighted up by the same 10 points
# DEFAULT_WEIGHTS moved, Transparency and Accessibility get weighted down
# by 5 points each, and Community Trust is left untouched.
WEIGHT_TABLE = {
    "protein-powders": {
        "ingredient_integrity": 0.50,
        "material_sourcing": 0.0,
        "transparency": 0.15,
        "community_trust": 0.20,
        "accessibility": 0.15,
    },
    # Clothing/textiles: "ingredients" aren't the relevant axis, fabric &
    # supply-chain sourcing is. Matches the Clothing example in the
    # methodology doc.
    "natural-fabrics": {
        "ingredient_integrity": 0.0,
        "material_sourcing": 0.50,
        "transparency": 0.15,
        "community_trust": 0.20,
        "accessibility": 0.15,
    },
}

# Ingredient Integrity floor: below this, tier is capped at "Needs
# Improvement" no matter how high the composite score is.
INTEGRITY_FLOOR = 50

TIERS = [
    (90, "Glane Gold", "#C99A2E"),
    (80, "Glane Approved", "#2F5A3B"),
    (70, "Glane Considered", "#6F8568"),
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
