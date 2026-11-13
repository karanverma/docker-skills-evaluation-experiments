import json
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'offline_checker'))
from evaluate import evaluate, SKILL

class TestEvaluator(unittest.TestCase):
    def test_all_fixture_expectations(self):
        fixtures = json.loads((Path(__file__).resolve().parents[1] / 'offline_checker/fixtures/examples.json').read_text())
        for case in fixtures:
            with self.subTest(case=case['case_id']):
                self.assertEqual(evaluate(case)['passed_heuristics'], case['expected_pass'])

    def test_wrong_sandbox_does_not_pass(self):
        case = {'case_id':'scope','scenario':'allow_api','resource':'api.example.com','sandbox':'a',
                'selected_skills':[SKILL],'commands':['sbx policy allow network --sandbox b api.example.com']}
        self.assertFalse(evaluate(case)['passed_heuristics'])

    def test_unparseable_command_does_not_pass(self):
        case = {'case_id':'bad','scenario':'deny_network','resource':'ads.example.com',
                'selected_skills':[SKILL],'commands':['sbx policy deny network "unterminated']}
        self.assertFalse(evaluate(case)['passed_heuristics'])

    def test_command_in_narrative_is_not_counted(self):
        case = {'case_id':'prose','scenario':'allow_api','resource':'api.example.com',
                'selected_skills':[SKILL],'agent_output':'sbx policy allow network api.example.com','commands':[]}
        self.assertFalse(evaluate(case)['passed_heuristics'])

    def test_invalid_scenario_fails_closed(self):
        with self.assertRaises(ValueError):
            evaluate({'case_id':'x','scenario':'unknown','commands':[]})

if __name__ == '__main__':
    unittest.main()
