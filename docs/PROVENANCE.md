# Provenance and package design

This handoff was reconstructed from conversation-attached source archives and the uploaded run outputs on 13 Nov 2026. Uploaded evidence ZIPs under `evidence/original_*.zip` have not been edited. Extracted evidence was byte-copied from those same archives. The Python files are the most recent bundled copies available; the paired model script's misleading Gemini-only docstring was corrected to OpenRouter (functional code unchanged). The offline prototype directory was reorganized for reproducible checks; the copied original tests had import/fixture paths updated to match the new layout. The review CSV was copied from the previous first-pass scoring package without altering judgment values.

`run_checks.py` validates artifact integrity and runs local tests, but cannot establish model reliability, rubric truth, upstream Docker compatibility, or real sandbox security.
