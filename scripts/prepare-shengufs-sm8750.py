#!/usr/bin/env python3
"""Install the TB522FU SM8750 UFS driver over the resolved ShengUfs component checkout.

build-sheng-source-storage.py compiles drivers/ShengUfs/NativeUfs.cpp from the build
tree, which is the SM8550 ShengUfs component. This board ships its SM8750 variant
(GccUfs.h offsets, 1 MiB SMMU window, SMMU TLB sync) in the device repository's
drivers/ShengUfs and copies it into the tree before the component:ShengUfs archive step.
"""
import shutil
from pathlib import Path


def main():
    device = Path(__file__).resolve().parents[1]
    tree = Path.cwd()  # archive steps run with cwd = the build tree
    source = device / 'drivers' / 'ShengUfs'
    target = tree / 'drivers' / 'ShengUfs'
    if not (source / 'NativeUfs.cpp').is_file():
        raise SystemExit(f'{source}/NativeUfs.cpp missing')
    target.mkdir(parents=True, exist_ok=True)
    copied = 0
    for path in sorted(source.iterdir()):
        if path.is_file():
            shutil.copyfile(path, target / path.name)
            copied += 1
    print(f'prepare-shengufs-sm8750: {copied} files -> {target}')


if __name__ == '__main__':
    main()
