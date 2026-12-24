"""Measure the in-process API with a disposable SQLite test fixture. Production is tested separately."""

import argparse
import math
import statistics
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app


def measure(function):
    start = time.perf_counter()
    result = function()
    return result, (time.perf_counter() - start) * 1000


def distribution(samples):
    ordered = sorted(samples)
    return (f"{len(samples)} observations, median {statistics.median(samples):.2f} ms, "
            f"p95 {ordered[math.ceil(0.95 * len(samples)) - 1]:.2f} ms, max {ordered[-1]:.2f} ms")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--buyers", type=int, default=48)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    if not 1 <= args.workers <= args.buyers:
        parser.error("Use at least one worker and one buyer per worker")
    with tempfile.TemporaryDirectory() as tmp:
        app = create_app(Path(tmp) / "fixture.sqlite3")

        def purchase(index):
            client = app.test_client()
            state = client.get("/api/state").get_json()

            def apply(route, **fields):
                nonlocal state
                response = client.post("/api/" + route, json={"version": state["version"], **fields})
                if response.status_code != 200:
                    raise AssertionError((route, response.status_code, response.get_json()))
                state = response.get_json()
            apply("brief", patch={"quantity": 4, "ram_gb": 16, "ssd_gb": 512, "total_paise": 24000000,
                                 "team": f"Fixture {index}"})
            _, preview_time = measure(lambda: apply("select", sku="L-102", product_version=1))
            _, issue_time = measure(lambda: apply("issue", request_id="confirm", preview_id=state["preview"]["id"]))
            quote, = state["quotes"]
            if (quote["brief"]["team"], quote["total_paise"]) != (f"Fixture {index}", 23400000):
                raise AssertionError("Quote ownership or total mismatch")
            if client.get("/api/quotes/1/download").status_code != 200:
                raise AssertionError("Download failed")
            return preview_time, issue_time, quote["family"]

        for i in range(5):
            purchase(-i-1)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            results, elapsed = measure(lambda: list(pool.map(purchase, range(args.buyers))))
        assert len({r[2] for r in results}) == args.buyers
        print(f"{args.buyers} independent five-request journeys, {args.workers} workers, "
              f"{elapsed / 1000:.2f} s wall time, {5000 * args.buyers / elapsed:.2f} requests/s.")
        print("Catalog check + persisted preview + state serialization:", distribution([r[0] for r in results]))
        print("Recheck + committed issue + state serialization:", distribution([r[1] for r in results]))


if __name__ == "__main__":
    main()
