"""Opt-in post-deploy acceptance for the public app. Uses newly created synthetic buyer sessions."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import Cookie, CookieJar
import hashlib
import json
import os
from pathlib import Path
import platform
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener


PROMPT = ("We need four laptops for the Accounts team. Budget INR 2.4 lakh. At least "
          "16 GB RAM and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.")


class Buyer:
    def __init__(self, origin):
        self.origin = origin.rstrip("/")
        self.cookies = CookieJar()
        self.http = build_opener(HTTPCookieProcessor(self.cookies))
        self.state = {}

    def request(self, endpoint, payload=None, expect=200):
        raw = None if payload is None else json.dumps(payload).encode()
        req = Request(self.origin + endpoint, data=raw, headers={"Content-Type":"application/json"})
        retryable = payload is None or endpoint == "/api/issue"
        for attempt in range(3):
            try:
                response = self.http.open(req, timeout=70)
            except HTTPError as error:
                if retryable and error.code in (502, 503, 504) and attempt < 2:
                    error.close()
                    time.sleep(attempt + 1)
                    continue
                response = error
            except (URLError, TimeoutError):
                if not retryable or attempt == 2:
                    raise
                time.sleep(attempt + 1)
                continue
            break
        with response as r:
            if r.status != expect:
                raise AssertionError(f"{endpoint}: expected HTTP {expect}, got {r.status}")
            if r.headers.get_content_type() == "application/json":
                result = json.load(r)
                if "session_tag" in result:
                    assert "no-store" in r.headers.get("Cache-Control", ""), "Missing private cache policy"
                    self.state = result
                return result
            return r.read().decode("utf-8")

    def apply(self, action, **data):
        return self.request("/api/" + action, {"version":self.state["version"], **data})

    def select(self, sku):
        product = next(p for p in self.state["catalog"] if p["sku"] == sku)
        return self.apply("select", sku=sku, product_version=product["version"])

    def issue(self, request_id):
        return self.apply("issue", preview_id=self.state["preview"]["id"], request_id=request_id)


def checkpoint_data(buyer):
    state = buyer.request("/api/state")
    quotes = [{k:v for k,v in q.items() if k != "expired"} for q in state["quotes"]]
    downloads = {str(q["revision"]):hashlib.sha256(buyer.request(f"/api/quotes/{q['revision']}/download").encode()).hexdigest()
                 for q in quotes}
    return {"family":state["session_tag"], "quotes":quotes, "download_sha256":downloads}


def private_path(path):
    resolved = Path(path).expanduser().resolve()
    if not resolved.is_relative_to(Path(tempfile.gettempdir()).resolve()):
        raise ValueError("Choose a checkpoint filename under the OS temporary directory.")
    return resolved


def save_checkpoint(origin, buyer, filename):
    path = private_path(filename)
    cookies = [{"name":c.name,"value":c.value,"domain":c.domain,"path":c.path,
                "secure":c.secure} for c in buyer.cookies if c.name == "fieldwork_buyer"]
    if len(cookies) != 1:
        raise RuntimeError("The buyer session cookie is unavailable")
    payload = {"origin":origin, "cookies":cookies, "saved":checkpoint_data(buyer)}
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as file:
        json.dump(payload, file)
    print("Saved private test-session checkpoint outside the repository.", flush=True)


def verify_checkpoint(origin, filename, require_live=False):
    data = json.loads(private_path(filename).read_text(encoding="utf-8"))
    if data["origin"] != origin:
        raise ValueError("The checkpoint belongs to a different deployment origin.")
    buyer = Buyer(origin)
    for entry in data["cookies"]:
        buyer.cookies.set_cookie(Cookie(0,entry["name"],entry["value"], None,False,entry["domain"],
                                        False,False,entry["path"],True,entry["secure"],None,True,
                                        None,None,{}))
    data_now = checkpoint_data(buyer)
    assert data_now == data["saved"], "The persisted session, quote snapshots or downloaded bytes changed"
    assert [q["total_paise"] for q in data_now["quotes"]] == [26000000,23400000]
    if require_live:
        turns = [event["category"] for event in buyer.state["events"] if event["label"] == "Interpreted a buyer turn."]
        assert len(turns) == 4 and all(label.startswith("Gemini") for label in turns), "A recorded turn used fallback"
        print("PASS all four persisted language-turn events identify the hosted model.")
    print("PASS original session, both complete quote snapshots and both exact HTML files survived the deployment.")


def run(origin, require_live, checkpoint=None):
    started = time.perf_counter()
    a = Buyer(origin)
    b = Buyer(origin)
    assert "Fieldwork" in a.request("/")
    s = a.request("/api/state")
    assert len(s["catalog"]) == 6 and not s["quotes"], "Expected seeded synthetic catalog and a new buyer"
    assert b.request("/api/state")["session_tag"] != s["session_tag"]
    print("PASS page, seeded catalog, private cache headers and separate sessions", flush=True)
    def turn(words):
        result = a.apply("turn", message=words)
        if require_live:
            assert result["mode"].startswith("Gemini"), "A hosted conversation turn used the fallback interpreter"
        return result
    s = turn(PROMPT)
    print("Served interpreter:", ascii(s["mode"]), flush=True)
    assert s["brief"]["pending_paise"] == 24000000 and s["brief"]["quantity"] == 4
    assert not s["search"]["eligible"] and s["question"]
    s = turn("For all four together.")
    assert [(r["product"]["sku"],r["total_paise"]) for r in s["search"]["eligible"]] == [
        ("L-102",23400000), ("L-101",20800000)]
    assert "4,000" in turn("Why isn't Flex 16 listed?")["reply"]
    print("PASS clarification, personalized ranking, arithmetic and exclusion evidence", flush=True)
    a.select("L-102")
    preview = a.state["preview"]
    original_version = a.state["version"]
    # Separate openers preserve the identical initial session state at each click.
    def duplicate(key):
        sibling = Buyer(origin)
        for cookie in a.cookies:
            sibling.cookies.set_cookie(cookie)
        return sibling.request("/api/issue", {"version":original_version, "preview_id":preview["id"],
                                              "request_id":key})
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(duplicate, ("deploy-issue-a", "deploy-issue-b")))
    assert all(len(r["quotes"]) == 1 and r["quotes"][0]["revision"] == 1 for r in results)
    repeated = duplicate("deploy-issue-a")
    assert [q["revision"] for q in repeated["quotes"]] == [1]
    a.request("/api/state")
    first = a.request("/api/quotes/1/download")
    assert all(x in first for x in ("Accounts team","Carry 14","234,000","INR"))
    b.request("/api/quotes/1/view", expect=404)
    print("PASS concurrent single-issue transaction, downloaded quote and cross-session isolation", flush=True)
    s = turn("Actually, five people need one. Same budget.")
    assert not s["search"]["eligible"] and s["preview"] is None
    options = s["search"]["alternatives"]
    assert {tuple(option["patch"].items()) for option in options} == {
        (("total_paise",26000000),), (("quantity",4),)}
    i = next(i for i,v in enumerate(options) if "total_paise" in v["patch"])
    a.apply("alternative", index=i)
    a.select("L-101")
    a.issue("deploy-revision-2")
    # A new HTTP client with the same cookie retrieves the saved cloud state.
    reopened = Buyer(origin)
    for cookie in a.cookies:
        reopened.cookies.set_cookie(cookie)
    current = reopened.request("/api/state")
    assert [(q["revision"], q["total_paise"]) for q in current["quotes"]] == [(2,26000000),(1,23400000)]
    assert reopened.request("/api/quotes/1/download") == first
    reopened.request("/api/brief", {"version":original_version,"patch":{"quantity":1}}, expect=409)
    assert reopened.request("/api/state")["brief"]["quantity"] == 5
    print("PASS no-match, corrective choice, revised quote, saved history and stale edit", flush=True)
    if checkpoint:
        save_checkpoint(origin, reopened, checkpoint)
    print(f"Deployment acceptance passed in {time.perf_counter()-started:.2f} s on Python {platform.python_version()}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin", help="Public HTTPS project origin to test")
    parser.add_argument("--require-live", action="store_true", help="Fail if the live Gemini interpreter is unavailable")
    checkpoint = parser.add_mutually_exclusive_group()
    checkpoint.add_argument("--save-checkpoint", metavar="TEMP_FILE", help="Save a private test session and quotation fingerprints")
    checkpoint.add_argument("--verify-checkpoint", metavar="TEMP_FILE", help="Reopen the saved buyer session after a redeploy")
    args = parser.parse_args()
    u = urlsplit(args.origin)
    if u.scheme != "https" or not u.hostname or u.username or u.password or u.query or u.fragment:
        parser.error("Supply the deployment HTTPS origin without credentials or query parameters")
    if args.verify_checkpoint:
        verify_checkpoint(args.origin.rstrip("/"), args.verify_checkpoint, args.require_live)
    else:
        run(args.origin.rstrip("/"), args.require_live, args.save_checkpoint)
