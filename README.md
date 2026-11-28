# <p align="center"><img src="/innodump.png" width="500"></p>
This is InnoDump, a cardridge dumping program for InnoTab/Storio devices.
This guide will refer to the InnoTab/Storio as just InnoTab.

> [!IMPORTANT]
> The `execute.ita` method below is made for InnoTab and does not work on the V.Reader/Original Storio.
> For homebrew V.Reader cartridges see [V.Reader (homebrew cartridges)](#vreader-homebrew-cartridges).

First a shoutout to the people at [SpiffyHacks](https://spiffyhacks.harmonypogo.com) for making the executable.ita file and everything cool for on InnoTab.

## Automatic Setup
_Coming Soon_

## Manual Setup
1. Required stuff
   - Hardware needed
     - InnoTab.
     - PC (any OS).
     - Micro SD card.
     - SD adapter if the PC doesnt have a reader.
   - Software needed
     - Latest version of InnoDump.
     - [DB Browser for SQLite](https://sqlitebrowser.org/dl/).
2. Prepairing SD card
   - Insert the SD card into your InnoTab and turn it on.
   - Wait for the InnoTab to scan for media files and after that turn it back off.
3. Getting Unit EID (only for S models with wifi).
   - Take your SD card out if your InnoTab and insert it into your PC.
   - Go into your file manager and open the LLN folder on the SD card.
   - Drop any MP3 file into the Music folder.
   - Redo part 2 and go to part 4.
4. Loading the software
   - Take your SD card out if your InnoTab and insert it into your PC.
   - extract the InnoDump zip file in the root of the SD card.
   - Go into your file manager and open the LLN folder on the SD card.
   - Open the .db file with innopad in the name with DB Browser.
   - Go to the `Browse Data` tab.
   - S Model only
      - Go to Table Music_info.
      - Copy the value in UnitEID
   - Go to the Table Games_info
   - Create a new record using the highlighted button
   </br><img src="/create_record.png" width="500"></br>
   - In the column `filename` put `/vp_mnt/sd/execute.ita`.
   - In `type` put `0`.
   - In `title` put some text like `InnoDump`
   - If you have a UnitEID put in that into the `UnitEID` column.
   - Save the file and exit DB Browser.
5. Taking a dump
   - Eject the SD card and put it back into your InnoTab.
   - Insert your game card turn the tablet on.
   - Head over to the Games menu.
   - If you did it correctly it show InnoDump so launch it.
   - Hopefully you will see some text displaying info and it would succeed in getting the files of the game.

<a id="vreader-homebrew-cartridges"></a>
## V.Reader (homebrew cartridges)
The V.Reader runs a different, older system (Linux 2.6.17, BusyBox 1.15) than the InnoTab, so `execute.ita` can't be used there.
The files in [`vreader/`](vreader) are based on VTech's GPL source release for the V.Reader.
They are meant for **cartridges you made yourself**, where you already know the 512-byte XOR key.
They don't recover keys and can't unpack VTech's retail cartridges.

> [!WARNING]
> Untested on real hardware. Paths come from the GPL release (`/etc/init.d/rcS`, `exec_script`, the system menu's mount helpers).

### Files
- `vreader/dump.sh` copies the cartridge packages (`/mnt/nand2-1/Books/*.bin`) byte-for-byte to `SD:/InnoDumps/vreader/`, along with a file listing.
- `vreader/vflip.py` is a PC tool (Python 3, no dependencies) that works with the `VTFlip` package format:
  ```
  python3 vflip.py info   Title_1.bin
  python3 vflip.py unpack Title_1.bin mykey.bin Title_1.img    # -> plain FAT16 image
  python3 vflip.py pack   Title_1.img mykey.bin Title_1.bin    # build a package from a FAT16 image
  ```
  The key can be a 512-byte binary file or 1024 hex characters.

### Package format
Taken from `applications/lmaid/header.h` and `transfer_xor()` in `linux-2.6.17.14/drivers/block/loop.c`:

| Offset | Size | Field |
|---|---|---|
| 0x00 | 6 | Signature `VTFlip` |
| 0x06 | 1 | Type: 0 = ROM cartridge, 1 = free download, 2 = purchased download |
| 0x07 | 6 | Model number |
| 0x0D | 4 | Header length (LE), which is also the offset of the FAT16 filesystem |

After the header, each 512-byte sector is XORed: `plain[i] = data[i] ^ key[i] ^ seed[i & 3]`.
Here `seed` is the little-endian 32-bit number of that sector counted from the start of the file (`file_offset / 512`).

Packages built by `vflip.py pack` leave the signature and key fields empty.
Stock firmware (`lmaid`) only mounts packages signed with VTech's keys, so the menu won't load them.

### Running dump.sh
On the V.Reader, `/etc/inittab` starts a root shell on the serial console (`::once:-/bin/sh`).
1. Copy `vreader/dump.sh` to `SD:/InnoDump/dump.sh`.
2. Insert the SD card and your cartridge, then boot to the menu.
3. From the serial console, run `sh /mnt/sd/InnoDump/dump.sh`.
4. Unpack the copied `.bin` on your PC with `vflip.py unpack` and your key.

The only way to change what runs at boot is the firmware-update SD card, which rewrites the device's internal memory (`nand1-1/exec_script`).
This repo doesn't do that because it can brick the device.
