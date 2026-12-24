"""Durable catalog, optimistic session state and immutable quotation snapshots."""

import json
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

from domain import brief_summary, empty_brief, evaluate, money, validate_catalog


ROOT = Path(__file__).resolve().parent
SEED = ROOT / "data" / "catalog.json"


def now():
    return datetime.now(timezone.utc)


class Problem(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


SCHEMA_TEMPLATE = """
CREATE TABLE IF NOT EXISTS products(sku TEXT PRIMARY KEY, body TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS catalog_meta(id INTEGER PRIMARY KEY, generation INTEGER NOT NULL);
INSERT INTO catalog_meta VALUES (1, 0) ON CONFLICT (id) DO NOTHING;
CREATE TABLE IF NOT EXISTS sessions(
    id TEXT PRIMARY KEY, family TEXT NOT NULL UNIQUE, version INTEGER NOT NULL DEFAULT 0,
    generation INTEGER NOT NULL, turn INTEGER NOT NULL DEFAULT 0, brief TEXT NOT NULL,
    preview TEXT, mode TEXT
);
CREATE TABLE IF NOT EXISTS quotes(
    session_id TEXT NOT NULL REFERENCES sessions(id), revision INTEGER NOT NULL,
    preview_id TEXT NOT NULL UNIQUE, snapshot TEXT NOT NULL,
    PRIMARY KEY(session_id, revision)
);
CREATE TABLE IF NOT EXISTS receipts(
    session_id TEXT NOT NULL REFERENCES sessions(id), request_id TEXT NOT NULL,
    preview_id TEXT NOT NULL, PRIMARY KEY(session_id, request_id)
);
CREATE TABLE IF NOT EXISTS events(
    id {event_id} PRIMARY KEY, session_id TEXT NOT NULL REFERENCES sessions(id),
    label TEXT NOT NULL, at TEXT NOT NULL, duration_ms INTEGER, category TEXT
);
CREATE INDEX IF NOT EXISTS events_by_session ON events(session_id, id);
"""
SCHEMA = SCHEMA_TEMPLATE.format(event_id="INTEGER")


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript(SCHEMA)
        self.run(lambda db: self._replace_catalog(db, self.read_seed(SEED))
                 if db.execute("SELECT generation FROM catalog_meta").fetchone()[0] == 0 else None)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=1.5, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def run(self, operation):
        for attempt in range(2):
            with closing(self.connect()) as db:
                try:
                    db.execute("BEGIN IMMEDIATE")
                    result = operation(db)
                    db.commit()
                    return result
                except sqlite3.OperationalError as exc:
                    db.rollback()
                    if attempt == 0 and getattr(exc, "sqlite_errorcode", None) in (5, 6):
                        continue
                    raise
                except Exception:
                    db.rollback()
                    raise

    @staticmethod
    def read_seed(path):
        return validate_catalog(json.loads(Path(path).read_text(encoding="utf-8")))

    def import_catalog(self, path):
        rows = self.read_seed(path)
        return self.run(lambda db: self._replace_catalog(db, rows))

    @staticmethod
    def products(db):
        return [json.loads(row[0]) for row in db.execute("SELECT body FROM products ORDER BY sku")]

    def _replace_catalog(self, db, rows):
        previous = {p["sku"]: p for p in self.products(db)}
        generation = self.generation(db) + 1
        updated = []
        for source in rows:
            product = dict(source)
            prior = previous.get(product["sku"])
            same = prior and all(prior[k] == product[k] for k in product if k != "version")
            product["version"] = prior["version"] if same else generation
            updated.append(product)
        if sorted(updated, key=lambda p: p["sku"]) == list(previous.values()):
            return self.generation(db)
        db.execute("DELETE FROM products")
        db.executemany("INSERT INTO products VALUES (?,?)",
                       [(p["sku"], json.dumps(p)) for p in updated])
        db.execute("UPDATE catalog_meta SET generation=? WHERE id=1", (generation,))
        return generation

    @staticmethod
    def generation(db):
        return db.execute("SELECT generation FROM catalog_meta WHERE id=1").fetchone()[0]

    @staticmethod
    def session(db, sid):
        row = db.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
        if row is None:
            raise Problem("Open the workspace to start a buying session.", 401)
        return row

    def create_session(self, db):
        sid = secrets.token_urlsafe(32)
        family = "FW-" + secrets.token_hex(5).upper()
        db.execute("INSERT INTO sessions(id,family,generation,brief) VALUES (?,?,?,?)",
                   (sid, family, self.generation(db), json.dumps(empty_brief())))
        return sid

    @staticmethod
    def log(db, sid, label, duration_ms=None, category=None):
        db.execute("INSERT INTO events(session_id,label,at,duration_ms,category) VALUES (?,?,?,?,?)",
                   (sid, label, now().isoformat(), duration_ms, category))

    def sync(self, db, sid):
        row = self.session(db, sid)
        gen = self.generation(db)
        if row["generation"] != gen:
            detail = "Catalog refreshed. Review current prices and availability."
            if row["preview"]:
                previous = json.loads(row["preview"])["product"]
                current = next((p for p in self.products(db) if p["sku"] == previous["sku"]), None)
                if current is None:
                    detail = f"{previous['sku']} was removed from the catalog. Select another model."
                else:
                    changes = []
                    if previous["price_paise"] != current["price_paise"]:
                        changes.append(f"unit price {money(previous['price_paise'])} → {money(current['price_paise'])}")
                    if previous["stock"] != current["stock"]:
                        changes.append(f"stock {previous['stock']} → {current['stock']}")
                    if changes:
                        detail = f"{previous['sku']} changed: {', '.join(changes)}. Review the refreshed results."
            db.execute("UPDATE sessions SET generation=?,preview=NULL,version=version+1,turn=turn+1 WHERE id=?",
                       (gen, sid))
            self.log(db, sid, detail)
            row = self.session(db, sid)
        return row

    def check(self, db, sid, version):
        row = self.session(db, sid)
        if type(version) is not int or version != row["version"]:
            raise Problem("This workspace has changed. Review the latest brief and try again.", 409)
        if row["generation"] != self.generation(db):
            raise Problem("The catalog changed. Review the current stock and prices before continuing.", 409)
        return row

    def select(self, db, sid, sku, product_version):
        row = self.session(db, sid)
        brief = json.loads(row["brief"])
        result = evaluate(brief, self.products(db))
        match = next((m for m in result["eligible"][:3] if m["product"]["sku"] == sku), None)
        if not match:
            raise Problem("Choose a product from the current recommendations.", 409)
        product = match["product"]
        if type(product_version) is not int or product["version"] != product_version:
            raise Problem("This product has changed. Review its updated details.", 409)
        preview = {"id": secrets.token_urlsafe(16), "product": product, "brief": brief,
                   "quantity": brief["quantity"], "total_paise": match["total_paise"],
                   "reasons": match["reasons"], "issued_revision": None, "awaiting_confirmation": True}
        db.execute("UPDATE sessions SET preview=?,version=version+1,turn=turn+1 WHERE id=?",
                   (json.dumps(preview), sid))
        self.log(db, sid, f"Prepared a preview for {sku}.")
        return preview

    def issue(self, db, sid, preview_id, request_id, version):
        if not all(isinstance(x, str) and 1 <= len(x) <= 128 for x in (preview_id, request_id)):
            raise Problem("A current preview and an issue request are required.")
        prior = db.execute("SELECT preview_id FROM receipts WHERE session_id=? AND request_id=?",
                           (sid, request_id)).fetchone()
        if prior and prior["preview_id"] != preview_id:
            raise Problem("This issue request already belongs to another preview.", 409)
        saved = db.execute("SELECT revision FROM quotes WHERE session_id=? AND preview_id=?",
                           (sid, preview_id)).fetchone()
        if saved:
            db.execute("INSERT INTO receipts VALUES (?,?,?) ON CONFLICT (session_id, request_id) DO NOTHING",
                       (sid, request_id, preview_id))
            return saved["revision"]
        row = self.check(db, sid, version)
        preview = json.loads(row["preview"]) if row["preview"] else None
        if not preview or preview["id"] != preview_id:
            raise Problem("The preview is no longer current. Select a product again.", 409)
        brief = json.loads(row["brief"])
        result = evaluate(brief, self.products(db))
        match = next((m for m in result["eligible"] if m["product"]["sku"] == preview["product"]["sku"]), None)
        if (not match or brief != preview["brief"] or match["product"] != preview["product"]
                or match["total_paise"] != preview["total_paise"]):
            raise Problem("The brief, price or stock has changed. Review a new preview.", 409)
        revision = db.execute("SELECT COALESCE(MAX(revision),0)+1 FROM quotes WHERE session_id=?",
                              (sid,)).fetchone()[0]
        issued = now()
        snapshot = {"family": row["family"], "revision": revision, "issuer": "Fieldwork Supply",
                    "currency": "INR", "brief": brief, "brief_lines": brief_summary(brief),
                    "product": match["product"], "reasons": match["reasons"], "quantity": brief["quantity"],
                    "subtotal_paise": match["total_paise"], "fees_paise": 0, "total_paise": match["total_paise"],
                    "issued_at": issued.isoformat(), "expires_at": (issued + timedelta(days=7)).isoformat(),
                    "catalog_version": row["generation"],
                    "terms": "Final synthetic catalog prices. Stock checked at issue. This quotation does not reserve inventory or place an order."}
        db.execute("INSERT INTO quotes VALUES (?,?,?,?)", (sid, revision, preview_id, json.dumps(snapshot)))
        db.execute("INSERT INTO receipts VALUES (?,?,?)", (sid, request_id, preview_id))
        preview.update(issued_revision=revision, awaiting_confirmation=False)
        db.execute("UPDATE sessions SET preview=?,version=version+1,turn=turn+1 WHERE id=?",
                   (json.dumps(preview), sid))
        self.log(db, sid, f"Issued quotation revision {revision}.")
        return revision

    @staticmethod
    def snapshot(row):
        q = json.loads(row["snapshot"])
        q["expired"] = now() >= datetime.fromisoformat(q["expires_at"])
        return q
