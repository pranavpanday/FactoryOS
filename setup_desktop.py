"""One-time Windows setup: private Python environment, dependencies, and FactoryOS shortcuts.

Run through "Install FactoryOS.cmd". Use --remove to delete the shortcuts (see "Uninstall FactoryOS.cmd").
"""
import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
VENV = BASE / '.venv'
NAME = 'FactoryOS'


def fail(msg):
    print('\nERROR: ' + msg)
    sys.exit(1)


def powershell(script, env):
    r = subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', script], env=env)
    return r.returncode == 0


SHORTCUT_PS = r"""$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
$places = @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))
foreach ($dir in $places) {
  if (-not $dir) { continue }
  $linkPath = Join-Path $dir ($env:FOS_NAME + '.lnk')
  if ($env:FOS_REMOVE -eq '1') {
    if (Test-Path -LiteralPath $linkPath) { Remove-Item -LiteralPath $linkPath; Write-Host "Removed $linkPath" }
    continue
  }
  $link = $shell.CreateShortcut($linkPath)
  $link.TargetPath = $env:FOS_TARGET
  $link.Arguments = $env:FOS_ARGS
  $link.WorkingDirectory = $env:FOS_DIR
  $link.IconLocation = $env:FOS_ICON + ',0'
  $link.Description = 'FactoryOS - CNC quoting and job tracking'
  $link.Save()
  Write-Host "Created $linkPath"
}
"""


def shortcuts(remove=False):
    env = os.environ.copy()
    # Paths travel as environment variables so special characters are never parsed by PowerShell.
    env.update(FOS_NAME=NAME, FOS_REMOVE='1' if remove else '0', FOS_TARGET=str(VENV / 'Scripts' / 'pythonw.exe'),
               FOS_ARGS='"' + str(BASE / 'FactoryOS.pyw') + '"', FOS_DIR=str(BASE), FOS_ICON=str(BASE / 'FactoryOS.ico'))
    return powershell(SHORTCUT_PS, env)


def main():
    if os.name != 'nt':
        fail('Run this setup on Windows.')
    if '--remove' in sys.argv:
        shortcuts(remove=True)
        print('\nShortcuts removed. To remove FactoryOS completely, delete this folder (back up the "data" folder first if you want to keep your records).')
        return
    if sys.version_info < (3, 10):
        fail(f'FactoryOS needs Python 3.10 or newer (found {sys.version.split()[0]}). Install it from https://www.python.org/downloads/')
    if 'program files' in str(BASE).lower():
        fail('Extract FactoryOS to a folder you can write to, such as C:\\FactoryOS, not Program Files.')

    print(f'Setting up FactoryOS in {BASE}\n')
    py = VENV / 'Scripts' / 'python.exe'
    if not py.is_file():
        print('[1/4] Creating a private Python environment...')
        if subprocess.run([sys.executable, '-m', 'venv', str(VENV)]).returncode or not py.is_file():
            fail('Could not create the Python environment (.venv).')
    else:
        print('[1/4] Python environment already exists.')

    print('[2/4] Installing FactoryOS components (needs internet the first time)...')
    if subprocess.run([str(py), '-m', 'pip', 'install', '--disable-pip-version-check', '-q', '-r', str(BASE / 'requirements.txt')]).returncode:
        fail('Installing components failed. Check the internet connection and run the installer again.')

    print('[3/4] Optional: built-in CAD builder for Drawing to CAD (about 150 MB).')
    print('      Not needed if you will use FreeCAD, or if you only use quoting.')
    answer = input('      Install it? [Y/n] ').strip().lower()
    if answer in ('', 'y', 'yes'):
        if subprocess.run([str(py), '-m', 'pip', 'install', '--disable-pip-version-check', '-q', 'cadquery-ocp']).returncode:
            print('      Could not install the built-in CAD builder. FactoryOS still works; set a FreeCAD path in Drawing to CAD instead.')
    else:
        print('      Skipped.')

    print('[4/4] Creating the FactoryOS desktop and Start menu shortcuts...')
    if not (VENV / 'Scripts' / 'pythonw.exe').is_file():
        fail('pythonw.exe is missing from the Python environment. Reinstall Python from python.org and run the installer again.')
    if not shortcuts():
        fail('Creating the shortcuts failed.')
    print('\nDone. Double-click FactoryOS on your desktop to start.')
    print('Keep this folder where it is; if you move it, run the installer again.')


if __name__ == '__main__':
    main()
