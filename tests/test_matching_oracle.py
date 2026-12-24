"""Compare the catalog engine with direct enumeration of every feasible small order."""

import itertools
import operator
import random
import unittest

from domain import empty_brief, evaluate


def feasible(p, b):
    q = b["quantity"]
    if p["stock"] < q:
        return False
    comparisons = [
        (p["ram_gb"], b["ram_gb"], operator.gt if b["ram_strict"] else operator.ge),
        (p["ssd_gb"], b["ssd_gb"], operator.gt if b["ssd_strict"] else operator.ge),
        (p["weight_g"], b["weight_g"], operator.lt if b["weight_strict"] else operator.le),
        (p["price_paise"], b["unit_paise"], operator.lt if b["unit_strict"] else operator.le),
        (q * p["price_paise"], b["total_paise"], operator.lt if b["total_strict"] else operator.le),
    ]
    return all(limit is None or (actual is not None and op(actual, limit))
               for actual, limit, op in comparisons)


def expected_order(candidates, brief):
    # Stable sorts in reverse priority give an independent implementation of ranking.
    ordered = sorted(candidates, key=lambda p: (p["price_paise"], p["sku"]))
    comparisons = {"under": operator.lt, "at_most": operator.le,
                   "over": operator.gt, "at_least": operator.ge}
    for preference in reversed(brief["preferences"]):
        def key(p):
            value = p[preference["field"]]
            if value is None:
                return 2, 0
            mode = preference["mode"]
            if mode in comparisons:
                return int(not comparisons[mode](value, preference["value"])), 0
            return 0, -value if mode == "max" else value
        ordered.sort(key=key)
    return [p["sku"] for p in ordered]


def smallest_changes(products, brief):
    # Search *every* smaller quantity and every larger cap one paise at a time.
    # Boundary errors in the application's division/minimum logic would disagree.
    choices = {"quantity": range(brief["quantity"] - 1, 0, -1)}
    largest = max(p["price_paise"] for p in products)
    for key, ceiling in [("unit_paise", largest), ("total_paise", largest * brief["quantity"])]:
        if brief[key] is not None:
            choices[key] = range(brief[key] + 1, ceiling + 2)
    expected = {}
    for key, values in choices.items():
        for value in values:
            changed = {**brief, key: value}
            if any(feasible(p, changed) for p in products):
                expected[key] = value
                break
    return expected


class IndependentOracleTests(unittest.TestCase):
    def test_1000_seeded_orders_against_exhaustive_small_catalog(self):
        rng = random.Random(20261224)
        stats = {"matched": 0, "no_match": 0, "actionable": 0}
        for case in range(1000):
            products = [{"sku": f"P-{i}", "name": f"Test {i}", "stock": rng.randrange(9),
                         "price_paise": rng.randrange(1, 9), "version": 1,
                         "weight_g": rng.choice([None, 1000, 1300, 1500]),
                         "ram_gb": rng.choice([None, 8, 16, 32]),
                         "ssd_gb": rng.choice([None, 256, 512, 1024])}
                        for i in range(7)]
            brief = {**empty_brief(), "quantity": rng.randrange(1, 9),
                     "ram_gb": rng.choice([None, None, 8, 16, 32]),
                     "ssd_gb": rng.choice([None, None, 256, 512]),
                     "weight_g": rng.choice([None, None, 1300, 1500]),
                     "unit_paise": rng.choice([None, 3, 5, 8]),
                     "total_paise": rng.choice([None, 8, 16, 48])}
            brief["flexible"] = brief["unit_paise"] is None and brief["total_paise"] is None
            for flag in ("unit_strict", "total_strict", "weight_strict", "ram_strict", "ssd_strict"):
                brief[flag] = rng.choice([True, False])
            preferences = [
                {"field": "weight_g", "mode": "under", "value": 1500},
                {"field": "ssd_gb", "mode": "max", "value": None},
                {"field": "ram_gb", "mode": "at_least", "value": 16},
                {"field": "price_paise", "mode": "min", "value": None},
            ]
            brief["preferences"] = rng.sample(preferences, rng.randrange(1, 4))
            result = evaluate(brief, products)
            eligible = [p for p in products if feasible(p, brief)]
            with self.subTest(case=case):
                self.assertEqual([m["product"]["sku"] for m in result["eligible"]], expected_order(eligible, brief))
                self.assertEqual(result["eligible_count"], len(eligible))
                self.assertCountEqual([m["product"]["sku"] for m in result["excluded"]],
                                      [p["sku"] for p in products if p not in eligible])
                for m in result["eligible"]:
                    self.assertEqual(m["total_paise"], m["product"]["price_paise"] * brief["quantity"])
                for m in itertools.chain(result["eligible"], result["excluded"]):
                    self.assertTrue(m["reasons"])
                if eligible:
                    stats["matched"] += 1
                    self.assertFalse(result["alternatives"])
                else:
                    stats["no_match"] += 1
                    expected = smallest_changes(products, brief)
                    actual = {}
                    for option in result["alternatives"]:
                        self.assertEqual(len(option["patch"]), 1)
                        actual.update(option["patch"])
                    self.assertEqual(actual, expected)
                    stats["actionable"] += bool(actual)
        self.assertGreater(min(stats.values()), 50)
