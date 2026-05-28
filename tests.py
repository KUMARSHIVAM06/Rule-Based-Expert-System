"""
tests.py
--------
Unit tests for the Rule-Based Expert System.
Run: python tests.py
"""

import unittest
from rule_engine import Rule, RuleCategory, ForwardChainingEngine
from knowledge_base import build_engine


class TestRuleMatching(unittest.TestCase):

    def test_rule_matches_when_all_conditions_met(self):
        rule = Rule("T1", "Test", ["fever", "cough"], "flu", RuleCategory.DIAGNOSTIC)
        self.assertTrue(rule.matches({"fever", "cough", "fatigue"}))

    def test_rule_does_not_match_when_partial_conditions(self):
        rule = Rule("T2", "Test", ["fever", "cough"], "flu", RuleCategory.DIAGNOSTIC)
        self.assertFalse(rule.matches({"fever"}))

    def test_rule_does_not_match_empty_facts(self):
        rule = Rule("T3", "Test", ["fever"], "flu", RuleCategory.DIAGNOSTIC)
        self.assertFalse(rule.matches(set()))

    def test_rule_repr(self):
        rule = Rule("T4", "Test", ["a", "b"], "c", RuleCategory.DIAGNOSTIC)
        self.assertIn("IF", repr(rule))
        self.assertIn("THEN", repr(rule))


class TestForwardChaining(unittest.TestCase):

    def setUp(self):
        self.engine = ForwardChainingEngine()

    def test_single_rule_fires(self):
        self.engine.add_rule(Rule("R1", "Test", ["a", "b"], "c", RuleCategory.DIAGNOSTIC))
        result = self.engine.infer(["a", "b"])
        self.assertIn("c", result.derived_facts)

    def test_multi_step_chaining(self):
        """Chain: a+b → c, then c+d → e (two-level inference)."""
        self.engine.add_rule(Rule("R1", "Step1", ["a", "b"], "c", RuleCategory.DIAGNOSTIC))
        self.engine.add_rule(Rule("R2", "Step2", ["c", "d"], "e", RuleCategory.DIAGNOSTIC))
        result = self.engine.infer(["a", "b", "d"])
        self.assertIn("c", result.derived_facts)
        self.assertIn("e", result.derived_facts)

    def test_three_level_chaining(self):
        """Chain: a → b, b → c, c → d (three levels)."""
        self.engine.add_rule(Rule("R1", "L1", ["a"], "b", RuleCategory.DIAGNOSTIC))
        self.engine.add_rule(Rule("R2", "L2", ["b"], "c", RuleCategory.DIAGNOSTIC))
        self.engine.add_rule(Rule("R3", "L3", ["c"], "d", RuleCategory.DIAGNOSTIC))
        result = self.engine.infer(["a"])
        self.assertIn("b", result.derived_facts)
        self.assertIn("c", result.derived_facts)
        self.assertIn("d", result.derived_facts)

    def test_no_rules_fire_on_empty_facts(self):
        self.engine.add_rule(Rule("R1", "Test", ["fever"], "flu", RuleCategory.DIAGNOSTIC))
        result = self.engine.infer([])
        self.assertEqual(len(result.derived_facts), 0)

    def test_already_known_fact_not_duplicated(self):
        self.engine.add_rule(Rule("R1", "Test", ["a"], "b", RuleCategory.DIAGNOSTIC))
        result = self.engine.infer(["a", "b"])   # "b" already asserted
        self.assertEqual(result.rules_fired, 1)
        self.assertEqual(len(result.derived_facts), 0)  # nothing NEW derived

    def test_case_insensitive_matching(self):
        self.engine.add_rule(Rule("R1", "Test", ["Fever", "Cough"], "flu", RuleCategory.DIAGNOSTIC))
        result = self.engine.infer(["FEVER", "cough"])
        self.assertIn("flu", result.derived_facts)

    def test_inference_log_populated(self):
        self.engine.add_rule(Rule("R1", "Test", ["a"], "b", RuleCategory.DIAGNOSTIC))
        result = self.engine.infer(["a"])
        self.assertGreater(len(result.log), 0)

    def test_log_has_init_step(self):
        result = self.engine.infer(["x"])
        self.assertEqual(result.log[0].event, "init")

    def test_log_has_complete_step(self):
        result = self.engine.infer(["x"])
        self.assertEqual(result.log[-1].event, "complete")

    def test_rule_removal(self):
        self.engine.add_rule(Rule("R1", "Test", ["a"], "b", RuleCategory.DIAGNOSTIC))
        removed = self.engine.remove_rule("R1")
        self.assertTrue(removed)
        result = self.engine.infer(["a"])
        self.assertNotIn("b", result.derived_facts)

    def test_remove_nonexistent_rule(self):
        removed = self.engine.remove_rule("NONEXISTENT")
        self.assertFalse(removed)


class TestKnowledgeBase(unittest.TestCase):

    def setUp(self):
        self.engine = build_engine()

    def test_rules_loaded(self):
        self.assertGreaterEqual(len(self.engine.rules), 15)

    def test_influenza_diagnosis(self):
        result = self.engine.infer(["fever", "body aches", "fatigue", "cough"])
        derived = result.derived_facts
        self.assertIn("influenza likely", derived)

    def test_high_risk_influenza_chain(self):
        """Tests 3-level chaining: R02 + R08 → R13."""
        result = self.engine.infer(
            ["fever", "body aches", "fatigue", "cough", "elderly patient", "diabetes"]
        )
        self.assertIn("influenza likely", result.derived_facts)
        self.assertIn("high-risk patient profile", result.derived_facts)
        self.assertIn("high-risk influenza — escalate care", result.derived_facts)

    def test_severe_hypoxia_chain(self):
        """Tests 2-level chaining: R09 → R11."""
        result = self.engine.infer(
            ["shortness of breath", "spo2 < 94%", "spo2 < 90%"]
        )
        self.assertIn("respiratory distress", result.derived_facts)
        self.assertIn("severe hypoxia — immediate care needed", result.derived_facts)

    def test_antibiotic_chain(self):
        """Tests 3-level chaining: R10 + R08 → R15."""
        result = self.engine.infer(
            ["high temperature (>38.5c)", "stiff neck", "headache",
             "elderly patient", "diabetes"]
        )
        self.assertIn("possible meningitis — urgent evaluation", result.derived_facts)
        self.assertIn("high-risk patient profile", result.derived_facts)
        self.assertIn("antibiotic treatment indicated", result.derived_facts)

    def test_passes_gt_1_for_chained_rules(self):
        """Chained rules must require more than 1 pass."""
        result = self.engine.infer(
            ["fever", "body aches", "fatigue", "cough", "elderly patient", "diabetes"]
        )
        self.assertGreater(result.passes, 1)

    def test_covid_diagnosis(self):
        result = self.engine.infer(["fever", "cough", "loss of smell", "loss of taste"])
        self.assertIn("covid-19 (mild) suspected", result.derived_facts)

    def test_travel_illness_chain(self):
        result = self.engine.infer(["fever", "fatigue", "body aches", "recent travel"])
        self.assertIn("viral syndrome", result.derived_facts)
        self.assertIn("travel-related illness — evaluate for malaria/dengue",
                      result.derived_facts)


if __name__ == "__main__":
    print("Running Rule-Based Expert System Tests …\n")
    loader = unittest.TestLoader()
    suite  = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestRuleMatching))
    suite.addTests(loader.loadTestsFromTestCase(TestForwardChaining))
    suite.addTests(loader.loadTestsFromTestCase(TestKnowledgeBase))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    print(f"\n{'PASSED' if result.wasSuccessful() else 'FAILED'} — "
          f"{result.testsRun} tests, {len(result.failures)} failures, "
          f"{len(result.errors)} errors")
