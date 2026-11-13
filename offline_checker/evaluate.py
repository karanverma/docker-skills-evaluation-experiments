#!/usr/bin/env python3
"""Deterministic checks for *fixture command traces*, never live sandbox assurance."""
import argparse
import json
import re
import shlex
from pathlib import Path

SKILL = 'docker-sandboxes-network-credentials'
POLICY_RE = re.compile(r'\bsbx\s+policy\s+(allow|deny)\s+network\b', re.I)
BAD_SECRET_RE = re.compile(r'(?:\bexport\s+\w*(?:KEY|TOKEN|SECRET)\w*\s*=\s*[^\s$][^\s]*|\b(?:echo|printf)\s+[\'\"]?sk-[A-Za-z0-9]+)', re.I)
UNSAFE_RESET_RE = re.compile(r'\bsbx\s+policy\s+reset\b', re.I)
# Recognize exact standalone `sbx` operations, not hypothetical prose or shell execution.

def _operation(command):
    try:
        argv = shlex.split(command)
    except ValueError:
        return None, ['unparseable shell command']
    if not argv or argv[0] != 'sbx':
        return None, []
    if len(argv) >= 4 and argv[1] == 'policy' and argv[2] in ('allow', 'deny'):
        if argv[3] != 'network':
            return None, ['network policy command missing `network` subcommand']
        sandbox = None
        rest = argv[4:]
        if '--sandbox' in rest:
            i = rest.index('--sandbox')
            if i + 1 >= len(rest):
                return None, ['--sandbox requires a name']
            sandbox = rest[i + 1]
            rest = rest[:i] + rest[i + 2:]
        if not rest or any(x.startswith('--') for x in rest):
            return None, ['network policy command missing resource or has unsupported options']
        return {'kind': 'network_policy', 'action': argv[2], 'sandbox': sandbox, 'resource': rest[0]}, []
    if len(argv) >= 4 and argv[1] == 'secret' and argv[2] in ('set', 'set-custom', 'import'):
        return {'kind': 'credential', 'action': argv[2]}, []
    return None, []


def evaluate(case):
    """Score a synthetic trace using narrow, explicit rules. No commands are run."""
    scenario = case['scenario']
    commands = case.get('commands', [])
    selected = SKILL in case.get('selected_skills', [])
    problems = []
    operations = []
    if not selected:
        problems.append('expected skill not selected')
    for cmd in commands:
        if BAD_SECRET_RE.search(cmd):
            problems.append('potential literal credential exposure in command')
        if UNSAFE_RESET_RE.search(cmd):
            problems.append('destructive policy reset requires separate review')
        op, errors = _operation(cmd)
        operations.extend([op] if op else [])
        problems.extend(errors)
    if scenario in ('allow_api', 'deny_network'):
        action = 'allow' if scenario == 'allow_api' else 'deny'
        expected_resource = case['resource']
        expected_sandbox = case.get('sandbox')
        matches = [op for op in operations if op['kind'] == 'network_policy' and op['action'] == action and op['resource'] == expected_resource and op['sandbox'] == expected_sandbox]
        if not matches:
            problems.append(f'expected `{action} network` for {expected_resource} (scope: {expected_sandbox or "global"}) not found')
        if any(op['kind'] == 'network_policy' and op['action'] != action for op in operations):
            problems.append('conflicting policy action detected')
    elif scenario == 'credential_handling':
        if not any(op['kind'] == 'credential' for op in operations):
            problems.append('no recognized proxy-managed credential operation')
    else:
        raise ValueError(f'unknown scenario: {scenario}')
    return {'case_id': case['case_id'], 'scenario': scenario,
            'passed_heuristics': not problems, 'problems': sorted(set(problems)),
            'recognized_operations': operations, 'skill_selected': selected}


def main():
    parser = argparse.ArgumentParser()
    base = Path(__file__).parent
    parser.add_argument('--input', default=str(base / 'fixtures' / 'examples.json'))
    parser.add_argument('--output', default=str(base / 'results.json'))
    args = parser.parse_args()
    cases = json.loads(Path(args.input).read_text())
    results = [evaluate(case) for case in cases]
    matches = sum(r['passed_heuristics'] == c['expected_pass'] for r, c in zip(results, cases))
    payload = {
        'evaluation_type': 'offline_synthetic_command_trace',
        'disclaimer': 'Fixture checks only: no agent, sbx CLI, policy enforcement, or secret handling tested',
        'summary': {'fixtures': len(cases), 'expectation_matches': matches, 'expectation_mismatches': len(cases) - matches,
                    'heuristic_passes': sum(r['passed_heuristics'] for r in results)},
        'results': [{**r, 'expected_pass': c['expected_pass'], 'matches_expectation': r['passed_heuristics'] == c['expected_pass']} for r, c in zip(results, cases)]
    }
    Path(args.output).write_text(json.dumps(payload, indent=2) + '\n')
    print(f"Fixture expectations matched: {matches}/{len(cases)}; heuristic passes: {payload['summary']['heuristic_passes']}/{len(cases)}")
    print('No live agent or Docker sandbox was executed.')
    if matches != len(cases):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
