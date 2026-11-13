"""Offline release-integrity verification (no model calls)."""
import pathlib,json,hashlib,csv,zipfile,collections,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class TestEvidence(unittest.TestCase):
 def test_paired_response_count(self):
  data=json.loads((ROOT/'evidence/paired_24/results.json').read_text());r=data if isinstance(data,list) else data['results'];self.assertEqual(len(r),24);self.assertTrue(all(x['status']=='ok' for x in r))
 def test_selection_controls(self):
  d=json.loads((ROOT/'evidence/selection_10/selection_results.json').read_text());self.assertEqual(len(d),10);self.assertEqual(sum(bool(x['loaded_skill']) for x in d),0);self.assertEqual(sum(bool(x['expected_load']) for x in d),6)
 def test_pinned_skill_snapshot(self):
  m=json.loads((ROOT/'evidence/paired_24/manifest.json').read_text());self.assertEqual(hashlib.sha256((ROOT/'evidence/paired_24/skill_snapshot.md').read_bytes()).hexdigest(),m['skill_sha256'])
 def test_review_rows(self):
  with (ROOT/'review/criterion_review.csv').open(newline='') as f:self.assertEqual(len(list(csv.DictReader(f))),78)
 def test_original_archives(self):
  for n in ('original_paired_24.zip','original_paired_8.zip','original_selection_10.zip'):
   with zipfile.ZipFile(ROOT/'evidence'/n) as z:self.assertIsNone(z.testzip())
if __name__=='__main__':unittest.main()
