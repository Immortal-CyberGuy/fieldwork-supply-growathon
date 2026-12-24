"""Exercise the actual HTTP entry points and SQLite transactions without network access."""

import json
import os
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

import storage
from app import COOKIE, create_app


BRIEF = ("We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least 16 GB RAM "
         "and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.")
READY = {"quantity": 4, "total_paise": 24000000, "ram_gb": 16, "ssd_gb": 512,
         "team": "Accounts team", "preferences": [{"field": "weight_g", "mode": "at_most", "value": 1500}]}


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        env = patch.dict(os.environ, {"SALES_LANGUAGE_MODE": "local"})
        env.start()
        self.addCleanup(env.stop)
        self.path = Path(self.directory.name) / "test.sqlite3"
        self.app = create_app(self.path)
        self.store = self.app.extensions["fieldwork_store"]
        self.client = self.app.test_client()
        self.state = self.client.get("/api/state").get_json()

    def post(self, endpoint, **data):
        data.setdefault("version", self.state["version"])
        r = self.client.post("/api/" + endpoint, json=data)
        self.assertEqual(r.status_code, 200, r.get_json())
        self.state = r.get_json()
        return self.state

    def select(self, sku="L-102"):
        product = next(p for p in self.state["catalog"] if p["sku"] == sku)
        return self.post("select", sku=sku, product_version=product["version"])

    def issue(self, key="request-1"):
        return self.post("issue", preview_id=self.state["preview"]["id"], request_id=key)

    def catalog_update(self, **fields):
        rows = self.state["catalog"]
        next(p for p in rows if p["sku"] == "L-102").update(fields)
        path = Path(self.directory.name, "revised.json")
        path.write_text(json.dumps(rows), encoding="utf-8")
        return self.store.import_catalog(path)

    def test_full_conversation_revision_download_and_no_match(self):
        s = self.post("turn", message=BRIEF)
        self.assertEqual(s["brief"]["pending_paise"], 24000000)
        self.assertIn("whole order", s["question"])
        s = self.post("turn", message="For all four together.")
        self.assertEqual([m["product"]["sku"] for m in s["search"]["eligible"]], ["L-102", "L-101"])
        s = self.post("turn", message="Why not Flex 16?")
        self.assertIn("4,000", s["reply"])
        self.post("turn", message="Pick the first one")
        self.assertEqual(self.state["preview"]["total_paise"], 23400000)
        self.issue()
        html = self.client.get("/api/quotes/1/download")
        self.assertIn("attachment", html.headers["Content-Disposition"])
        for fact in ["Accounts team", "Carry 14", "234,000", "1360", "INR"]:
            self.assertIn(fact, html.get_data(as_text=True))
        s = self.post("turn", message="Actually, five people need one. Same budget.")
        self.assertIsNone(s["preview"])
        self.assertEqual(s["search"]["eligible_count"], 0)
        choices = s["search"]["alternatives"]
        i = next(i for i, a in enumerate(choices) if a["patch"] == {"total_paise": 26000000})
        self.post("alternative", index=i)
        self.select("L-101")
        self.issue("request-2")
        self.assertEqual([q["total_paise"] for q in self.state["quotes"]], [26000000, 23400000])
        self.assertEqual(len({q["family"] for q in self.state["quotes"]}), 1)
        self.assertEqual(self.client.get("/api/quotes/1/download").data, html.data)

    def test_stale_prices_require_reselection_and_reconfirmation(self):
        self.post("brief", patch=READY)
        self.select()
        self.catalog_update(price_paise=5900000)
        r = self.client.post("/api/issue", json={"preview_id": self.state["preview"]["id"],
                             "version": self.state["version"], "request_id": "stale"})
        self.assertEqual(r.status_code, 409)
        self.state = self.client.get("/api/state").get_json()
        self.assertEqual(self.state["quotes"], [])
        self.assertIsNone(self.state["preview"])
        self.select()
        self.assertEqual(self.state["preview"]["total_paise"], 23600000)

    def test_insufficient_stock_and_atomic_catalog_import(self):
        self.post("brief", patch=READY)
        self.select()
        version = self.catalog_update(stock=3)
        self.state = self.client.get("/api/state").get_json()
        self.assertEqual([m["product"]["sku"] for m in self.state["search"]["eligible"]], ["L-101"])
        with self.assertRaises(ValueError):
            self.catalog_update(stock=-1)
        self.assertEqual(self.store.run(self.store.generation), version)
        reopened = storage.Store(self.path)
        self.assertEqual(next(p["stock"] for p in reopened.run(reopened.products) if p["sku"] == "L-102"), 3)

    def test_double_click_concurrency_and_conflicting_key(self):
        self.post("brief", patch=READY)
        self.select()
        sid = self.client.get_cookie(COOKIE).value
        data = {"preview_id": self.state["preview"]["id"], "request_id": "same",
                "version": self.state["version"]}
        def click(_):
            c = self.app.test_client()
            c.set_cookie(COOKIE, sid)
            return c.post("/api/issue", json=data)
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(click, range(2)))
        for r in responses:
            self.assertEqual(r.status_code, 200)
            self.assertEqual([q["revision"] for q in r.get_json()["quotes"]], [1])
        self.state = self.client.get("/api/state").get_json()
        self.select("L-101")
        data.update(preview_id=self.state["preview"]["id"], version=self.state["version"])
        self.assertEqual(self.client.post("/api/issue", json=data).status_code, 409)

    def test_expiry_privacy_and_safe_offline_export(self):
        self.post("brief", patch={**READY, "team": "<script>fake markup</script>"})
        self.select()
        self.issue()
        text = self.client.get("/api/quotes/1/view").get_data(as_text=True)
        self.assertIn("&lt;script&gt;", text)
        self.assertNotIn("<script>fake markup", text)
        self.assertNotIn("https://", text)
        with patch.object(storage, "now", return_value=storage.now() + timedelta(days=8)):
            self.assertTrue(self.client.get("/api/state").get_json()["quotes"][0]["expired"])
        other = self.app.test_client()
        initial = other.get("/api/state").get_json()
        self.assertEqual(initial["quotes"], [])
        self.assertEqual(other.get("/api/quotes/1/view").status_code, 404)
        self.assertNotEqual(initial["session_tag"], self.state["session_tag"])
        self.assertEqual(other.post("/api/issue", json={"version": 0, "preview_id": self.state["preview"]["id"],
                                                       "request_id": "steal"}).status_code, 409)

    def test_failed_issue_leaves_no_partial_snapshot(self):
        self.post("brief", patch=READY)
        self.select()
        self.store.run(lambda db: db.execute("CREATE TRIGGER refuse BEFORE INSERT ON receipts "
                                             "BEGIN SELECT RAISE(ABORT, 'test failure'); END"))
        r = self.client.post("/api/issue", json={"version": self.state["version"],
                             "preview_id": self.state["preview"]["id"], "request_id": "retry"})
        self.assertEqual(r.status_code, 503)
        self.assertEqual(self.client.get("/api/state").get_json()["quotes"], [])
        self.store.run(lambda db: db.execute("DROP TRIGGER refuse"))
        self.issue("retry")
        self.assertEqual(self.state["quotes"][0]["revision"], 1)

    def test_late_model_reply_cannot_overwrite_newer_edit(self):
        entered, release = threading.Event(), threading.Event()
        def slow_model(*_):
            entered.set()
            release.wait(4)
            return {"intent": "update", "patch": {"quantity": 2}, "mode": "test"}
        app = create_app(self.path, interpreter=slow_model)
        sid = self.client.get_cookie(COOKIE).value
        def send():
            c = app.test_client()
            c.set_cookie(COOKIE, sid)
            return c.post("/api/turn", json={"message": "Two laptops", "version": 0}).status_code
        with ThreadPoolExecutor(max_workers=1) as pool:
            old = pool.submit(send)
            self.assertTrue(entered.wait(3))
            self.post("brief", patch={"quantity": 5})
            release.set()
            self.assertEqual(old.result(), 409)
        self.assertEqual(self.client.get("/api/state").get_json()["brief"]["quantity"], 5)

    def test_malformed_inputs_keep_prior_state(self):
        self.post("brief", patch=READY)
        for invalid in ({"quantity": True}, {"quantity": -1}, {"quantity": 2.5}, {"price_paise": 1}):
            r = self.client.post("/api/brief", json={"version": self.state["version"], "patch": invalid})
            self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get("/api/state").get_json()["brief"], self.state["brief"])
        self.assertEqual(self.client.post("/api/select", json={"version": 0, "sku": "L-101"}).status_code, 409)

    def test_compare_two_models_then_confirm_existing_preview_in_chat(self):
        self.post("brief", patch=READY)
        prior = self.state["brief"]
        comparison = self.post("turn", message="Compare Carry 14 and Ledger 16.")
        for label in ("Carry 14", "Ledger 16", "26,000"):
            self.assertIn(label, comparison["reply"])
        self.assertEqual(comparison["brief"], prior)
        self.assertEqual(self.post("turn", message="Yes")["quotes"], [])
        self.select()
        confirmed = self.post("turn", message="Confirm the quotation.")
        self.assertEqual([q["total_paise"] for q in confirmed["quotes"]], [23400000])
        again = self.post("turn", message="Confirm the quotation.")
        self.assertEqual([q["revision"] for q in again["quotes"]], [1])

    def test_wrong_content_type_shape_and_size_leave_existing_session_usable(self):
        current = self.post("brief", patch=READY)
        cases = [(self.client.post("/api/brief", data="abc", content_type="text/plain"), 415),
                 (self.client.post("/api/brief", data="[", content_type="application/json"), 400),
                 (self.client.post("/api/brief", json=[1, 2]), 400),
                 (self.client.post("/api/turn", json={"version": current["version"], "message": " "}), 400),
                 (self.client.post("/api/turn", json={"version": current["version"], "message": "x"*2001}), 400),
                 (self.client.post("/api/brief", json={"patch": {"team": "x"*33000}}), 413)]
        for response, status in cases:
            self.assertEqual(response.status_code, status)
            self.assertTrue(response.get_json()["error"])
        self.assertEqual(self.client.get("/api/state").get_json()["version"], current["version"])

    def test_confirmation_after_intervening_question_requires_explicit_intent(self):
        self.post("brief", patch=READY)
        self.select()
        self.post("turn", message="Why is Flex 16 excluded?")
        self.assertEqual(self.post("turn", message="Yes.")["quotes"], [])
        self.assertEqual(self.post("turn", message="Confirm the quote.")["quotes"][0]["quantity"], 4)

    def test_immediate_yes_confirms_only_selected_preview(self):
        self.post("brief", patch=READY)
        self.assertEqual(self.post("turn", message="yes")["quotes"], [])
        self.select()
        self.assertEqual(self.post("turn", message="yes")["quotes"][0]["product"]["sku"], "L-102")

    def test_zero_budget_clarification_preserved_as_exact_value(self):
        self.post("brief", patch={**READY, "total_paise": None, "pending_paise": 0})
        state = self.post("turn", message="The whole order.")
        self.assertEqual(state["brief"]["total_paise"], 0)
        self.assertIsNone(state["question"])
        self.assertEqual(state["search"]["eligible_count"], 0)
        self.assertIn("Budget basis confirmed.", [e["label"] for e in state["events"]])

    def test_catalog_reordering_is_idempotent_and_removed_sku_invalidates_preview(self):
        self.post("brief", patch=READY)
        self.select()
        gen = self.store.run(self.store.generation)
        data = self.state["catalog"][::-1]
        path = Path(self.directory.name, "import.json")
        path.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.store.import_catalog(path), gen)
        self.assertEqual(self.client.get("/api/state").get_json()["version"], self.state["version"])
        path.write_text(json.dumps([p for p in data if p["sku"] != "L-102"]), encoding="utf-8")
        self.assertGreater(self.store.import_catalog(path), gen)
        stale = self.client.post("/api/issue", json={"version": self.state["version"],
                                  "preview_id": self.state["preview"]["id"], "request_id":"stale"})
        self.assertEqual(stale.status_code, 409)
        s = self.client.get("/api/state").get_json()
        self.assertIn("removed", s["events"][0]["label"])
        self.assertIsNone(s["preview"])

    def test_durable_prior_revision_and_expiry_boundary_after_restart(self):
        issue_time = storage.now()
        with patch.object(storage, "now", return_value=issue_time):
            self.post("brief", patch=READY)
            self.select()
            self.issue()
        sid = self.client.get_cookie(COOKIE).value
        restarted = create_app(self.path).test_client()
        restarted.set_cookie(COOKIE, sid)
        expiry = issue_time + timedelta(days=7)
        for stamp, expired in [(expiry - timedelta(microseconds=1), False), (expiry, True)]:
            with patch.object(storage, "now", return_value=stamp):
                snapshot = restarted.get("/api/state").get_json()["quotes"][0]
            self.assertEqual(snapshot["expired"], expired)
            self.assertEqual(snapshot["issued_at"], issue_time.isoformat())
            self.assertEqual(snapshot["total_paise"], 23400000)

    def test_parallel_buyers_receive_owned_family_and_revision(self):
        workers = 12
        ready = threading.Barrier(workers, timeout=20)
        def order(index):
            client = self.app.test_client()
            ready.wait()
            s = client.get("/api/state").get_json()
            for end, fields in (("brief", {"patch": {**READY, "team": f"Buyer {index}"}}),
                                ("select", {"sku":"L-102", "product_version":1})):
                response = client.post("/api/" + end, json={"version":s["version"], **fields})
                self.assertEqual(response.status_code, 200, response.get_json())
                s = response.get_json()
            response = client.post("/api/issue", json={"version":s["version"], "request_id":"confirm",
                                                       "preview_id":s["preview"]["id"]})
            self.assertEqual(response.status_code, 200, response.get_json())
            quote, = response.get_json()["quotes"]
            self.assertEqual((quote["revision"], quote["brief"]["team"], quote["total_paise"]),
                             (1, f"Buyer {index}", 23400000))
            return quote["family"]
        with ThreadPoolExecutor(max_workers=workers) as pool:
            families = list(pool.map(order, range(workers)))
        self.assertEqual(len(set(families)), workers)
        self.assertEqual(self.store.run(lambda db: db.execute("SELECT COUNT(*) FROM quotes").fetchone()[0]), workers)
        self.assertEqual(self.client.get("/api/state").get_json()["quotes"], [])

    def test_two_queued_turns_keep_the_newer_reply_on_same_version(self):
        entered, release = threading.Event(), threading.Event()
        def model(message, *args):
            if message == "first":
                entered.set()
                release.wait(5)
            return {"intent":"update", "mode":"fixture", "patch":{"quantity": 4 if message == "first" else 5}}
        server = create_app(self.path, interpreter=model)
        sid = self.client.get_cookie(COOKIE).value
        def send(message):
            client = server.test_client()
            client.set_cookie(COOKIE, sid)
            return client.post("/api/turn", json={"version":0, "message":message})
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(send, "first")
            self.assertTrue(entered.wait(3))
            second = send("second")
            release.set()
            self.assertEqual(first.result().status_code, 409)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(self.client.get("/api/state").get_json()["brief"]["quantity"], 5)

    def test_alternative_indices_and_product_versions_have_strict_types(self):
        self.post("brief", patch={**READY, "quantity":5})
        for index in (True, -1, 999, "0"):
            response = self.client.post("/api/alternative", json={"version":self.state["version"], "index":index})
            self.assertEqual(response.status_code, 409)
        self.post("brief", patch={"quantity":4})
        for version in (True, 1.0, "1"):
            response = self.client.post("/api/select", json={"version":self.state["version"],
                                        "sku":"L-102", "product_version":version})
            self.assertEqual(response.status_code, 409)
        self.assertIsNone(self.client.get("/api/state").get_json()["preview"])


if __name__ == "__main__":
    unittest.main()
