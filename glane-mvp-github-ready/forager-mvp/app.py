import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, abort, Response
from database import get_db, init_db
from forager_score import compute_score, PILLARS, weights_for

app = Flask(__name__)

# Basic HTTP auth on /admin and /admin/suggestions. Set ADMIN_USERNAME and
# ADMIN_PASSWORD as real environment variables before deploying anywhere
# reachable by people other than you — without them set, this falls back to
# admin/forager-admin-changeme for local development only, which is NOT safe
# to leave in place on a public URL.
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "forager-admin-changeme")


def require_admin_auth(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        auth = request.authorization
        if not auth or auth.username != ADMIN_USERNAME or auth.password != ADMIN_PASSWORD:
            return Response(
                "Admin access requires a username and password.",
                401,
                {"WWW-Authenticate": 'Basic realm="Forager Admin"'},
            )
        return view(*args, **kwargs)

    return wrapped


def brand_view(row, subcategory_slug):
    pillars = {p: row[p] for p in PILLARS}
    score, tier_name, tier_color = compute_score(pillars, subcategory_slug)
    return {
        "id": row["id"],
        "slug": row["slug"],
        "name": row["name"],
        "price_tier": row["price_tier"],
        "url": row["url"],
        "badges": [b for b in (row["badges"] or "").split(",") if b],
        "promo_text": row["promo_text"],
        "pillars": pillars,
        "score": score,
        "tier_name": tier_name,
        "tier_color": tier_color,
        "rating_avg": row["rating_avg"],
        "rating_count": row["rating_count"],
        "why_clean": row["why_clean"],
        "verification_note": row["verification_note"],
        "processing_level": row["processing_level"],
        "seed_oil_free": row["seed_oil_free"],
    }


@app.route("/")
def home():
    db = get_db()
    categories = db.execute("SELECT * FROM categories ORDER BY id").fetchall()
    all_rows = db.execute(
        """SELECT brands.*, subcategories.slug AS sub_slug, subcategories.name AS sub_name
           FROM brands JOIN subcategories ON brands.subcategory_id = subcategories.id"""
    ).fetchall()
    db.close()
    # rank by the actual composite Forager Score, not a single raw pillar
    all_picks = [dict(brand_view(r, r["sub_slug"]), sub_name=r["sub_name"]) for r in all_rows]
    picks = sorted(all_picks, key=lambda b: b["score"], reverse=True)[:3]
    return render_template(
        "home.html", categories=categories, picks=picks, brand_count=len(all_rows)
    )


@app.route("/<category_slug>")
def category_subcategories(category_slug):
    db = get_db()
    category = db.execute(
        "SELECT * FROM categories WHERE slug = ? AND active = 1", (category_slug,)
    ).fetchone()
    if not category:
        db.close()
        abort(404)
    subcats = db.execute(
        """SELECT subcategories.*, COUNT(brands.id) AS brand_count
           FROM subcategories LEFT JOIN brands ON brands.subcategory_id = subcategories.id
           WHERE category_id = ? GROUP BY subcategories.id ORDER BY subcategories.id""",
        (category["id"],),
    ).fetchall()
    db.close()
    return render_template("subcategories.html", category=category, subcats=subcats)


@app.route("/<category_slug>/<subcategory_slug>")
def brand_browse(category_slug, subcategory_slug):
    db = get_db()
    category = db.execute(
        "SELECT * FROM categories WHERE slug = ? AND active = 1", (category_slug,)
    ).fetchone()
    if not category:
        db.close()
        abort(404)
    subcat = db.execute(
        "SELECT * FROM subcategories WHERE slug = ? AND category_id = ?",
        (subcategory_slug, category["id"]),
    ).fetchone()
    if not subcat:
        db.close()
        abort(404)
    sort = request.args.get("sort", "score")
    rows = db.execute(
        "SELECT * FROM brands WHERE subcategory_id = ?", (subcat["id"],)
    ).fetchall()
    db.close()
    brands = [brand_view(r, subcategory_slug) for r in rows]
    if sort == "price":
        brands.sort(key=lambda b: len(b["price_tier"]))
    elif sort == "reviews":
        brands.sort(key=lambda b: b["rating_count"], reverse=True)
    else:
        brands.sort(key=lambda b: b["score"], reverse=True)
    return render_template(
        "brands.html", category=category, subcat=subcat, brands=brands, sort=sort
    )


QUIZ_PRIORITIES = {
    "ingredients": {
        "label": "Cleanest ingredients",
        "desc": "Rank Ingredient Integrity above everything else.",
    },
    "trust": {
        "label": "Real community trust",
        "desc": "Show me what other clean-living shoppers actually vouch for.",
    },
    "budget": {
        "label": "Budget-friendly",
        "desc": "Don't recommend something that breaks the bank.",
    },
}


@app.route("/quiz")
def quiz_start():
    db = get_db()
    rows = db.execute(
        """SELECT categories.*, COUNT(brands.id) AS brand_count
           FROM categories
           LEFT JOIN subcategories ON subcategories.category_id = categories.id
           LEFT JOIN brands ON brands.subcategory_id = subcategories.id
           WHERE categories.active = 1
           GROUP BY categories.id ORDER BY categories.id"""
    ).fetchall()
    db.close()
    categories = [c for c in rows if c["brand_count"] > 0]
    return render_template("quiz_step1.html", categories=categories)


@app.route("/quiz/<category_slug>")
def quiz_category(category_slug):
    db = get_db()
    category = db.execute(
        "SELECT * FROM categories WHERE slug = ? AND active = 1", (category_slug,)
    ).fetchone()
    if not category:
        db.close()
        abort(404)
    rows = db.execute(
        """SELECT subcategories.*, COUNT(brands.id) AS brand_count
           FROM subcategories LEFT JOIN brands ON brands.subcategory_id = subcategories.id
           WHERE category_id = ? GROUP BY subcategories.id ORDER BY subcategories.id""",
        (category["id"],),
    ).fetchall()
    db.close()
    subcats = [s for s in rows if s["brand_count"] > 0]
    if not subcats:
        abort(404)
    return render_template("quiz_step2.html", category=category, subcats=subcats)


@app.route("/quiz/<category_slug>/<subcategory_slug>")
def quiz_subcategory(category_slug, subcategory_slug):
    db = get_db()
    category = db.execute(
        "SELECT * FROM categories WHERE slug = ? AND active = 1", (category_slug,)
    ).fetchone()
    if not category:
        db.close()
        abort(404)
    subcat = db.execute(
        "SELECT * FROM subcategories WHERE slug = ? AND category_id = ?",
        (subcategory_slug, category["id"]),
    ).fetchone()
    if not subcat:
        db.close()
        abort(404)
    brand_count = db.execute(
        "SELECT COUNT(*) AS n FROM brands WHERE subcategory_id = ?", (subcat["id"],)
    ).fetchone()["n"]
    db.close()
    if not brand_count:
        abort(404)
    return render_template(
        "quiz_step3.html", category=category, subcat=subcat, priorities=QUIZ_PRIORITIES
    )


@app.route("/quiz/<category_slug>/<subcategory_slug>/<priority>")
def quiz_result(category_slug, subcategory_slug, priority):
    if priority not in QUIZ_PRIORITIES:
        abort(404)
    db = get_db()
    category = db.execute(
        "SELECT * FROM categories WHERE slug = ? AND active = 1", (category_slug,)
    ).fetchone()
    if not category:
        db.close()
        abort(404)
    subcat = db.execute(
        "SELECT * FROM subcategories WHERE slug = ? AND category_id = ?",
        (subcategory_slug, category["id"]),
    ).fetchone()
    if not subcat:
        db.close()
        abort(404)
    rows = db.execute(
        "SELECT * FROM brands WHERE subcategory_id = ?", (subcat["id"],)
    ).fetchall()
    db.close()
    if not rows:
        abort(404)
    brands = [brand_view(r, subcategory_slug) for r in rows]

    if priority == "ingredients":
        ranked = sorted(
            brands,
            key=lambda b: (
                b["pillars"]["ingredient_integrity"]
                if b["pillars"]["ingredient_integrity"] is not None
                else -1,
                b["score"],
            ),
            reverse=True,
        )
    elif priority == "trust":
        ranked = sorted(
            brands,
            key=lambda b: (
                b["pillars"]["community_trust"]
                if b["pillars"]["community_trust"] is not None
                else -1,
                b["score"],
            ),
            reverse=True,
        )
    else:  # budget
        ranked = sorted(brands, key=lambda b: (len(b["price_tier"]), -b["score"]))

    pick = ranked[0]
    runners_up = ranked[1:3]
    return render_template(
        "quiz_result.html",
        category=category,
        subcat=subcat,
        priority=priority,
        priority_label=QUIZ_PRIORITIES[priority]["label"],
        pick=pick,
        runners_up=runners_up,
    )


@app.route("/brand/<slug>")
def brand_detail(slug):
    db = get_db()
    row = db.execute(
        """SELECT brands.*, subcategories.slug AS sub_slug, subcategories.name AS sub_name
           FROM brands JOIN subcategories ON brands.subcategory_id = subcategories.id
           WHERE brands.slug = ?""",
        (slug,),
    ).fetchone()
    if not row:
        db.close()
        abort(404)
    rank_rows = db.execute(
        "SELECT * FROM brands WHERE subcategory_id = ?", (row["subcategory_id"],)
    ).fetchall()
    db.close()
    brand = brand_view(row, row["sub_slug"])
    brand["sub_name"] = row["sub_name"]
    # rank by the actual composite Forager Score, not a single raw pillar
    # (the same class of bug fixed on the home page — see brand_view()
    # sorting there)
    ranked_ids = [
        r["id"]
        for r in sorted(
            rank_rows,
            key=lambda r: compute_score({p: r[p] for p in PILLARS}, row["sub_slug"])[0],
            reverse=True,
        )
    ]
    rank = ranked_ids.index(row["id"]) + 1
    weights = weights_for(row["sub_slug"])
    return render_template("brand_detail.html", brand=brand, rank=rank, weights=weights)


# --- lightweight admin (NO AUTH -- add before deploying publicly) ---

@app.route("/suggest", methods=["GET", "POST"])
def suggest_brand():
    db = get_db()
    if request.method == "POST":
        form = request.form
        brand_name = (form.get("brand_name") or "").strip()
        if brand_name:
            db.execute(
                """INSERT INTO suggestions (brand_name, url, category_hint, note)
                   VALUES (?, ?, ?, ?)""",
                (
                    brand_name,
                    (form.get("url") or "").strip() or None,
                    form.get("category_hint") or None,
                    (form.get("note") or "").strip() or None,
                ),
            )
            db.commit()
            db.close()
            return redirect(url_for("suggest_brand", submitted=1))
    categories = db.execute("SELECT * FROM categories ORDER BY id").fetchall()
    db.close()
    submitted = request.args.get("submitted") == "1"
    return render_template("suggest.html", categories=categories, submitted=submitted)


@app.route("/admin")
@require_admin_auth
def admin_list():
    db = get_db()
    rows = db.execute(
        """SELECT brands.*, subcategories.name AS sub_name, subcategories.slug AS sub_slug
           FROM brands JOIN subcategories ON brands.subcategory_id = subcategories.id
           ORDER BY brands.name"""
    ).fetchall()
    db.close()
    brands = [dict(brand_view(r, r["sub_slug"]), sub_name=r["sub_name"]) for r in rows]
    return render_template("admin_list.html", brands=brands)


@app.route("/admin/brand/new", methods=["GET", "POST"])
@require_admin_auth
def admin_new():
    db = get_db()
    subcats = db.execute(
        "SELECT * FROM subcategories ORDER BY name"
    ).fetchall()
    if request.method == "POST":
        form = request.form
        db.execute(
            """INSERT INTO brands
               (subcategory_id, slug, name, price_tier, url, badges, promo_text,
                ingredient_integrity, material_sourcing, transparency,
                community_trust, accessibility, rating_avg, rating_count, why_clean)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                form["subcategory_id"], form["slug"], form["name"], form["price_tier"],
                form["url"], form["badges"], form.get("promo_text") or None,
                form["ingredient_integrity"], form["material_sourcing"], form["transparency"],
                form["community_trust"], form["accessibility"],
                form.get("rating_avg") or None, form.get("rating_count") or 0,
                form.get("why_clean", ""),
            ),
        )
        db.commit()
        db.close()
        return redirect(url_for("admin_list"))
    db.close()
    return render_template("admin_form.html", brand=None, subcats=subcats)


@app.route("/admin/brand/<int:brand_id>/edit", methods=["GET", "POST"])
@require_admin_auth
def admin_edit(brand_id):
    db = get_db()
    subcats = db.execute("SELECT * FROM subcategories ORDER BY name").fetchall()
    if request.method == "POST":
        form = request.form
        db.execute(
            """UPDATE brands SET subcategory_id=?, slug=?, name=?, price_tier=?, url=?,
               badges=?, promo_text=?, ingredient_integrity=?, material_sourcing=?,
               transparency=?, community_trust=?, accessibility=?, rating_avg=?,
               rating_count=?, why_clean=? WHERE id=?""",
            (
                form["subcategory_id"], form["slug"], form["name"], form["price_tier"],
                form["url"], form["badges"], form.get("promo_text") or None,
                form["ingredient_integrity"], form["material_sourcing"], form["transparency"],
                form["community_trust"], form["accessibility"],
                form.get("rating_avg") or None, form.get("rating_count") or 0,
                form.get("why_clean", ""), brand_id,
            ),
        )
        db.commit()
        db.close()
        return redirect(url_for("admin_list"))
    row = db.execute("SELECT * FROM brands WHERE id = ?", (brand_id,)).fetchone()
    db.close()
    if not row:
        abort(404)
    return render_template("admin_form.html", brand=row, subcats=subcats)


@app.route("/admin/brand/<int:brand_id>/delete", methods=["POST"])
@require_admin_auth
def admin_delete(brand_id):
    db = get_db()
    db.execute("DELETE FROM brands WHERE id = ?", (brand_id,))
    db.commit()
    db.close()
    return redirect(url_for("admin_list"))


@app.route("/admin/suggestions")
@require_admin_auth
def admin_suggestions():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM suggestions ORDER BY (status = 'pending') DESC, submitted_at DESC"
    ).fetchall()
    db.close()
    return render_template("admin_suggestions.html", suggestions=rows)


@app.route("/admin/suggestions/<int:suggestion_id>/dismiss", methods=["POST"])
@require_admin_auth
def admin_suggestion_dismiss(suggestion_id):
    db = get_db()
    db.execute(
        "UPDATE suggestions SET status = 'dismissed' WHERE id = ?", (suggestion_id,)
    )
    db.commit()
    db.close()
    return redirect(url_for("admin_suggestions"))


# Called at import time (not just under __main__) so a production server
# like gunicorn — which imports this module directly and never runs the
# __main__ block below — still creates and seeds the database on startup.
init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5050)
