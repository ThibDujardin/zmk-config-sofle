#!/usr/bin/env python3
"""Rebuild the current case in case/sources/.build and run its geometry checks."""

import os
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parent
BUILD = ROOT / '.build'
STEPS = (
    'build-slider.py',
    'build-bottom.py',
    'build-usb-corner.py',
    'build-insert-practice.py',
    '_verification.py',
)


def find_freecad():
    override = os.environ.get('FREECADCMD')
    if override:
        executable = shutil.which(override)
        if executable:
            return Path(executable).resolve()
        raise SystemExit('FREECADCMD must point to an executable.')
    for candidate in (
        'freecadcmd', 'FreeCADCmd', 'freecad.cmd',
        '/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd',
    ):
        executable = shutil.which(candidate)
        if executable:
            return Path(executable).resolve()
    raise SystemExit('Set FREECADCMD to the path to your FreeCAD console executable.')


def main():
    executable = find_freecad()
    BUILD.mkdir(exist_ok=True)
    shutil.copytree(ROOT / 'inputs', BUILD / 'inputs', dirs_exist_ok=True)
    for name in STEPS:
        script = BUILD / name
        shutil.copyfile(ROOT / name, script)
        log = script.with_suffix('.log')
        print(f'Running {name}', flush=True)
        with log.open('w', encoding='utf-8') as output:
            process = subprocess.run(
                [str(executable), str(script)], cwd=BUILD, stdin=subprocess.DEVNULL,
                stdout=output, stderr=subprocess.STDOUT, check=False,
            )
        text = log.read_text(encoding='utf-8', errors='replace')
        results = [line.split()[1] for line in text.splitlines() if line.startswith('RESULT ')]
        expected = 'OK' if name == '_verification.py' else 'GEOMETRY_PASS_PHYSICAL_TRIAL_REQUIRED'
        if process.returncode or not results or any(result != expected for result in results):
            raise SystemExit(f'{name} failed; see {log.relative_to(ROOT)}')
        print(f'{name}: {expected}', flush=True)
    print('Geometry checks passed. Physical trials are still required.')


if __name__ == '__main__':
    main()
