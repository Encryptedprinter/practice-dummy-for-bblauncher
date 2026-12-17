# Practice Dummy for BBLauncher

A Huntsman in Bloodborne's Hunter's Dream who lets you hit him. For [BBLauncher](https://github.com/rainmakerv3/BB_Launcher) by rainmakerv3 (shadPS4), switched on and off in its Mod Manager.

**[Download the zip](https://github.com/Encryptedprinter/practice-dummy-for-bblauncher/releases/download/v1.1/Practice-Dummy-for-BBLauncher-v1.1.zip)**

- 999,999 HP, no echoes, no drops
- Never attacks, never walks off, never flinches
- Can always be parried, to practise gunshots and visceral attacks
- Silent, and every other Huntsman in the game is unchanged

## Install

1. Unpack the zip.
2. Close the game, if it is open.
3. Run `Make Practice Dummy.cmd`. It looks for BBLauncher by itself and shows you what it found: press Enter. If it finds nothing, or the wrong one, copy and paste the folder's address, or drag and drop the folder onto the window.
4. In BBLauncher, open **Mod Manager**, click **Practice Dummy**, press **Activate Mod**, then launch the game and play offline.

He stands in the ring of white flowers. To remove him, close the game and deactivate him there.

## Does the game crash when something gets hit?

That is a known problem of shadPS4 with Intel processors from the 12th generation on, also without any mod. In BBLauncher, open **shadPS4 Settings** and tick **Enable Red Zone Cpu Patches**.

## Please share this link, not the finished folder

This download has no game files in it. The tool makes the dummy on your PC, from your own Bloodborne 1.09, so the finished `Mods\Practice Dummy` folder does contain game data.

## Good to know

- It looks at folder names on your drives to find BBLauncher and your game, for about 20 seconds each. Nothing is opened, kept or sent.
- You need the game unpacked (a folder, not a `.zar` file), with the 1.09 update.
- Offline only: deactivate him for online play.
- Another mod for game parameters or for the Dream can clash with him. The tool tells you which one.
- Windows may say "Windows protected your PC": "More info", "Run anyway". Everything that does the work is plain text you can read first. `files\python` is the official Python 3.12.10 from python.org, so nothing gets installed.
- Your game files, BBLauncher and shadPS4 are not changed, and nothing is downloaded or sent.

Other launchers: [bbport](https://github.com/Encryptedprinter/bbport-practice-dummy), [Lantern Engine](https://github.com/Encryptedprinter/practice-dummy-for-lantern-engine), [Bloodborne PC Vulkan](https://github.com/Encryptedprinter/practice-dummy-for-bloodborne-pc-vulkan).

## How it was made

Idea, design and play-testing: Carver, on BBLauncher 16.13 with shadPS4 0.21.0. The code and this page were written by an AI (Claude, by Anthropic) at Carver's direction. The file-format code in `quit_menu.py` comes from [bbport](https://github.com/Supermedo/bloodborne_pc).

Not an official release of BBLauncher, and not affiliated with it, shadPS4, FromSoftware or Sony. Licence: GPL-2.0-or-later (Python: its own licence, in `files\python`).
