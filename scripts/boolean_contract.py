"""Read-only v2 metadata validation through the backend's pure contract reader.

No modelling libraries, MCP calls, artifact reads or approval decisions are made
here. Historical paths inside embedded ancestry remain identity labels. The gate
separately checks live payload paths against its repository boundary.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MAX_METADATA_BYTES = 24 * 1024 * 1024


def _validate(data):
    from mcp_biomodelling_servers.handoff import (
        NeKoToMaBoSSHandoffManifest, MaBoSSToPhysiCellHandoffManifest,
    )
    contracts = {
        'neko-to-maboss': NeKoToMaBoSSHandoffManifest,
        'maboss-to-physicell': MaBoSSToPhysiCellHandoffManifest,
    }
    if data.get('handoff_type') == 'neko-to-biomass':
        # Curation-bearing ODE graphs (v2.0) use the same backend contract package.
        from mcp_biomodelling_servers.ode_handoff import NeKoToBioMASSHandoffManifest
        contracts['neko-to-biomass'] = NeKoToBioMASSHandoffManifest
    contract = contracts.get(data.get('handoff_type'))
    if contract is None:
        raise ValueError('unsupported Boolean handoff type')
    try:
        return contract.model_validate(data)
    except ValueError:
        # Pydantic errors can include complete base64 snapshots. Keep those out
        # of operational error logs; the input manifest remains inspectable.
        raise ValueError('invalid v2 Boolean metadata or ancestry; inspect the manifest and verify backend v2 support') from None


def _pin(root):
    """The uvx requirement arguments of the plugin launch: the package and each dependency pin (as setup writes them)."""
    import tomllib
    manifest = tomllib.loads((root / 'setup/dependencies.toml').read_text())
    pins = sorted(manifest.get('dependency_pins', {}).items())
    return ['--from', f'{manifest["package"]}=={manifest["version"]}',
            *(argument for name, version in pins for argument in ('--with', f'{name}=={version}'))]


def _plugin_launch(root=ROOT):
    """Plugin-mode setup creates no modelling environment: reach the pinned package through its uvx.

    ``--offline`` keeps this to uv's cache, which setup and every specialist launch fill;
    nothing is downloaded or installed from here. None outside plugin mode.
    """
    path = root / '.setup/local.json'
    try:
        settings = json.loads(path.read_text()) if path.is_file() else {}
    except (OSError, ValueError):
        return None
    if not isinstance(settings, dict) or settings.get('environment_mode') != 'plugin':
        return None
    uvx = settings.get('uv_path')
    if not isinstance(uvx, str) or not Path(uvx).is_file():
        return None
    environment = os.environ.copy()
    # uvx delegates to the uv binary installed beside it
    environment['PATH'] = os.pathsep.join(filter(None, [str(Path(uvx).parent), environment.get('PATH')]))
    return ([uvx, '--offline', *_pin(root), 'python', '-I', '-B', str(Path(__file__).resolve())],
            environment)


def validate_metadata(data):
    """Use the current Python, the configured one or, in plugin mode, the cached plugin launch; never install a backend."""
    encoded = json.dumps(data).encode('utf-8')
    if len(encoded) > MAX_METADATA_BYTES:
        raise ValueError('Boolean handoff metadata exceeds the 24 MiB limit')
    try:
        _validate(data)
        return
    except ImportError:
        # Claude hooks commonly start under system Python. Reuse the existing
        # workstation interpreter selection without starting the dispatcher.
        from scripts.codex.dispatcher.launch import launch_configuration
        python, environment = launch_configuration(ROOT)
    command, plugin, timeout = [python, str(Path(__file__).resolve())], None, 20
    if python == sys.executable:
        # Nothing is configured: this is the interpreter that has just failed the import.
        plugin = _plugin_launch(ROOT)
        if plugin:
            (command, environment), timeout = plugin, 60
    try:
        result = subprocess.run(command, input=encoded, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                env=environment, cwd=ROOT, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ValueError('v2 contract validation could not run in the configured modelling Python'
                         + (' (the plugin uvx launch)' if plugin else '')) from error
    if result.returncode == 0 and result.stdout == b'validated\n':
        return
    if result.stdout == b'invalid\n':
        raise ValueError('v2 contract validation failed: the manifest is not a valid v2 handoff for the backend '
                         'contract package; inspect the manifest')
    pin = _pin(ROOT)
    remedy = (f'run `uvx {" ".join(pin)} python -c pass` once so uv caches it, or ' if plugin else '')
    raise ValueError(f'v2 contract validation failed: no Python with the backend contract package ({pin[1]}) answered; '
                     f'{remedy}set python_executable in .setup/dispatcher.local.json to a Python that has it')


def main():
    try:
        raw = sys.stdin.buffer.read(MAX_METADATA_BYTES + 1)
        if len(raw) > MAX_METADATA_BYTES:
            raise ValueError('Boolean handoff metadata exceeds the size limit')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('Boolean handoff metadata must be an object')
        _validate(data)
    except ImportError:
        # The parent tells a missing or old contract package from a refused manifest by this word.
        print('unavailable')
        print('Boolean v2 metadata validation failed; the contract package is missing or too old.', file=sys.stderr)
        return 3
    except (ValueError, TypeError, KeyError):
        print('invalid')
        print('Boolean v2 metadata validation failed; check the manifest.', file=sys.stderr)
        return 2
    print('validated')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
