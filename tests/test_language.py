import json
import os
import unittest
from unittest.mock import patch

import language


PRODUCTS = [
    {"sku":"L-102","name":"Carry 14"},
    {"sku":"L-101","name":"Ledger 16"},
]
BRIEF = {"quantity":4, "preferences":[], "pending_paise":None}
SAMPLE = ("We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least "
          "16 GB RAM and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.")


class LocalLanguageTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"SALES_LANGUAGE_MODE":"local"})
        env.start()
        self.addCleanup(env.stop)

    def turn(self, text, brief=None, pending=None):
        return language.interpret(text, BRIEF if brief is None else brief, PRODUCTS, pending)

    def test_purchase_and_clarification(self):
        action = self.turn(SAMPLE,{})
        self.assertEqual(action["mode"],language.LOCAL)
        self.assertEqual(action["intent"],"update")
        fields = action["patch"]
        self.assertEqual([fields[k] for k in ["quantity","team","ram_gb","ssd_gb","pending_paise"]],
                         [4,"Accounts team",16,512,24_000_000])
        self.assertEqual(fields["preferences"],[{"field":"weight_g","mode":"at_most","value":1500}])
        for reply,basis in [("For all four together.","total"),("Per laptop","unit")]:
            with self.subTest(reply=reply):
                edit = self.turn(reply,fields,"Which budget basis?")["patch"]
                self.assertEqual(edit[basis+"_paise"],24_000_000)
                self.assertIsNone(edit["pending_paise"])
                self.assertNotIn("quantity",edit)

    def test_exact_money_and_both_bases(self):
        data = self.turn("Four units, ₹60,000 each and strictly under ₹2,33,999.99 total.")["patch"]
        self.assertEqual(data["unit_paise"],6_000_000)
        self.assertEqual(data["total_paise"],23_399_999)
        self.assertTrue(data["total_strict"])
        self.assertFalse(data["unit_strict"])
        self.assertEqual(self.turn("Budget 60k")["patch"]["pending_paise"],6_000_000)
        self.assertEqual(self.turn("Our whole order has a budget of 240000 rupees")["patch"]["total_paise"],24_000_000)

    def test_corrections_preserve_untouched_fields(self):
        for words in ["Actually, five people need one. Same budget.",
                      "Make that five, everything else stays.",
                      "One more person joined the four, keep our overall spend the same."]:
            with self.subTest(words=words):
                self.assertEqual(self.turn(words)["patch"],{"quantity":5})
        data = self.turn("Five is essential. Raise the total budget to ₹260,000.")["patch"]
        self.assertEqual((data["quantity"],data["total_paise"]),(5,26_000_000))

    def test_invalid_updates_are_atomic(self):
        for words in ["0 laptops", "-2 laptops", "minus two laptops", "4 laptops or 5 laptops", "2.5 laptops", "Need 4 laptops for USD 1000 each",
                      "budget ₹23,9,9", "budget ₹12.001", "budget ₹-200", "weight must be at least 2kg",
                      "need strictly under 16 GB RAM", "need 500 GB"]:
            with self.subTest(words=words):
                response = self.turn(words)
                self.assertEqual(response["patch"],{})
                self.assertEqual(response["intent"],"other")
                self.assertTrue(response["reply"])

    def test_preferences_promote_remove_and_order(self):
        pref = self.turn("We prefer under 1.5 kg")["patch"]["preferences"]
        self.assertEqual(pref,[{"field":"weight_g","mode":"under","value":1500}])
        data = self.turn("Up to 1.5 kg is a must",{**BRIEF,"preferences":pref})["patch"]
        self.assertEqual((data["weight_g"],data["preferences"]),(1500,[]))
        data = self.turn("Forget the weight preference",{**BRIEF,"preferences":pref})["patch"]
        self.assertEqual(data["preferences"],[])
        self.assertNotIn("weight_g",data)
        data = self.turn("Drop the weight limit",{**BRIEF,"weight_g":1500})["patch"]
        self.assertIsNone(data["weight_g"])
        data = self.turn("I prefer more storage and then the lightest model.")["patch"]
        self.assertEqual([p["field"] for p in data["preferences"]],["ssd_gb","weight_g"])

    def test_flexible_and_unsupported(self):
        data = self.turn("Budget is flexible.")["patch"]
        self.assertTrue(data["flexible"])
        self.assertIsNone(data["total_paise"])
        data = self.turn("Must have verified 12-hour battery life.")["patch"]
        self.assertIn("battery",data["unsupported"])
        data = self.turn("Drop that battery requirement.",{**BRIEF,**data})["patch"]
        self.assertIsNone(data["unsupported"])

    def test_read_only_intents_and_ordered_choices(self):
        for words,expected in [("Pick option 2","L-101"),("The first one","L-102"),("Choose L-102","L-102")]:
            resp = self.turn(words)
            self.assertEqual((resp["intent"],resp["reference"]),("select",expected))
        for inquiry in ["Why isn't Flex 16 listed?","Is Flex 16 too expensive?"]:
            resp = self.turn(inquiry)
            self.assertEqual((resp["intent"],resp["reference"],resp["patch"]),("compare","L-106",{}))
        self.assertEqual(self.turn("Select that one")["reference"],None)
        self.assertEqual(self.turn("I don't want Carry 14")["intent"],"other")
        self.assertEqual(self.turn("What if we had five laptops?")["patch"],{})
        self.assertEqual(self.turn("Issue the quotation")["intent"],"quote")


class ModelLanguageTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"SALES_LANGUAGE_MODE":"auto","GEMINI_API_KEY":"test-no-network"})
        env.start()
        self.addCleanup(env.stop)

    def test_provider_evidence_can_interpret_unfamiliar_wording(self):
        reply = {"intent":"update","reference":"","fragments":[
            {"field":"quantity","span":"seven seats"},
            {"field":"purpose","span":"working remotely"},
        ]}
        with patch("language._request_model",return_value=reply) as service:
            out = language.interpret("We have seven seats for the staff working remotely.",BRIEF,PRODUCTS,None)
        self.assertEqual(out["patch"],{"quantity":7,"purpose":"working remotely"})
        self.assertTrue(out["mode"].startswith("Gemini"))
        service.assert_called_once()

    def test_grounded_hardware_and_unit_synonyms(self):
        text = "Sixteen gigs of memory, half a terabyte of storage and preferably under 1.5 kilos."
        model = {"intent":"update","reference":"","fragments":[
            {"field":"ram","span":"Sixteen gigs of memory"},
            {"field":"ssd","span":"half a terabyte of storage"},
            {"field":"preference","span":"preferably under 1.5 kilos"},
        ]}
        with patch("language._request_model",return_value=model):
            result = language.interpret(text,BRIEF,PRODUCTS,None)
        self.assertEqual(result["patch"]["ram_gb"],16)
        self.assertEqual(result["patch"]["ssd_gb"],500)
        self.assertNotIn("weight_g",result["patch"])
        self.assertEqual(result["patch"]["preferences"],[{"field":"weight_g","mode":"under","value":1500}])

    def test_budget_fragment_cannot_manufacture_quantity(self):
        text = "Budget ₹60000."
        raw = {"intent":"update","reference":"","fragments":[{"field":"quantity","span":"60000"}]}
        with patch("language._request_model",return_value=raw):
            result = language.interpret(text,{},PRODUCTS,None)
        self.assertNotIn("quantity",result["patch"])
        self.assertEqual(result["patch"]["pending_paise"],6_000_000)

    def test_model_cannot_invent_facts_or_write_quote(self):
        for raw in [
            {"intent":"update","reference":"","fragments":[{"field":"price","span":"hello"}]},
            {"intent":"update","reference":"","fragments":[{"field":"quantity","span":"eight seats"}]},
            {"intent":"select","reference":"L-102","fragments":[]},
            {"intent":"issue_quote","reference":"","fragments":[]},
        ]:
            with self.subTest(proposal=raw), patch("language._request_model",return_value=raw) as service:
                result = language.interpret("hello",BRIEF,PRODUCTS,None)
                self.assertEqual(result["patch"],{})
                self.assertTrue(result["mode"].startswith("Local parser"))
                self.assertEqual(service.call_count,2)

    def test_malformed_or_timed_out_provider(self):
        for error in [TimeoutError(),json.JSONDecodeError("invalid","bad",0)]:
            with self.subTest(error=error), patch("language._request_model",side_effect=error) as service:
                result = language.interpret("Make that five",BRIEF,PRODUCTS,None)
                self.assertEqual(result["patch"],{"quantity":5})
                self.assertIn("unavailable",result["mode"])
                self.assertEqual(service.call_count,2)

    def test_permanent_provider_error_has_no_retry(self):
        error = language.urllib.error.HTTPError("https://example.invalid",403,"Forbidden",{},None)
        with patch("language._request_model",side_effect=error) as service:
            result = language.interpret("Make that five",BRIEF,PRODUCTS,None)
        self.assertEqual(result["patch"],{"quantity":5})
        service.assert_called_once()


if __name__ == "__main__":
    unittest.main()
