import importlib.util
from pathlib import Path
import unittest
import json
import re
import tempfile
from unittest.mock import patch
from types import SimpleNamespace


spec = importlib.util.spec_from_file_location('canvas_eval', Path(__file__).with_name('run.py'))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class RunnerEvidenceTests(unittest.TestCase):
    def test_trigger_marker_in_tool_output_is_not_an_agent_response(self):
        events = [
            {'type': 'item.completed', 'item': {'type': 'command_execution', 'text': 'CANVAS_EVAL_fake'}},
            {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'No skill loaded.'}},
        ]
        self.assertNotIn('CANVAS_EVAL_fake', runner.final_messages(events))

    def test_usage_is_taken_from_completed_turn(self):
        events = [{'type': 'turn.completed', 'usage': {'input_tokens': 12, 'cached_input_tokens': 8, 'output_tokens': 3}}]
        self.assertEqual(runner.usage(events)['cached_input_tokens'], 8)
        self.assertIsNone(runner.usage([]))


class LocalRunnerTests(unittest.TestCase):
    def test_check_mode_does_not_start_a_model(self):
        import sys
        with patch.object(sys, 'argv', ['run.py', 'check']), patch.object(runner.subprocess, 'run') as call:
            self.assertEqual(runner.main(), 0)
            call.assert_not_called()

    def test_model_configuration_merges_personal_values_by_host(self):
        config_spec = importlib.util.spec_from_file_location('canvas_config', runner.ROOT / 'skills/canvas/scripts/config.py')
        config = importlib.util.module_from_spec(config_spec)
        config_spec.loader.exec_module(config)
        with tempfile.TemporaryDirectory() as directory:
            personal = Path(directory) / 'config.toml'
            defaults = runner.ROOT / 'config' / 'defaults.toml'
            missing = config.resolve(defaults, personal, 'codex')
            self.assertEqual(missing['models'], {})
            personal.write_text('[models.codex]\ndefault = "codex-model"\ncanvas-review = "review-model"\n[models.claude]\ndefault = "custom-sonnet"\n')
            codex = config.resolve(defaults, personal, 'codex')
            claude = config.resolve(defaults, personal, 'claude')
            self.assertEqual(codex['models']['default'], 'codex-model')
            self.assertEqual(codex['models']['canvas-review'], 'review-model')
            self.assertEqual(claude['models']['default'], 'custom-sonnet')
            self.assertNotIn('orchestrator', claude['models'])
            self.assertNotIn('canvas-review', claude['models'])
            personal.write_text('models = "invalid"\n')
            with self.assertRaisesRegex(ValueError, 'must be a TOML table'):
                config.resolve(defaults, personal, 'codex')

    def test_package_checks_and_cases(self):
        self.assertEqual(runner.check(), [])
        cases = json.loads((Path(__file__).with_name('cases.json')).read_text())
        self.assertEqual({c['id'] for c in cases}, {
            'approval', 'tests', 'independent-review', 'short-bug', 'contract-gate',
            'clarify-clear', 'clarify-choice', 'clarify-freeform',
        })

    def test_skill_package_paths_exist(self):
        paths = set()
        for skill in (runner.ROOT / 'skills').glob('*/SKILL.md'):
            paths.update(re.findall(r'`(skills/[^`]+\.md)`', skill.read_text()))
        self.assertTrue(paths, 'No package paths found in skill instructions')
        for path in sorted(paths):
            with self.subTest(path=path):
                self.assertTrue((runner.ROOT / path).is_file(), f'Missing package path: {path}')

    def test_isolated_single_invocation_and_observed_files(self):
        with tempfile.TemporaryDirectory() as directory:
            codex = Path(directory) / 'host-codex'
            codex.mkdir()
            (codex / 'auth.json').write_text('synthetic login')
            case = json.loads(Path(__file__).with_name('cases.json').read_text())[0]
            skill = runner.ROOT / 'skills' / case['skill']
            def fake_run(command, **kwargs):
                workspace = Path(kwargs['cwd'])
                self.assertTrue((workspace / '.agents' / 'skills' / case['skill'] / 'SKILL.md').is_file())
                self.assertTrue((workspace / '.agents/skills/canvas/scripts/config.py').is_file())
                self.assertEqual((workspace / 'app.py').read_text(), case['files']['app.py'])
                self.assertNotIn('HOST_ONLY_VARIABLE', kwargs['env'])
                self.assertNotEqual(kwargs['env']['CODEX_HOME'], str(codex))
                temporary_auth = Path(kwargs['env']['CODEX_HOME']) / 'auth.json'
                self.assertEqual(temporary_auth.stat().st_mode & 0o777, 0o600)
                self.assertEqual(command.count('--model'), 1)
                self.assertIn('model_reasoning_effort="low"', command)
                event = {'type': 'turn.completed', 'usage': {'input_tokens': 10}}
                command_event = {'type': 'item.completed', 'item': {'type': 'command_execution'}}
                return SimpleNamespace(stdout=json.dumps(command_event) + '\n' + json.dumps(event), stderr='', returncode=0)
            with patch.dict('os.environ', {'CODEX_HOME': str(codex), 'HOST_ONLY_VARIABLE': 'not-isolated'}), patch.object(runner.subprocess, 'run', side_effect=fake_run) as call:
                result = runner.execute(skill, case['prompt'], 'example-model', files=case['files'], observe=case['observe'])
            self.assertEqual(call.call_count, 1)
            self.assertEqual(result['observed_files']['app.py'], case['files']['app.py'])
            self.assertEqual(result['usage']['input_tokens'], 10)
            self.assertEqual(result['command_count'], 1)

    def test_design_skill_includes_its_template(self):
        with tempfile.TemporaryDirectory() as directory:
            codex = Path(directory)
            (codex / 'auth.json').write_text('synthetic login')
            def fake_run(command, **kwargs):
                template = Path(kwargs['cwd']) / '.agents/skills/canvas-design/assets/design_spec.md'
                self.assertTrue(template.is_file())
                return SimpleNamespace(stdout='', stderr='', returncode=0)
            with patch.dict('os.environ', {'CODEX_HOME': str(codex)}), patch.object(runner.subprocess, 'run', side_effect=fake_run):
                runner.execute(runner.ROOT / 'skills/canvas-design', 'test', 'example-model')

    def test_canvas_skill_includes_workflow_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            codex = Path(directory)
            (codex / 'auth.json').write_text('synthetic login')
            def fake_run(command, **kwargs):
                reference = Path(kwargs['cwd']) / '.agents/skills/canvas/references/workflow.md'
                self.assertTrue(reference.is_file())
                return SimpleNamespace(stdout='', stderr='', returncode=0)
            with patch.dict('os.environ', {'CODEX_HOME': str(codex)}), patch.object(runner.subprocess, 'run', side_effect=fake_run):
                runner.execute(runner.ROOT / 'skills/canvas', 'test', 'example-model')

    def test_direct_skills_can_access_shared_config_in_isolated_package(self):
        for name in ('canvas-design', 'canvas-implement', 'canvas-review'):
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as directory:
                codex = Path(directory)
                (codex / 'auth.json').write_text('synthetic login')
                def fake_run(command, **kwargs):
                    package = Path(kwargs['cwd']) / '.agents'
                    self.assertTrue((package / 'skills/canvas/scripts/config.py').is_file())
                    self.assertTrue((package / 'config/defaults.toml').is_file())
                    return SimpleNamespace(stdout='', stderr='', returncode=0)
                with patch.dict('os.environ', {'CODEX_HOME': str(codex)}), patch.object(runner.subprocess, 'run', side_effect=fake_run):
                    runner.execute(runner.ROOT / 'skills' / name, 'test', 'example-model')

    def test_eval_requires_explicit_model(self):
        import sys
        with patch.object(sys, 'argv', ['run.py', 'eval', 'approval']), patch.object(runner.subprocess, 'run') as call:
            with self.assertRaises(SystemExit) as error:
                runner.main()
            self.assertEqual(error.exception.code, 2)
            call.assert_not_called()

    def test_eval_rejects_non_luna_model_without_invoking_codex(self):
        import sys
        with patch.object(sys, 'argv', ['run.py', 'eval', 'approval', '--model', 'other-model']), patch.object(runner.subprocess, 'run') as call:
            with self.assertRaises(SystemExit) as error:
                runner.main()
            self.assertEqual(error.exception.code, 2)
            call.assert_not_called()

    def test_rejects_observed_path_outside_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            codex = Path(directory)
            (codex / 'auth.json').write_text('synthetic login')
            with patch.dict('os.environ', {'CODEX_HOME': str(codex)}), patch.object(runner.subprocess, 'run') as call:
                with self.assertRaisesRegex(ValueError, 'Unsafe observed path'):
                    runner.execute(runner.ROOT / 'skills' / 'canvas-implement', 'test', 'model', observe=['../escape'])
                call.assert_not_called()

    def test_rejects_observed_symlink_outside_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            codex = Path(directory)
            (codex / 'auth.json').write_text('synthetic login')
            def fake_run(command, **kwargs):
                (Path(kwargs['cwd']) / 'output.txt').symlink_to(codex / 'auth.json')
                return SimpleNamespace(stdout='', stderr='', returncode=0)
            with patch.dict('os.environ', {'CODEX_HOME': str(codex)}), patch.object(runner.subprocess, 'run', side_effect=fake_run):
                with self.assertRaisesRegex(ValueError, 'Unsafe observed path'):
                    runner.execute(runner.ROOT / 'skills' / 'canvas-implement', 'test', 'model', observe=['output.txt'])

    def test_rejects_fixture_path_outside_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            codex = Path(directory)
            (codex / 'auth.json').write_text('synthetic login')
            with patch.dict('os.environ', {'CODEX_HOME': str(codex)}):
                with self.assertRaisesRegex(ValueError, 'Unsafe case path'):
                    runner.execute(runner.ROOT / 'skills' / 'canvas-implement', 'test', 'example-model', files={'../escape': 'x'})


if __name__ == '__main__':
    unittest.main()
