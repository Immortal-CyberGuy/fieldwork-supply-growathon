"""Fieldwork Supply. Start locally with python app.py."""

import argparse
import json
import logging
import os
import re
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv
from flask import Flask, g, has_request_context, jsonify, make_response, render_template, request
from werkzeug.exceptions import HTTPException

import language
from domain import brief_summary, evaluate, money, question, validate_brief
from storage import ROOT, Problem, Store


COOKIE = "fieldwork_buyer"


def resolve_product(reference, products):
    key = str(reference or "").strip().casefold()
    ordinal = {"first": 0, "second": 1, "third": 2, "1": 0, "2": 1, "3": 2,
               "1st": 0, "2nd": 1, "3rd": 2}
    key = re.sub(r"^(?:the|option|number)\s+|\s+(?:one|option)$", "", key).strip()
    if key in ordinal:
        index = ordinal[key]
        return products[index] if index < len(products) else None
    return next((p for p in products if key in (p["sku"].casefold(), p["name"].casefold())), None)


def time_ist(timestamp):
    stamp = datetime.fromisoformat(timestamp).astimezone(timezone(timedelta(hours=5, minutes=30)))
    return stamp.strftime("%d %b %Y, %H:%M IST")


def compare_models(message, reference, brief, products, visible):
    result = evaluate(brief, products)
    rows = {m["product"]["sku"]: m for m in result["eligible"] + result["excluded"]}
    names = message.casefold()
    selected = [p for p in products if any(re.search(r"(?<!\w)" + re.escape(value.casefold()) + r"(?!\w)", names)
                                           for value in (p["name"], p["sku"]))]
    if not selected and reference:
        product = resolve_product(reference, visible) or resolve_product(reference, products)
        selected = [product] if product else []
    if not selected and not reference:
        selected = visible
    if not selected:
        return question(brief) or "Name a catalog model to see its specifications and eligibility reasons."
    paragraphs = []
    for p in selected:
        entry = rows.get(p["sku"])
        parts = [f"{p['name']} ({p['sku']}) costs {money(p['price_paise'])} per laptop."]
        if brief["quantity"]:
            parts.append(f"{brief['quantity']} cost {money(brief['quantity'] * p['price_paise'])}.")
        if entry:
            parts.extend(entry["reasons"])
        else:
            for key, unit in (("ram_gb", "GB RAM"), ("ssd_gb", "GB SSD"), ("weight_g", "g per laptop")):
                if p[key] is not None:
                    parts.append(f"{p[key]:,} {unit}.")
        paragraphs.append(" ".join(parts))
    if len(selected) == 2:
        a, b = sorted(selected, key=lambda p: p["price_paise"])
        difference = b["price_paise"] - a["price_paise"]
        if difference and brief["quantity"]:
            paragraphs.append(f"Choosing {a['name']} saves {money(difference * brief['quantity'])} across this order.")
    return "\n\n".join(paragraphs)


def create_app(db_path=None, interpreter=None, application=None):
    load_dotenv(ROOT / ".env", override=False)
    app = application if application is not None else Flask(__name__, static_folder="static")
    app.config["MAX_CONTENT_LENGTH"] = 32768
    app.json.ensure_ascii = False
    if os.environ.get("VERCEL") == "1" or db_path is None:
        from cloud_store import PostgresStore
        url = os.environ.get("DATABASE_URL")
        if not url:
            raise RuntimeError("Set DATABASE_URL to the cloud PostgreSQL connection. Offline tests can pass a temporary --db file.")
        store = PostgresStore(url, lambda: getattr(g, "sid", "") if has_request_context() else "")
    else:
        store = Store(db_path)
    app.extensions["fieldwork_store"] = store
    interpret = interpreter or language.interpret

    @app.before_request
    def identify_request():
        if not request.path.startswith("/api/"):
            return
        if request.method == "POST":
            if not request.is_json:
                raise Problem("Send a JSON request.", 415)
            origin = request.headers.get("Origin")
            if origin and urlsplit(origin).netloc != request.host:
                raise Problem("Use this workspace to make changes.", 403)
        g.sid = request.cookies.get(COOKIE, "")
        if request.path == "/api/state" and request.method == "GET":
            def identify(db):
                known = db.execute("SELECT 1 FROM sessions WHERE id=?", (g.sid,)).fetchone()
                return g.sid if known else store.create_session(db)
            g.sid = store.run(identify)
        elif not g.sid:
            raise Problem("Open the workspace to start your session.", 401)

    @app.after_request
    def set_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "private, no-store"
        if request.path == "/api/state" and getattr(g, "sid", "") != request.cookies.get(COOKIE) and response.status_code == 200:
            response.set_cookie(COOKIE, g.sid, httponly=True, samesite="Lax", secure=request.is_secure)
        return response

    @app.errorhandler(Problem)
    def problem(exc):
        return jsonify(error=str(exc)), exc.status

    @app.errorhandler(ValueError)
    def invalid(exc):
        return jsonify(error=str(exc)), 400

    @app.errorhandler(sqlite3.Error)
    def database_failure(exc):
        app.logger.warning("Database operation failed (%s)", type(exc).__name__)
        return jsonify(error="Storage is temporarily unavailable. Please retry your last action."), 503

    @app.errorhandler(HTTPException)
    def http_error(exc):
        if request.path.startswith("/api/"):
            return jsonify(error=exc.description), exc.code
        return exc

    def payload():
        data = request.get_json()
        if not isinstance(data, dict):
            raise Problem("Send an object containing the action fields.")
        return data

    def state(db, reply=None):
        row = store.sync(db, g.sid)
        brief = json.loads(row["brief"])
        products = store.products(db)
        result = evaluate(brief, products)
        quotes = [store.snapshot(q) for q in db.execute(
            "SELECT snapshot FROM quotes WHERE session_id=? ORDER BY revision DESC", (g.sid,))]
        events = [dict(e) for e in db.execute(
            "SELECT label,at,duration_ms,category FROM events WHERE session_id=? ORDER BY id DESC LIMIT 60",
            (g.sid,))]
        return {"session_tag": row["family"], "version": row["version"], "brief": brief,
                "brief_lines": brief_summary(brief), "question": question(brief),
                "catalog": products, "search": result, "events": events, "quotes": quotes,
                "preview": json.loads(row["preview"]) if row["preview"] else None,
                "mode": row["mode"] or language.language_mode(), "reply": reply}

    def update_brief(db, patch, source):
        if not isinstance(patch, dict):
            raise Problem("The buying brief needs named fields.")
        prior = json.loads(store.session(db, g.sid)["brief"])
        new = validate_brief({**prior, **patch})
        if prior != new:
            db.execute("UPDATE sessions SET brief=?,preview=NULL,version=version+1,turn=turn+1 WHERE id=?",
                       (json.dumps(new), g.sid))
            label = ("Budget basis confirmed." if prior["pending_paise"] is not None
                     and new["pending_paise"] is None else source)
            store.log(db, g.sid, label)
        return new

    def recommendations(db, brief):
        prompt = question(brief)
        if prompt:
            return prompt
        catalog = store.products(db)
        result = evaluate(brief, catalog)
        count = result["eligible_count"]
        store.log(db, g.sid, f"{len(catalog)} products checked, {count} eligible.")
        if not count:
            if result["alternatives"]:
                return "No model meets the whole order. I checked which changes would make it feasible. Choose an option below or revise the brief."
            return "No model meets the whole order. Review the reasons below and tell me which requirement you can change."
        top = result["eligible"][0]
        note = next(iter(top["reasons"]), "")
        return (f"{count} {'model fits' if count == 1 else 'models fit'} your brief. "
                f"{top['product']['name']} ranks first at {money(top['total_paise'])} for "
                f"{brief['quantity']}. {note} Select a model to preview its quotation.")

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/api/state")
    def initial_state():
        return jsonify(store.run(state))

    @app.post("/api/brief")
    def brief_edit():
        data = payload()
        def edit(db):
            store.check(db, g.sid, data.get("version"))
            new = update_brief(db, data.get("patch"), "Buying brief updated.")
            return state(db, recommendations(db, new))
        return jsonify(store.run(edit))

    @app.post("/api/alternative")
    def alternative():
        data = payload()
        def accept(db):
            row = store.check(db, g.sid, data.get("version"))
            result = evaluate(json.loads(row["brief"]), store.products(db))
            i = data.get("index")
            if type(i) is not int or not 0 <= i < len(result["alternatives"]):
                raise Problem("Choose a current feasible change.", 409)
            new = update_brief(db, result["alternatives"][i]["patch"], "Buyer accepted a feasible change.")
            return state(db, recommendations(db, new))
        return jsonify(store.run(accept))

    @app.post("/api/select")
    def select():
        data = payload()
        def choose(db):
            store.check(db, g.sid, data.get("version"))
            preview = store.select(db, g.sid, data.get("sku"), data.get("product_version"))
            return state(db, f"Review the {preview['product']['name']} preview, then confirm to issue the quotation.")
        return jsonify(store.run(choose))

    @app.post("/api/issue")
    def issue():
        data = payload()
        def save(db):
            revision = store.issue(db, g.sid, data.get("preview_id"), data.get("request_id"), data.get("version"))
            return state(db, f"Quotation revision {revision} is ready to view or download.")
        return jsonify(store.run(save))

    @app.post("/api/turn")
    def turn():
        data = payload()
        message = data.get("message")
        if not isinstance(message, str) or not 1 <= len(message.strip()) <= 2000:
            raise Problem("Enter a message between 1 and 2,000 characters.")
        confirmation = re.fullmatch(r"(?:yes|confirm|confirm (?:this |the )?(?:quote|quotation)|"
                                    r"(?:please )?issue (?:this |the )?(?:quote|quotation))[.!]?",
                                    message.strip(), re.I)
        if confirmation:
            def confirm_preview(db):
                row = store.check(db, g.sid, data.get("version"))
                if not row["preview"]:
                    return None
                preview = json.loads(row["preview"])
                if message.strip().lower().rstrip(".!") == "yes" and not preview.get("awaiting_confirmation"):
                    return state(db, "The current preview has no pending question. To issue it, explicitly confirm the quotation.")
                revision = store.issue(db, g.sid, preview["id"], "chat-" + preview["id"], data["version"])
                return state(db, f"Quotation revision {revision} is ready to view or download.")
            confirmed = store.run(confirm_preview)
            if confirmed is not None:
                return jsonify(confirmed)
        def begin(db):
            row = store.check(db, g.sid, data.get("version"))
            brief = json.loads(row["brief"])
            catalog = store.products(db)
            visible = [m["product"] for m in evaluate(brief, catalog)["eligible"][:3]]
            if row["preview"]:
                # After any intervening question an isolated "yes" no longer identifies
                # the quote. Keep the same preview for an explicit click or confirmation.
                preview = json.loads(row["preview"])
                if preview.get("awaiting_confirmation"):
                    preview["awaiting_confirmation"] = False
                    db.execute("UPDATE sessions SET preview=? WHERE id=?", (json.dumps(preview), g.sid))
            db.execute("UPDATE sessions SET turn=turn+1 WHERE id=?", (g.sid,))
            return row["turn"] + 1, brief, visible
        turn_id, brief, visible = store.run(begin)
        started = time.monotonic()
        proposal = interpret(message.strip(), brief, visible, question(brief))
        elapsed = round((time.monotonic() - started) * 1000)
        def finish(db):
            row = store.check(db, g.sid, data.get("version"))
            if row["turn"] != turn_id:
                raise Problem("A newer turn arrived. The latest brief has been kept.", 409)
            mode = proposal.get("mode") or language.language_mode()
            intent = proposal["intent"]
            store.log(db, g.sid, "Interpreted a buyer turn.", elapsed, mode)
            db.execute("UPDATE sessions SET mode=? WHERE id=?", (mode, g.sid))
            answer = proposal.get("reply")
            if intent == "update" and proposal.get("patch"):
                new = update_brief(db, proposal["patch"], "Requirements updated from conversation.")
                next_step = recommendations(db, new)
                answer = f"{answer} {next_step}" if answer else next_step
            elif intent == "select":
                selected = resolve_product(proposal.get("reference"), visible)
                if selected:
                    store.select(db, g.sid, selected["sku"], selected["version"])
                    answer = f"Review the preview for {selected['name']}, then confirm to issue it."
                else:
                    answer = "Choose a model by name or position in the current recommendations."
            elif intent == "compare":
                answer = compare_models(message, proposal.get("reference"), brief, store.products(db), visible)
            elif intent == "quote":
                preview = json.loads(row["preview"]) if row["preview"] else None
                if preview and preview["issued_revision"]:
                    answer = f"Revision {preview['issued_revision']} is in Quotations. You can view or download it there."
                else:
                    answer = ("Review the current preview and use Issue quotation to confirm it."
                              if preview else "Select a recommended model to prepare a quotation.")
            return state(db, answer or question(brief) or "Tell me which requirement to change, or select an eligible model.")
        return jsonify(store.run(finish))

    @app.get("/api/quotes/<int:revision>/<action>")
    def quote_file(revision, action):
        if action not in ("view", "download"):
            raise Problem("Unknown quotation action.", 404)
        def fetch(db):
            row = db.execute("SELECT snapshot FROM quotes WHERE session_id=? AND revision=?",
                             (g.sid, revision)).fetchone()
            if not row:
                raise Problem("This quotation is unavailable in this workspace.", 404)
            return store.snapshot(row)
        quote = store.run(fetch)
        html = render_template("quotation.html", q=quote, ist=time_ist, money=money)
        response = make_response(html)
        filename = f"{quote['family']}-r{quote['revision']}.html"
        response.headers["Content-Disposition"] = f'{"attachment" if action == "download" else "inline"}; filename="{filename}"'
        return response

    return app


app = Flask(__name__, static_folder="static")
if os.environ.get("VERCEL") == "1":
    create_app(application=app)


if __name__ == "__main__":
    load_dotenv(ROOT / ".env", override=False)
    parser = argparse.ArgumentParser(description="Fieldwork Supply sales assistant")
    parser.add_argument("--port", type=int, default=8033)
    parser.add_argument("--db", type=Path)
    parser.add_argument("--import-catalog", type=Path, metavar="JSON")
    args = parser.parse_args()
    server = create_app(args.db)
    if args.import_catalog:
        try:
            generation = server.extensions["fieldwork_store"].import_catalog(args.import_catalog)
        except (OSError, ValueError) as exc:
            parser.exit(2, f"Catalog import failed: {exc}\n")
        print(f"Catalog generation {generation} is ready.")
    else:
        logging.getLogger("werkzeug").setLevel(logging.WARNING)
        print(f"Fieldwork Supply is available at http://127.0.0.1:{args.port}", flush=True)
        server.run(host="127.0.0.1", port=args.port, debug=False, use_reloader=False)
