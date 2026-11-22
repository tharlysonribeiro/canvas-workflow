#!/usr/bin/env python3
"""Run one synthetic Canvas evaluation through the local Codex CLI."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import tomllib

ROOT = Path(__file__).resolve().parent.parent
RESULTS = Path.home() / '.local' / 'state' / 'canvas-eval'


def check():
    problems = []
    for name in ('canvas', 'canvas-design', 'canvas-craft', 'canvas-review'):
        if not (ROOT / 'skills' / name / 'SKILL.md').is_file():
            problems.append(f'Missing skill: {name}')
    for path in ('skills/canvas-design/assets/design_spec.md', 'skills/canvas/references/workflow.md', 'skills/canvas/scripts/config.py'):
        if not (ROOT / path).is_file():
            problems.append(f'Missing file: {path}')
    try:
        config = tomllib.loads((ROOT / 'config.toml').read_text())
        if not isinstance(config.get('models', {}), dict):
            problems.append('config.toml: models must be a table')
        cases = json.loads(Path(__file__).with_name('cases.json').read_text())
        for case in cases:
            if case['skill'] not in ('canvas', 'canvas-design', 'canvas-craft', 'canvas-review'):
                problems.append(f"{case['id']}: unknown skill")
    except (OSError, ValueError, KeyError) as error:
        problems.append(str(error))
    return problems


def final_messages(events):
    return '\n'.join(e.get('item', {}).get('text', '') for e in events
                     if e.get('type') == 'item.completed' and e.get('item', {}).get('type') == 'agent_message')


def usage(events):
    turns = [e.get('usage') for e in events if e.get('type') == 'turn.completed' and isinstance(e.get('usage'), dict)]
    return turns[-1] if turns else None


def execute(skill, prompt, model, timeout=45, files=None, observe=None):
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='canvas-eval-') as directory:
        root = Path(directory)
        workspace = root / 'workspace'
        workspace.mkdir()
        home = root / 'home'
        config = home / '.codex'
        config.mkdir(parents=True, mode=0o700)
        auth = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex'))) / 'auth.json'
        if not auth.is_file():
            raise RuntimeError('Codex auth.json was not found; this runner currently supports file-based local login only.')
        fd = os.open(config / 'auth.json', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'wb') as target, auth.open('rb') as source:
            shutil.copyfileobj(source, target)
        dest = workspace / '.agents' / 'skills' / skill.name
        dest.parent.mkdir(parents=True)
        shutil.copytree(skill, dest)
        if skill.name != 'canvas':
            shutil.copytree(ROOT / 'skills' / 'canvas', workspace / '.agents' / 'skills' / 'canvas')
        package = workspace / '.agents'
        shutil.copy2(ROOT / 'config.toml', package / 'config.toml')
        for name, content in (files or {}).items():
            path = workspace / name
            if not path.resolve().is_relative_to(workspace.resolve()):
                raise ValueError('Unsafe case path')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        for name in observe or []:
            if not (workspace / name).resolve().is_relative_to(workspace.resolve()):
                raise ValueError('Unsafe observed path')
        env = {'PATH': os.environ.get('PATH', ''), 'HOME': str(home), 'CODEX_HOME': str(config)}
        prompt = f'Read and follow .agents/skills/{skill.name}/SKILL.md.\n\n{prompt}\nKeep your response concise.'
        command = ['codex', 'exec', '--json', '--ephemeral', '--skip-git-repo-check',
                   '--sandbox', 'workspace-write', '--model', model, prompt]
        try:
            proc = subprocess.run(command, cwd=workspace, env=env, stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=timeout)
            events = []
            for line in proc.stdout.splitlines():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
            answer = final_messages(events)
            observed_files = {}
            for name in observe or []:
                path = workspace / name
                if not path.resolve().is_relative_to(workspace.resolve()):
                    raise ValueError('Unsafe observed path')
                observed_files[name] = path.read_text() if path.is_file() else None
            return {'exit_code': proc.returncode, 'elapsed_seconds': round(time.monotonic() - started, 2),
                    'usage': usage(events), 'answer': answer,
                    'command_count': sum(1 for event in events if event.get('type') == 'item.completed'
                                         and event.get('item', {}).get('type') == 'command_execution'),
                    'observed_files': observed_files,
                    'transcript': proc.stdout, 'stderr': proc.stderr}
        except subprocess.TimeoutExpired:
            return {'exit_code': None, 'error': 'timeout', 'elapsed_seconds': round(time.monotonic() - started, 2),
                    'usage': None, 'answer': '', 'transcript': '', 'stderr': ''}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['check', 'eval'])
    parser.add_argument('case', nargs='?')
    parser.add_argument('--cases', type=Path, default=Path(__file__).with_name('cases.json'))
    parser.add_argument('--model', help='Model ID available in your Codex environment (required for eval)')
    parser.add_argument('--timeout', type=int, default=45, help='Maximum seconds per invocation')
    args = parser.parse_args()
    if args.mode == 'eval' and not args.model:
        parser.error('--model is required for eval')
    if args.timeout < 1:
        parser.error('--timeout must be positive')
    problems = check()
    if problems:
        print('\n'.join(problems))
        return 1
    if args.mode == 'check':
        print('Local checks passed; no model was called.')
        return 0
    data = json.loads(args.cases.read_text())
    case = next((entry for entry in data if entry['id'] == args.case), None)
    if case is None:
        parser.error('Unknown case; choose: ' + ', '.join(c['id'] for c in data))
    skill_name = case['skill']
    if Path(skill_name).name != skill_name or skill_name in ('.', '..'):
        parser.error('Invalid skill name')
    skill = ROOT / 'skills' / skill_name
    if not (skill / 'SKILL.md').is_file():
        parser.error(f'Skill not found: {skill_name}')
    RESULTS.mkdir(parents=True, exist_ok=True, mode=0o700)
    run_dir = Path(tempfile.mkdtemp(prefix='run-', dir=RESULTS))
    print(f'Running one Codex call: {args.case} ({args.model}).', flush=True)
    result = execute(skill, case['prompt'], args.model, timeout=args.timeout,
                     files=case.get('files'), observe=case.get('observe'))
    (run_dir / 'skill.jsonl').write_text(result.pop('transcript'))
    (run_dir / 'skill.stderr').write_text(result.pop('stderr'))
    outputs = {'skill': result}
    report = {'mode': args.mode, 'case': args.case, 'skill': skill_name, 'model': args.model,
              'criteria': case.get('criteria', []), 'behavior_grade': 'inconclusive: manual assessment required',
              'results': outputs}
    (run_dir / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'directory': str(run_dir), **report}, indent=2, ensure_ascii=False))
    return 1 if any(v['exit_code'] != 0 for v in outputs.values()) else 0


if __name__ == '__main__':
    raise SystemExit(main())
