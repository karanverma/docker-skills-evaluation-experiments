"""Entry point for repeatable offline checks. Requires Python 3.10+, stdlib only."""
import subprocess,sys,pathlib
root=pathlib.Path(__file__).resolve().parent
checks=[
 [sys.executable,'-m','unittest','discover','-s',str(root/'tests'),'-p','verify_handoff.py','-v'],
 [sys.executable,'-m','unittest','discover','-s',str(root/'tests'),'-p','test_evidence_and_selection.py','-v'],
 [sys.executable,'-m','unittest','discover','-s',str(root/'tests'),'-p','test_offline.py','-v'],
]
for cmd in checks:
 print('RUN:', ' '.join(cmd),flush=True)
 res=subprocess.run(cmd,cwd=root);
 if res.returncode:sys.exit(res.returncode)
print('Evidence verification successful. No live model or Docker sandbox invoked.')
