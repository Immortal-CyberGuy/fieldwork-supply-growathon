"""Run ten synthetic turns against configured Gemini and print the observed decisions and timings.

From folder 3 run: python tests/live_language_eval.py
This is opt-in and can incur Gemini API usage. It is excluded from unittest discovery.
"""

import json
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import language
from domain import empty_brief


def main():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)
    if language.language_mode() == language.LOCAL:
        raise SystemExit("Set GEMINI_API_KEY and enable Gemini before running this live evaluation.")
    base = {**empty_brief(), "quantity":4}
    pending = {**base,"pending_paise":24_000_000}
    visible = [{"sku":"L-102","name":"Carry 14"},{"sku":"L-101","name":"Ledger 16"}]
    checks = [
        ("We need four laptops, budget ₹2.4 lakh.",base,None,{"pending_paise":24_000_000}),
        ("Four devices for Accounts. Budget 240k.",base,None,{"pending_paise":24_000_000}),
        ("Together, that is for all four.",pending,"Is this the order or per-unit budget?",{"total_paise":24_000_000}),
        ("That amount is per laptop.",pending,"Is this the order or per-unit budget?",{"unit_paise":24_000_000}),
        ("Make that five, everything else stays.",base,None,{"quantity":5}),
        ("One more person joined the four. Same overall spend.",base,None,{"quantity":5}),
        ("We prefer each to weigh at most 1.5 kg.",base,None,
         {"preferences":[{"field":"weight_g","mode":"at_most","value":1500}]}),
        ("A laptop at most 1.5 kg is mandatory.",base,None,{"weight_g":1500,"weight_strict":False}),
        ("I'll pick the second one.",base,None,{"reference":"L-101"}),
        ("Go with the first option.",base,None,{"reference":"L-102"}),
    ]
    print("UTC",datetime.now(timezone.utc).isoformat(),"model",language.language_mode(),flush=True)
    durations = []
    successes = 0
    for prompt,brief,question,expected in checks:
        start = time.perf_counter()
        result = language.interpret(prompt,brief,visible,question)
        elapsed = time.perf_counter()-start
        durations.append(elapsed)
        actual = result["patch"] if "reference" not in expected else {"reference":result["reference"]}
        intent = "select" if "reference" in expected else "update"
        ok = (result["mode"].startswith("Gemini") and result["intent"] == intent and
              all(actual.get(key) == value for key,value in expected.items()))
        successes += ok
        print(json.dumps({"prompt":prompt,"expected":expected,"mode":result["mode"],"intent":result["intent"],
                          "actual":actual,"seconds":round(elapsed,2),"passed":ok},ensure_ascii=True),flush=True)
    print(f"{successes}/{len(checks)} live checks passed. "
          f"Median {statistics.median(durations):.2f} s, slowest {max(durations):.2f} s.")
    return 0 if successes == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
