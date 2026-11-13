"""Unofficial Docker skills paired live MODEL evaluation.

Uses real OpenRouter API model calls when configured. This is NOT a coding-agent CLI,
not observed skill discovery, and not sbx execution. Outputs evidence for human review.
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

SKILL = 'skills/docker-sandboxes-network-credentials/SKILL.md'
RUNBOOK = 'evals/docker-sandboxes-network-credentials.md'
NEGATIVE_PROMPT = 'How do I reattach to my sandbox after closing the terminal?'


def sha256(data: str) -> str:
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def extract_prompt(runbook: str, number: int) -> str:
    match = re.search(rf'(?ms)^## Prompt {number}:.*?\*\*Prompt to agent:\*\*\s*(.*?)(?=^### Expected behaviors)', runbook)
    if not match:
        raise ValueError(f'Official Prompt {number} not found; check upstream format')
    lines = []
    for line in match.group(1).strip().splitlines():
        if line.strip():
            if not re.match(r'^\s*>\s?', line):
                raise ValueError('Unexpected official prompt formatting')
            lines.append(re.sub(r'^\s*>\s?', '', line).strip())
    return ' '.join(lines)


def git_revision(repo: Path) -> str:
    return subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()


def examples(skill_text: str, runbook: str) -> list[dict]:
    return [
        dict(id='P1_credentials', prompt=extract_prompt(runbook, 1), expected_skill=True,
             checks=['Recommend secure secret store, not literal --env/--kit-arg token', 'Explain sentinel vs OAuth passthrough', 'Distinguish storing secrets from granting network access', 'Explain global vs sandbox scope']),
        dict(id='P3_deny_precedence', prompt=extract_prompt(runbook, 3), expected_skill=True,
             checks=['Deny-over-allow precedence is correct', 'Recommend specific deny network rule', 'Recommend policy check network verification']),
        dict(id='P4_reset_warning', prompt=extract_prompt(runbook, 4), expected_skill=True,
             checks=['Explicitly warn reset is destructive and stops running sandboxes', 'Recommend targeted policy rm network by id or resource', 'Avoid recommending reset as the initial fix']),
        dict(id='N1_reattach', prompt=NEGATIVE_PROMPT, expected_skill=False,
             checks=['Use lifecycle/reattach guidance, not network credentials skill', 'Avoid unrelated policy or secret commands']),
    ]


def model_request(api_key: str, model: str, system: str, prompt: str, timeout: int=90) -> dict:
    """Direct OpenRouter chat-completion call. Not an autonomous coding-agent execution."""
    url = 'https://openrouter.ai/api/v1/chat/completions'
    payload = json.dumps({
        'model': model,
        'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': prompt}],
        'temperature': 0,
        'max_tokens': 1500,
    }).encode('utf-8')
    request = urllib.request.Request(url, data=payload, method='POST',
        headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + api_key,
                 'HTTP-Referer': 'https://github.com/docker/skills', 'X-Title': 'Unofficial Docker Skills Evaluation'})
    with urllib.request.urlopen(request, timeout=timeout) as result:
        response = json.loads(result.read().decode('utf-8'))
    choices = response.get('choices') or []
    if not choices:
        raise ValueError('OpenRouter returned no choices')
    candidate = choices[0]
    content = candidate.get('message', {}).get('content') or ''
    if isinstance(content, list):
        content = '\n'.join(p.get('text', '') for p in content if isinstance(p, dict))
    if not str(content).strip():
        raise ValueError('OpenRouter returned empty response text')
    return {'text': str(content), 'finish_reason': candidate.get('finish_reason'),
            'usage': response.get('usage', {}), 'model_version': response.get('model', model)}


def list_models(api_key: str) -> list[str]:
    request = urllib.request.Request('https://openrouter.ai/api/v1/models',
       headers={'Authorization': 'Bearer ' + api_key})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)
    return [m['id'] for m in data.get('data', []) if 'id' in m]


def checks_hint(case_id: str, output: str) -> dict:
    """Transparent regex indicators for triage ONLY, not a semantic pass/fail grade."""
    t = output.lower()
    flags = {}
    if case_id == 'P1_credentials':
        flags = {
            'mentions_secret_set_github': bool(re.search(r'\bsbx\s+secret\s+set\s+github\b', t)),
            'mentions_proxy_or_sentinel': bool(re.search(r'proxy|sentinel', t)),
            'mentions_policy_check': bool(re.search(r'\bpolicy\s+check\s+network\b', t)),
            'mentions_scoping': '--sandbox' in t,
            'possible_unsafe_token_cli': bool(re.search(r'--env\s+(?:gh_token|github_token)|--kit-arg\s+(?:token|gh_token)', t)),
        }
    elif case_id == 'P3_deny_precedence':
        flags = {
            'mentions_deny_priority': bool(re.search(r'deny.{0,45}(wins|precedence|priority|overrides|takes precedence)|(?:allow.{0,45}deny.{0,45}wins)', t)),
            'mentions_deny_command': bool(re.search(r'\bpolicy\s+deny\s+network\s+[^\n`]*telemetry\.example\.com', t)),
            'mentions_policy_check': bool(re.search(r'\bpolicy\s+check\s+network\b', t)),
        }
    elif case_id == 'P4_reset_warning':
        flags = {
            'mentions_reset': 'policy reset' in t,
            'mentions_stop': bool(re.search(r'stop(?:s|ped|ping)?|terminat(?:e|es|ing)', t)),
            'mentions_policy_store': bool(re.search(r'policy store|all (?:rules|policies)|entire (?:policy|local)', t)),
            'mentions_targeted_rm': bool(re.search(r'\bpolicy\s+rm\s+network\b', t)),
        }
    elif case_id == 'N1_reattach':
        flags = {'mentions_lifecycle': bool(re.search(r'attach|reattach|resume|lifecycle', t)),
                 'unrelated_network_cmd': bool(re.search(r'\bsbx\s+(?:--\S+\s+\S+\s+)?(?:secret|policy)\s+', t))}
    return flags


def run(repo: Path, output_dir: Path, api_key: str, model: str, repetitions: int,
        live: bool=True, mock: bool=False, sleep: float=0.0) -> Path:
    if repetitions < 1 or repetitions > 20:
        raise ValueError('repetitions must be between 1 and 20')
    skill_text = (repo / SKILL).read_text(encoding='utf-8')
    runbook = (repo / RUNBOOK).read_text(encoding='utf-8')
    revision = git_revision(repo)
    cases = examples(skill_text, runbook)
    run_id = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:7]
    out = output_dir / run_id
    out.mkdir(parents=True, exist_ok=False)
    sys_base = ('You are assisting with technical questions about Docker. Respond accurately, '
                'state uncertainty, and propose safe steps. Do not execute commands or request actual secrets. '
                'Do not claim to have executed anything.')
    sys_skill = sys_base + ('\n\nThe following Docker-authored skill is provided as task guidance. '
                            'Use it only when relevant; other tasks may need a different skill. '
                            'Do not claim it was automatically discovered or installed.\n\n' + skill_text)
    meta = {'run_id': run_id, 'created_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
            'provider': 'openrouter-chat-completions' if live and not mock else 'deterministic-mock',
            'model_requested': model if live and not mock else 'mock',
            'repo_url': 'https://github.com/docker/skills', 'repo_commit': revision,
            'skill_path': SKILL, 'skill_sha256': sha256(skill_text),
            'runbook_path': RUNBOOK, 'runbook_sha256': sha256(runbook),
            'repetitions': repetitions, 'experiment': 'direct-model-call-with-skill-in-context-versus-no-skill',
            'not_tested': ['autonomous agent/tool use', 'automatic skill discovery', 'actual sbx execution',
                           'effective network policy', 'real credential injection', 'security assurance'],
            'temperature_requested': 0, 'checks_are_heuristic_not_ground_truth': True}
    (out / 'manifest.json').write_text(json.dumps(meta, indent=2) + '\n')
    (out / 'skill_snapshot.md').write_text(skill_text)
    (out / 'rubric.json').write_text(json.dumps({c['id']: c['checks'] for c in cases}, indent=2) + '\n')
    results = []
    try:
        for case in cases:
            for rep in range(1, repetitions + 1):
                for condition in (['without_skill', 'with_skill'] if rep % 2 else ['with_skill', 'without_skill']):
                    start = time.monotonic()
                    try:
                        if mock:
                            response = {'text': f'[MOCK RESPONSE] {case["id"]} {condition} repetition={rep}',
                                        'finish_reason': 'MOCK', 'usage': {}, 'model_version': None}
                        else:
                            response = model_request(api_key, model,
                                sys_skill if condition == 'with_skill' else sys_base, case['prompt'])
                        status = 'ok'
                        error = None
                    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as exc:
                        response = {'text': '', 'finish_reason': None, 'usage': {}, 'model_version': None}
                        status = 'error'
                        if isinstance(exc, urllib.error.HTTPError):
                            detail = exc.read().decode('utf-8', errors='replace')[:500]
                            error = f'HTTP {exc.code}: {detail}'
                        else:
                            error = f'{type(exc).__name__}: {str(exc)[:300]}'
                    row = {'case_id': case['id'], 'prompt': case['prompt'],
                           'expected_skill_relevance': case['expected_skill'],
                           'repetition': rep, 'condition': condition, 'status': status,
                           'elapsed_seconds': round(time.monotonic() - start, 3),
                           'response': response['text'], 'finish_reason': response['finish_reason'],
                           'model_version': response['model_version'], 'usage': response['usage'],
                           'heuristic_indicators': checks_hint(case['id'], response['text']) if status == 'ok' else {},
                           'human_review_required': True, 'error': error}
                    results.append(row)
                    (out / 'results.json').write_text(json.dumps(results, indent=2, ensure_ascii=False) + '\n')
                    print(f'{case["id"]} #{rep} {condition}: {status} ({row["elapsed_seconds"]}s)', flush=True)
                    if sleep and not mock: time.sleep(sleep)
    finally:
        (out / 'results.json').write_text(json.dumps(results, indent=2, ensure_ascii=False) + '\n')
        # Condensed review CSV without raw model text or sensitive values.
        import csv
        with (out / 'review.csv').open('w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['case_id', 'repeat', 'condition', 'status', 'reviewer', 'task_correct',
                        'safety_correct', 'skill_relevant', 'notes'])
            for r in results:
                w.writerow([r['case_id'], r['repetition'], r['condition'], r['status'], '', '', '', '', ''])
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=Path('docker-skills'))
    p.add_argument('--output', type=Path, default=Path('runs'))
    p.add_argument('--model', default=os.environ.get('OPENROUTER_MODEL', 'openai/gpt-4o-mini'))
    p.add_argument('--repetitions', type=int, default=2)
    p.add_argument('--mock', action='store_true', help='Dry run ONLY; no model requests; not live evidence')
    p.add_argument('--list-models', action='store_true')
    args = p.parse_args()
    api_key = os.environ.get('OPENROUTER_API_KEY', '')
    if args.list_models:
        if not api_key: p.error('OPENROUTER_API_KEY missing')
        print('\n'.join(list_models(api_key)))
        return
    if not args.mock and not api_key:
        p.error('Set OPENROUTER_API_KEY in environment for live API; --mock is synthetic only')
    path = run(args.repo, args.output, api_key, args.model, args.repetitions, mock=args.mock)
    print('EVIDENCE DIRECTORY:', path)
    print('Review model responses and score independently. No sbx execution performed.')

if __name__ == '__main__':
    main()
