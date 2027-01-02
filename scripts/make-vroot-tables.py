#!/usr/bin/env python3
"""Compute the userdata .vroot hash tables from the IPSW windows and verify them against the signed policies.

Run from the UniXNU checkout (the workflow's `userdata` step):
    python3 ../device/scripts/make-vroot-tables.py --device ../device --os macos-27

For each window of [userdata] windows the script extracts/decrypts the IPSW disk image through unixnu's
Ipsw API, computes the per-4096-byte SHA-256 table (hashes.bin), and checks it against the header-only
signed policy shipped in scripts/policies/<os_profile>/<window>/manifest.header.bin:
  - header magic/version/geometry, image_bytes and block count,
  - volume UUID and image SHA-256 against the header, verification.json and the profile [root] pins,
  - RSA-3072 PKCS#1 v1.5 SHA-256 signature of the 160-byte header with trusted-key.bin,
  - SHA-256 of hashes.bin against the header's hash_table_sha256 (offset 88).
Only then are the tables written to tree/build/verified-root-<window>/hashes.bin.
"""
import argparse
import hashlib
import json
import struct
import subprocess
import sys
import uuid
from pathlib import Path

DIGEST_INFO = bytes.fromhex('3031300d060960864801650304020105000420')


def verify_signature(header: bytes, key: bytes, name: str) -> None:
    if len(key) != 395 or key[:8] != b'VROOTKEY' or key[392:] != b'\x01\x00\x01':
        raise SystemExit(f'{name}: trusted-key.bin is not a 3072-bit RSA anchor')
    modulus = int.from_bytes(key[8:392], 'big')
    signature = int.from_bytes(header[160:544], 'big')
    encoded = DIGEST_INFO + hashlib.sha256(header[:160]).digest()
    expected = b'\x00\x01' + b'\xff' * (384 - len(encoded) - 3) + b'\x00' + encoded
    if pow(signature, 65537, modulus).to_bytes(384, 'big') != expected:
        raise SystemExit(f'{name}: header signature does not authenticate with trusted-key.bin')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', type=Path, default=Path('../device'))
    parser.add_argument('--os', default='macos-27')
    parser.add_argument('--unixnu', type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.unixnu.resolve()
    device = args.device.resolve()
    sys.path.insert(0, str(root / 'scripts'))
    from unixnu.cli import parser as cli_parser
    from unixnu.config import Context
    from unixnu.ipsw import Ipsw
    from unixnu.userdata import disk_blocks, image_size

    ctx = Context(cli_parser().parse_args(['build', 'userdata', '-D', str(device), '--os', args.os]))
    source = Ipsw(ctx)
    profile = ctx.board['board']['os_profile']
    policies = device / 'scripts/policies' / profile
    objects = []
    for window in ctx.board['userdata']['windows']:
        name, component = window['name'], window['component']
        header = (policies / name / 'manifest.header.bin').read_bytes()
        record = json.loads((policies / name / 'verification.json').read_text())
        key = (policies / name / 'trusted-key.bin').read_bytes()
        magic, version, header_bytes, block_bytes, reserved = struct.unpack_from('<8s4I', header, 0)
        image_bytes, count = struct.unpack_from('<QQ', header, 24)
        volume_uuid = uuid.UUID(bytes=header[40:56])
        image_sha, table_sha, key_sha = header[56:88], header[88:120], header[120:152]
        if (magic != b'VROOT01\0' or version != 1 or header_bytes != 160 or block_bytes != 4096 or
                reserved != 0 or len(header) != 544):
            raise SystemExit(f'{name}: not a 544-byte VROOT01 header-only policy')
        prefix = name.lower()
        if (image_bytes != record['image_bytes'] or count != record['blocks_verified'] or
                count != (image_bytes + 4095) // 4096):
            raise SystemExit(f'{name}: header geometry differs from verification.json')
        if image_sha.hex() != record['image_sha256'] or image_sha.hex() != ctx.board['root'][prefix + '_image_sha256']:
            raise SystemExit(f'{name}: image SHA-256 differs from the profile pin')
        if (str(volume_uuid).upper() != record['volume_uuid'].upper() or
                str(volume_uuid).upper() != ctx.board['root'][prefix + '_volume_uuid'].upper()):
            raise SystemExit(f'{name}: volume UUID differs from the profile pin')
        if key_sha.hex() != record['trusted_key_sha256'] or hashlib.sha256(key).hexdigest() != key_sha.hex():
            raise SystemExit(f'{name}: trusted key differs from the signed policy')
        verify_signature(header, key, name)
        dmg = source.disk_image(component)
        size = image_size(dmg)
        if size != image_bytes:
            raise SystemExit(f'{name}: extracted image is {size} bytes, the signed policy says {image_bytes}')
        out = ctx.tree / 'build' / f'verified-root-{name}' / 'hashes.bin'
        out.parent.mkdir(parents=True, exist_ok=True)
        image_digest, table_digest = hashlib.sha256(), hashlib.sha256()
        blocks, carry = 0, b''
        with out.open('wb') as handle:
            for data in disk_blocks(dmg, size):
                data = carry + data
                whole = len(data) - len(data) % 4096
                for at in range(0, whole, 4096):
                    block = data[at:at + 4096]
                    image_digest.update(block)
                    digest = hashlib.sha256(block).digest()
                    table_digest.update(digest)
                    handle.write(digest)
                    blocks += 1
                carry = data[whole:]
        if carry or blocks != count:
            raise SystemExit(f'{name}: hashed {blocks} blocks with {len(carry)} leftover bytes, expected {count}')
        if image_digest.hexdigest() != image_sha.hex():
            raise SystemExit(f'{name}: image SHA-256 {image_digest.hexdigest()} differs from the signed header')
        if table_digest.hexdigest() != table_sha.hex():
            raise SystemExit(f'{name}: hash table SHA-256 {table_digest.hexdigest()} differs from the signed header')
        print(f'{name}: {blocks} blocks, image {image_digest.hexdigest()}, '
              f'table {table_digest.hexdigest()} matches the signed policy -> {out}', flush=True)
        objects += ['--object', f'{name}.vroot={out}']
    subprocess.run([sys.executable, str(root / 'unixnu'), 'build', 'userdata', '--os', args.os,
                    '--device', str(device), *objects], check=True, cwd=str(root))
    return 0


if __name__ == '__main__':
    sys.exit(main())
