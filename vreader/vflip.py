#!/usr/bin/env python3
"""
vflip.py - pack / unpack V.Reader "VTFlip" cartridge images with a key you supply.

Intended for homebrew cartridges where you chose the 512-byte XOR key yourself.
It does NOT recover or guess keys.

Format (from VTech's GPL release: applications/lmaid/header.h and the modified
transfer_xor() in linux-2.6.17.14/drivers/block/loop.c):

  0x000  "VTFlip"            signature (6 bytes)
  0x006  type                0 = ROM cartridge, 1 = free download, 2 = purchased
  0x007  model number        6 bytes
  0x00D  header length       uint32 LE  -> offset of the FAT16 filesystem
  ...    (rest of header)
  [header length ...]        FAT16 image, XOR-scrambled per 512-byte sector:

      plain[i] = data[i] ^ key[i] ^ seed[i & 3]

  where seed is the little-endian uint32 of the sector's absolute position in
  the file (file_offset // 512) and key is the 512-byte table.

Usage:
  vflip.py info   IMAGE.bin
  vflip.py unpack IMAGE.bin KEY OUT.img      # KEY = 512-byte binary file or 1024 hex chars
  vflip.py pack   FAT16.img KEY OUT.bin [--type 0] [--header-len 1024]

Unpacked .img files are plain FAT16 and can be opened with 7-Zip, mounted
with `mount -o loop`, or read with mtools.
"""
import argparse
import os
import struct
import sys

SECTOR = 512
SIGNATURE = b"VTFlip"


def load_key(arg):
    if os.path.isfile(arg):
        with open(arg, "rb") as f:
            raw = f.read()
        try:
            txt = raw.decode("ascii").strip()
            if len(txt) == SECTOR * 2:
                raw = bytes.fromhex(txt)
        except (UnicodeDecodeError, ValueError):
            pass
    else:
        raw = bytes.fromhex(arg.strip())
    if len(raw) != SECTOR:
        sys.exit("error: key must be exactly 512 bytes (or 1024 hex characters), got %d" % len(raw))
    return raw


def read_header(data):
    if data[:6] != SIGNATURE:
        sys.exit("error: not a VTFlip image (bad signature %r)" % data[:6])
    hdr_len = struct.unpack_from("<I", data, 13)[0]
    if hdr_len % SECTOR:
        sys.exit("error: header length %d is not sector aligned" % hdr_len)
    return data[6], data[7:13], hdr_len


def xor_sectors(buf, start_offset, key):
    """XOR buf (which begins at absolute file offset start_offset) in place."""
    for pos in range(0, len(buf), SECTOR):
        seed = struct.pack("<I", ((start_offset + pos) // SECTOR) & 0xFFFFFFFF)
        mask = bytes(key[i] ^ seed[i & 3] for i in range(SECTOR))
        n = min(SECTOR, len(buf) - pos)
        chunk = int.from_bytes(buf[pos:pos + n], "little") ^ int.from_bytes(mask[:n], "little")
        buf[pos:pos + n] = chunk.to_bytes(n, "little")
    return buf


def cmd_info(a):
    with open(a.image, "rb") as f:
        data = f.read(64)
    t, model, hdr_len = read_header(data)
    size = os.path.getsize(a.image)
    print("type        : %d (%s)" % (t, {0: "ROM cartridge", 1: "free download", 2: "purchased download"}.get(t, "unknown")))
    print("model       : %s" % model.hex())
    print("fs offset   : %d" % hdr_len)
    print("fs size     : %d bytes" % (size - hdr_len))


def cmd_unpack(a):
    key = load_key(a.key)
    with open(a.image, "rb") as f:
        data = f.read()
    _, _, hdr_len = read_header(data)
    out = xor_sectors(bytearray(data[hdr_len:]), hdr_len, key)
    if out[510:512] != b"\x55\xaa":
        print("warning: no FAT boot signature after decoding - wrong key?", file=sys.stderr)
    with open(a.out, "wb") as f:
        f.write(out)
    print("wrote %s (%d bytes)" % (a.out, len(out)))


def cmd_pack(a):
    key = load_key(a.key)
    if a.header_len % SECTOR or a.header_len < 64:
        sys.exit("error: --header-len must be a multiple of 512")
    with open(a.fs_image, "rb") as f:
        fs = bytearray(f.read())
    if len(fs) % SECTOR:
        fs += b"\x00" * (SECTOR - len(fs) % SECTOR)
    hdr = bytearray(a.header_len)
    hdr[0:6] = SIGNATURE
    hdr[6] = a.type
    struct.pack_into("<I", hdr, 13, a.header_len)
    body = xor_sectors(fs, a.header_len, key)
    with open(a.out, "wb") as f:
        f.write(hdr)
        f.write(body)
    print("wrote %s (%d bytes)" % (a.out, len(hdr) + len(body)))
    print("note: signature / key fields are left empty; stock firmware (lmaid) will not mount this.")


def main():
    p = argparse.ArgumentParser(description="Pack/unpack homebrew V.Reader VTFlip images with a known key.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("info"); s.add_argument("image"); s.set_defaults(fn=cmd_info)
    s = sub.add_parser("unpack"); s.add_argument("image"); s.add_argument("key"); s.add_argument("out"); s.set_defaults(fn=cmd_unpack)
    s = sub.add_parser("pack"); s.add_argument("fs_image"); s.add_argument("key"); s.add_argument("out")
    s.add_argument("--type", type=int, default=0); s.add_argument("--header-len", type=int, default=1024)
    s.set_defaults(fn=cmd_pack)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
