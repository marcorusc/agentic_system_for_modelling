"""Which Python validates a v2 handoff when the hook's own Python lacks the contract package."""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from scripts import boolean_contract

REPOSITORY = Path(__file__).resolve().parents[2]
PIN = tomllib.loads((REPOSITORY / 'setup/dependencies.toml').read_text())
REQUIREMENT = f'{PIN["package"]}=={PIN["version"]}'
# the package and, as --with, each dependency pin: the same arguments setup writes into the specialist launches
LAUNCH = ['--from', REQUIREMENT, *(argument for name, version in sorted(PIN['dependency_pins'].items())
                                   for argument in ('--with', f'{name}=={version}'))]
SCRIPT = str(Path(boolean_contract.__file__).resolve())
DATA = {'handoff_type': 'neko-to-maboss'}


def completed(stdout=b'validated\n', returncode=0):
    return subprocess.CompletedProcess([], returncode, stdout, b'')


class PluginLaunch(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / '.setup').mkdir()
        (self.root / 'setup').mkdir()
        shutil.copy(REPOSITORY / 'setup/dependencies.toml', self.root / 'setup/dependencies.toml')
        self.uvx = self.root / 'bin/uvx'
        self.uvx.parent.mkdir()
        self.uvx.write_text('')

    def settings(self, **values):
        (self.root / '.setup/local.json').write_text(json.dumps(values))

    def test_plugin_mode_launches_the_pinned_package_from_the_uv_cache(self):
        self.settings(environment_mode='plugin', uv_path=str(self.uvx))
        command, environment = boolean_contract._plugin_launch(self.root)
        self.assertEqual(command, [str(self.uvx), '--offline', *LAUNCH, 'python', '-I', '-B', SCRIPT])
        from scripts.setup_support.environment import plugin_requirements
        self.assertEqual(LAUNCH, plugin_requirements(PIN))
        self.assertIn('--with', LAUNCH)
        # uvx delegates to the uv binary installed beside it
        self.assertEqual(environment['PATH'].split(os.pathsep)[0], str(self.uvx.parent))

    def test_no_plugin_launch_outside_plugin_mode_or_without_uvx(self):
        self.assertIsNone(boolean_contract._plugin_launch(self.root))  # setup never ran
        self.settings(environment_mode='managed', env_prefix='/opt/modelling')
        self.assertIsNone(boolean_contract._plugin_launch(self.root))
        self.settings(environment_mode='plugin', uv_path=str(self.root / 'bin/missing'))
        self.assertIsNone(boolean_contract._plugin_launch(self.root))
        self.settings(environment_mode='plugin')
        self.assertIsNone(boolean_contract._plugin_launch(self.root))


class Selection(unittest.TestCase):
    def validate(self, python, launch, result=None, error=None):
        """Run validate_metadata as a hook whose own Python lacks the package; return the subprocess call."""
        with mock.patch.object(boolean_contract, '_validate', side_effect=ImportError), \
             mock.patch('scripts.codex.dispatcher.launch.launch_configuration', return_value=(python, {'A': '1'})), \
             mock.patch.object(boolean_contract, '_plugin_launch', return_value=launch), \
             mock.patch.object(boolean_contract.subprocess, 'run', return_value=result or completed(),
                               side_effect=error) as run:
            try:
                boolean_contract.validate_metadata(DATA)
            finally:
                self.call = run.call_args
        return self.call

    def test_plugin_launch_is_used_when_no_python_is_configured(self):
        # launch_configuration falls back to the hook's own Python, which has just failed the import
        call = self.validate(sys.executable, (['/x/uvx', '--offline', 'python', SCRIPT], {'B': '2'}))
        self.assertEqual(call.args[0], ['/x/uvx', '--offline', 'python', SCRIPT])
        self.assertEqual(call.kwargs['env'], {'B': '2'})

    def test_a_configured_python_wins_over_the_plugin_launch(self):
        call = self.validate('/opt/modelling/bin/python', (['/x/uvx'], {}))
        self.assertEqual(call.args[0], ['/opt/modelling/bin/python', SCRIPT])
        self.assertEqual(call.kwargs['env'], {'A': '1'})

    def test_without_either_the_current_python_is_kept(self):
        call = self.validate(sys.executable, None)
        self.assertEqual(call.args[0], [sys.executable, SCRIPT])

    def test_a_refused_manifest_and_a_missing_package_are_different_errors(self):
        with self.assertRaisesRegex(ValueError, 'v2 contract validation failed: the manifest is not a valid'):
            self.validate('/opt/modelling/bin/python', None, completed(b'invalid\n', 2))
        # an old or missing package, or a uvx launch that found nothing in its cache
        for result in (completed(b'unavailable\n', 3), completed(b'', 2)):
            with self.assertRaises(ValueError) as caught:
                self.validate(sys.executable, (['/x/uvx'], {}), result)
            message = str(caught.exception)
            self.assertIn('v2 contract validation failed: no Python with', message)
            self.assertIn(REQUIREMENT, message)
            self.assertIn('.setup/dispatcher.local.json', message)
            self.assertIn('python_executable', message)
            self.assertNotIn('not a valid', message)

    def test_the_plugin_remedy_names_the_command_that_fills_the_cache(self):
        with self.assertRaisesRegex(ValueError, re.escape(f'uvx {" ".join(LAUNCH)} python -c pass')):
            self.validate(sys.executable, (['/x/uvx'], {}), completed(b'', 2))
        with self.assertRaises(ValueError) as caught:
            self.validate('/opt/modelling/bin/python', None, completed(b'unavailable\n', 3))
        self.assertNotIn('uvx', str(caught.exception))

    def test_a_launch_that_cannot_start_is_reported(self):
        for error in (OSError('missing'), subprocess.TimeoutExpired('uvx', 1)):
            with self.assertRaisesRegex(ValueError, 'could not run'):
                self.validate(sys.executable, (['/x/uvx'], {}), error=error)


class Child(unittest.TestCase):
    def run_main(self, error):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(boolean_contract, '_validate', side_effect=error), \
             mock.patch.object(sys, 'stdin', mock.Mock(buffer=io.BytesIO(json.dumps(DATA).encode()))), \
             redirect_stdout(out), redirect_stderr(err):
            code = boolean_contract.main()
        return code, out.getvalue()

    def test_the_child_says_whether_the_package_or_the_manifest_failed(self):
        self.assertEqual(self.run_main(None), (0, 'validated\n'))
        self.assertEqual(self.run_main(ValueError('bad')), (2, 'invalid\n'))
        self.assertEqual(self.run_main(ImportError('absent')), (3, 'unavailable\n'))


@unittest.skipUnless(shutil.which('uvx'), 'uvx is not installed')
class RealPluginLaunch(unittest.TestCase):
    def test_the_cached_plugin_package_answers_through_uvx(self):
        uvx = shutil.which('uvx')
        probe = subprocess.run([uvx, '--offline', *LAUNCH, 'python', '-I', '-B', '-c',
                                'import mcp_biomodelling_servers.handoff'], capture_output=True, timeout=120, check=False)
        if probe.returncode != 0:
            self.skipTest(f'{REQUIREMENT} is not in the uv cache')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / '.setup').mkdir()
            (root / 'setup').mkdir()
            shutil.copy(REPOSITORY / 'setup/dependencies.toml', root / 'setup/dependencies.toml')
            (root / '.setup/local.json').write_text(json.dumps({'environment_mode': 'plugin', 'uv_path': uvx}))
            command, environment = boolean_contract._plugin_launch(root)
        # The launch reaches the real contract reader: it reads this manifest and refuses it as invalid.
        result = subprocess.run(command, input=json.dumps(DATA).encode(), capture_output=True, env=environment,
                                timeout=120, check=False)
        self.assertEqual((result.returncode, result.stdout), (2, b'invalid\n'))


if __name__ == '__main__':
    unittest.main()
