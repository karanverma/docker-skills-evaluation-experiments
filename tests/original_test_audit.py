import json,unittest,tempfile,pathlib,subprocess,sys

class AuditTests(unittest.TestCase):
    def test_saved_evidence_complete(self):
        p=pathlib.Path(__file__).parent/'20261110T133021Z-740e6e7'/'results.json'
        rows=json.loads(p.read_text())
        self.assertEqual(len(rows),8)
        self.assertTrue(all(r['status']=='ok' and r['response'].strip() for r in rows))
        self.assertEqual(len({(r['case_id'],r['condition']) for r in rows}),8)
    def test_scoring_schema(self):
        scores=json.loads((pathlib.Path(__file__).parent/'manual_review_pilot.json').read_text())
        self.assertEqual(len(scores),8)
        for s in scores:
            self.assertTrue(s['criteria'])
            self.assertTrue(all(v in ('met','partial','not_met','not_applicable','uncertain') for v in s['criteria'].values()))
    def test_audit_cli(self):
        root=pathlib.Path(__file__).parent
        out=subprocess.check_output([sys.executable,str(root/'audit_results.py'),str(root/'20261110T133021Z-740e6e7'/'results.json'),str(root/'manual_review_pilot.json')], text=True)
        self.assertIn('complete pairs: 4 of 4',out)

if __name__=='__main__':unittest.main()
