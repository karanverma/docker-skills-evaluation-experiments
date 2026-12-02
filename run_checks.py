"""Entry point for repeatable offline checks. Requires Python 3.10+, stdlib only."""
import subprocess,sys,pathlib
root=pathlib.Path(__file__).resolve().parent
checks=[
 [sys.executable,'-m','unittest','discover','-s',str(root/'tests'),'-p','verify_handoff.py','-v'],
 [sys.executable,'-m','unittest','discover','-s',str(root/'tests'),'-p','test_evidence_and_selection.py','-v'],
 [sys.executable,'-m','unittest','discover','-s',str(root/'tests'),'-p','test_offline.py','-v'],
 [sys.executable,str(root/'discovery_evals'/'validate_dataset.py')],
 [sys.executable,str(root/'report_schema'/'validate_reports.py')],
 [sys.executable,str(root/'publication_check'/'check_consistency.py')],
 [sys.executable,'-m','unittest','discover','-s',str(root/'publication_check'),'-p','test_*.py','-v'],
]
for cmd in checks:
 print('RUN:', ' '.join(cmd),flush=True)
 res=subprocess.run(cmd,cwd=root);
 if res.returncode:sys.exit(res.returncode)
print('Evidence verification successful. No live model or Docker sandbox invoked.')
