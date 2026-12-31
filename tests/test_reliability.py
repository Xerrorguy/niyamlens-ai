import unittest
from core.demo import demo_pages,demo_pdf
from core.rule_extractor import extract_rules,parse_constraint
from core.pdf_processor import extract_pdf_text
from core.decision_engine import simulate_decision,scenario_facts
from core.conflict_engine import detect_conflicts
from core.reliability import evidence_matches,friendly_error,ValidationError

class TestReliability(unittest.TestCase):
    def setUp(self):
        self.pages=demo_pages("Secret Santa — sample rules")
        self.analysis=extract_rules(self.pages,"Demo")
    def test_source_quotes(self):
        self.assertTrue(self.analysis.rules)
        self.assertTrue(all(evidence_matches(r,self.pages) for r in self.analysis.rules))
    def test_demo_pdf(self):
        pages=extract_pdf_text(demo_pdf("Secret Santa — sample rules"))
        self.assertEqual(len(pages),2)
        self.assertIn("1 to 3 members",pages[0]["text"])
    def test_uploaded_sample_preserves_constraints(self):
        pages=extract_pdf_text(demo_pdf("Conflicting competition policy — fictional"))
        rules=extract_rules(pages).rules
        self.assertEqual({x["subject"] for x in detect_conflicts(rules)},{"team size","page count"})
    def test_violation(self):
        d=simulate_decision("We are a team of 5 members. We are using an old GitHub repository. We have a previously developed project.",self.analysis.rules)
        self.assertEqual(d["overall_status"],"Rule Conflict Detected")
        self.assertEqual(sum(a["status"]=="Violated" for a in d["assessments"]),3)
    def test_missing(self):
        d=simulate_decision("I am participating solo.",self.analysis.rules)
        self.assertEqual(d["overall_status"],"More Information Required")
        self.assertTrue(any(a["status"]=="Satisfied" for a in d["assessments"]))
    def test_conflicts(self):
        rules=extract_rules(demo_pages("Conflicting competition policy — fictional")).rules
        self.assertEqual({x["subject"] for x in detect_conflicts(rules)},{"team size","page count"})
    def test_exception_is_not_conflict(self):
        analysis=extract_rules(demo_pages("Conditional rules — fictional"))
        self.assertEqual(detect_conflicts(analysis.rules),[])
        self.assertIsNone(parse_constraint("Teams may have at least 4 members if an organizer grants an exception."))
    def test_unrecognized_rule_unknown(self):
        rule=extract_rules([{"page":1,"text":"Participants must attend the interview."}]).rules
        self.assertEqual(simulate_decision("I am participating solo.",rule)["assessments"][0]["status"],"Unknown")
    def test_conflicting_facts(self):
        self.assertNotIn("team size",scenario_facts("We have 2 members. We have 5 members."))
    def test_empty_text(self):
        with self.assertRaises(ValidationError): extract_rules([{"page":1,"text":""}])
    def test_invalid_pdf(self):
        with self.assertRaises(ValidationError): extract_pdf_text(b"not a pdf")
    def test_empty_scenario(self):
        with self.assertRaises(ValidationError): simulate_decision("",self.analysis.rules)
    def test_error_redaction(self):
        secret="private token abc"
        self.assertNotIn(secret,friendly_error(RuntimeError(secret)))
    def test_timeout(self):
        self.assertIn("timed out",friendly_error(TimeoutError("private detail")))
    def test_rate_limit_error_generic(self):
        class LimitError(Exception): status_code=429
        self.assertIn("offline demo",friendly_error(LimitError("private detail")))

if __name__=="__main__": unittest.main()
