#!/bin/sh
# InnoDump for V.Reader - raw cartridge backup.
#
# Copies the cartridge package files (/mnt/nand2-1/Books/*.bin) byte-for-byte
# to the SD card. Nothing is decrypted on the device; use vflip.py on a PC
# with your own key to unpack homebrew images.
#
# Paths are from VTech's V.Reader GPL release (initramfs rcS, exec_script and
# the system menu's mount helpers):
#   /mnt/nand2-1  cartridge NAND
#   /mnt/sd       SD card (driver loaded by exec_script, mounted by hotplugManager)
#
# Run from a root shell on the device, e.g. the serial console that
# /etc/inittab starts (::once:-/bin/sh):
#   sh /mnt/sd/InnoDump/dump.sh

CART=/mnt/nand2-1
SD=/mnt/sd
OUT="$SD/InnoDumps/vreader"

say() { echo "[InnoDump] $*"; }

if ! grep -q " $SD " /proc/mounts; then
    say "Error: SD card is not mounted at $SD"
    exit 1
fi

if [ ! -d "$CART/Books" ]; then
    say "Error: no cartridge found at $CART/Books"
    say "Insert the cartridge and wait for the menu to detect it, then retry."
    exit 1
fi

mkdir -p "$OUT"

count=0
for f in "$CART"/Books/*.bin "$CART"/Books/*.BIN; do
    [ -f "$f" ] || continue
    name=$(basename "$f")
    say "Copying $name ..."
    if ! cp "$f" "$OUT/$name"; then
        say "Error: copy of $name failed"
        exit 1
    fi
    count=$((count + 1))
done

if [ "$count" -eq 0 ]; then
    say "Error: no .bin packages in $CART/Books"
    exit 1
fi

# Keep a listing of the whole cartridge for reference.
ls -lR "$CART" > "$OUT/listing.txt" 2>&1

sync
say "Done: $count file(s) copied to $OUT"
