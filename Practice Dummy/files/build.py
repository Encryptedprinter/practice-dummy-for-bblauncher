# SPDX-License-Identifier: GPL-2.0-or-later
"""Practice Dummy for BBLauncher: makes the mod folder from the player's OWN game files.

Reads five files of the game, writes <BBLauncher>\\BBLauncher\\Mods\\Practice Dummy, changes nothing else: not the game, not
BBLauncher, not shadPS4. Nothing is downloaded or sent. The finished mod folder holds game data: it is for this PC only."""
import os
import shutil
import sys
import tempfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'scripts'))
sys.dont_write_bytecode = True
NAME = 'Practice Dummy'
PROGRAM = os.environ.get('PD_PROGRAM', 'BB_Launcher.exe')        # PD_PROGRAM: for the tests
ACTIVE = 'Mods-Active (DO NOT DELETE)'
NOTE = 'DO NOT SHARE this folder.txt'
NOTE_TEXT = ('This folder was made on this PC from your own copy of Bloodborne, so it contains game data.\r\n'
             'Please do not upload it or send it to anyone. Share the download link of the mod instead:\r\n'
             'everyone makes their own folder from their own game.\r\n\r\n'
             'To remove the Practice Dummy, deactivate him in BBLauncher\'s Mod Manager and delete this folder.\r\n')
SHARED = ('dvdroot_ps4/param/gameparam/gameparam.parambnd.dcx', 'dvdroot_ps4/map/mapstudio/m21_00_00_00.msb.dcx',
          'dvdroot_ps4/event/m21_00_00_00.emevd.dcx')
OWN = ('dvdroot_ps4/chr/c2633.anibnd.dcx', 'dvdroot_ps4/action/script/c2633.hks')
NEEDED = SHARED + ('dvdroot_ps4/chr/c2630.anibnd.dcx', 'dvdroot_ps4/action/script/c2630.hks')
QUIET = os.environ.get('PD_NOPAUSE') == '1'


class Stop(Exception):
    """A reason to stop, told to the player as it is."""


def ask(question):
    if QUIET:
        raise Stop('(test run) ' + question.splitlines()[0])
    print('\n' + question + '\nTo stop, close this window.')
    while True:
        answer = input('> ').strip().strip('"').strip()
        if answer:
            return Path(answer)


def is_launcher(folder):
    return (folder / 'BB_Launcher.exe').is_file() or (folder / 'BBLauncher' / 'LauncherSettings.toml').is_file()


def is_game(folder):
    return (folder / 'eboot.bin').is_file() and (folder / 'dvdroot_ps4').is_dir()


def near(path, test):
    """`path` itself, the folder of a dragged file, or one folder further in."""
    if path.is_file():
        path = path.parent
    if path.is_dir():
        for folder in [path] + sorted(p for p in path.iterdir() if p.is_dir()):
            try:
                if test(folder):
                    return folder
            except OSError:
                pass
    return None


def open_launcher():
    """The folder of a BBLauncher that is open right now. It runs as administrator, so Windows only tells where it is to a
    "limited information" question (that needs no administrator rights)."""
    try:
        import ctypes
        from ctypes import wintypes
        kernel, psapi = ctypes.WinDLL('kernel32'), ctypes.WinDLL('psapi')
        kernel.OpenProcess.restype = wintypes.HANDLE
        ids, size = (wintypes.DWORD * 8192)(), wintypes.DWORD()
        if not psapi.EnumProcesses(ids, ctypes.sizeof(ids), ctypes.byref(size)):
            return None
        for pid in ids[:size.value // 4]:
            handle = kernel.OpenProcess(0x1000, False, pid)      # PROCESS_QUERY_LIMITED_INFORMATION
            if not handle:
                continue
            name, length = ctypes.create_unicode_buffer(32768), wintypes.DWORD(32768)
            found = kernel.QueryFullProcessImageNameW(wintypes.HANDLE(handle), 0, name, ctypes.byref(length))
            kernel.CloseHandle(wintypes.HANDLE(handle))
            path = Path(name.value) if found else None
            if path and path.name.casefold() == PROGRAM.casefold():
                return path.parent
    except (ImportError, OSError, AttributeError):
        pass
    return None


def find_launcher():
    for folder in [HERE.parent, *list(HERE.parents)[1:6]]:
        if is_launcher(folder):
            return folder
    if len(sys.argv) > 1 and (hit := near(Path(sys.argv[1]), is_launcher)):
        return hit
    if folder := open_launcher():
        return folder
    while True:
        path = ask('Where is BBLauncher? Drag its folder (the one with "BB_Launcher.exe") onto this window and press Enter.\n'
                   'Or open BBLauncher, close this window and run this again: then it is found by itself.')
        if hit := near(path, is_launcher):
            return hit
        print(f'There is no BB_Launcher.exe in "{path}".')


def find_game(launcher):
    """The game folder chosen in BBLauncher (its settings file, read only)."""
    try:
        saved = tomllib.loads((launcher / 'BBLauncher' / 'LauncherSettings.toml').read_text(encoding='utf-8-sig'))['Launcher']['installPath']
        folder = Path(saved) if isinstance(saved, str) and saved.strip() else None
    except (OSError, ValueError, KeyError, TypeError):
        folder = None
    if folder and is_game(folder):
        return folder
    why = 'BBLauncher uses your game as one packed .zar file. The dummy needs the unpacked game folder.\n' if folder and folder.suffix.casefold() == '.zar' else ''
    while True:
        path = ask(why + 'Where is your game? Drag the Bloodborne folder (the one with eboot.bin) onto this window and press Enter.')
        if hit := near(path, is_game):
            return hit
        print(f'There is no eboot.bin with a dvdroot_ps4 folder in "{path}".')


def update_of(game):
    """A game update kept beside the game, as shadPS4 itself finds it: <game>-UPDATE, else <game>-patch."""
    for end in ('-UPDATE', '-patch'):
        folder = game.parent / (game.name + end)
        if folder.is_dir():
            return folder
    return None


def build(game, target):
    import practice_dummy
    with tempfile.TemporaryDirectory(prefix='practice-dummy-') as tmp:
        stage, out = Path(tmp) / 'game', Path(tmp) / NAME
        update = update_of(game)
        for name in NEEDED:
            source = next((root / name for root in (update, game) if root and (root / name).is_file()), None)
            if source is None:
                raise Stop(f'Your game folder has no {name}.\nThe dummy needs a complete, unpacked Bloodborne with the 1.09 update.')
            (stage / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, stage / name)
        if update:
            print(f'Game update found: {update.name}')
        sys.argv = ['practice_dummy.py', str(stage), '--out', str(out)]
        try:
            practice_dummy.main()
        except Exception as why:
            raise Stop(f'The dummy could not be made from your game files ({type(why).__name__}: {why}).\n'
                       'He needs unmodified Bloodborne 1.09 files. Is a mod copied into the game folder itself?') from why
        (out / NOTE).write_bytes(NOTE_TEXT.encode())
        if target.exists():
            # after "Deactivate", BBLauncher gives the folder back without its dvdroot_ps4 level
            known = {Path(NOTE)} | {Path(n) for n in SHARED + OWN} | {Path(n.removeprefix('dvdroot_ps4/')) for n in SHARED + OWN}
            extra = [p for p in target.rglob('*') if p.is_file() and p.relative_to(target) not in known]
            if extra:
                raise Stop(f'There is already a "{NAME}" folder with other files in it:\n{extra[0]}\nMove it away and run this again.')
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(out, target)


def clashes(data):
    """Other mods that bring one of the same game files."""
    out = []
    for place in (data / ACTIVE, data / 'Mods'):
        for folder in sorted(p for p in place.iterdir() if p.is_dir() and p.name != NAME) if place.is_dir() else ():
            if any((r / n.removeprefix('dvdroot_ps4/')).is_file() for r in (folder, folder / 'dvdroot_ps4') for n in SHARED):
                out.append(folder.name)
    return out


def main():
    launcher = find_launcher()
    print(f'BBLauncher: {launcher}')
    game = find_game(launcher)
    print(f'Game:       {game}')
    data = launcher / 'BBLauncher'
    if (data / ACTIVE / NAME).exists():
        raise Stop('The Practice Dummy is active right now. Close the game, deactivate him in BBLauncher\'s Mod Manager,\n'
                   'close the Mod Manager and run this again.')
    print('Making the dummy from your game files, this takes a few seconds...\n')
    build(game, data / 'Mods' / NAME)
    print('\nDONE. Now, with the game closed:\n\n'
          f'  In BBLauncher, open Mod Manager, click "{NAME}", press Activate Mod.\n\n'
          'Then launch the game and play offline. He stands in the Hunter\'s Dream, in the ring of white flowers.')
    if others := clashes(data):
        print('\nNOTE: these mods change the same game files: ' + ', '.join(others) +
              '\nDeactivate them while you use the dummy.')


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')
    try:
        main()
    except Stop as why:
        print(f'\nNOT DONE. {why}')
        sys.exit(1)
    except PermissionError as why:
        print(f'\nNOT DONE. Windows does not allow writing here: {why.filename}\nIs BBLauncher inside Program Files? Move it to a folder of your own, or close the program that uses the file.')
        sys.exit(1)
    except (EOFError, KeyboardInterrupt):
        sys.exit(1)
