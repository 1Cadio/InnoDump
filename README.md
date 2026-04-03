# <p align="center"><img src="/innodump.png" width="500"></p>
This is InnoDump, a cardridge dumping program for InnoTab/Storio devices.
This guide will refer to the InnoTab/Storio as just InnoTab.

> [!IMPORTANT]
> This program is made for InnoTab and is not meant to be used with the V.Reader/Original Storio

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
