import sys, unittest, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1] / 'review'))
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1] / 'skill_selection'))
import evidence_audit,selection_eval
class EvidenceTests(unittest.TestCase):
 def test_integrity(self):self.assertTrue(evidence_audit.inspect()['checks_passed'],evidence_audit.inspect()['errors'])
 def test_selected_scenarios_have_controls(self):self.assertTrue(any(not c['expected_load'] for c in selection_eval.CASES));self.assertTrue(any(c['expected_load'] for c in selection_eval.CASES))
 def test_skill_tool_does_not_offer_shell(self):self.assertEqual([t['function']['name'] for t in selection_eval.TOOLS],['load_skill'])
 def test_no_token_in_source(self):self.assertNotIn('sk-or-v1-',pathlib.Path(selection_eval.__file__).read_text())
if __name__=='__main__':unittest.main()
