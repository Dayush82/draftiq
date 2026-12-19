"""Copy every hero portrait, arcanas and personas included, out of the installed game.

Only reads the game's files (pak01_dir.vpk), never changes them. Saves data/hero_portraits/<id>.png and
<id>_<variant>.png (e.g. 14_alt2.png = a Pudge arcana). Run it again after a patch adds heroes or skins.

Usage: python scripts/extract_hero_portraits.py [path to "dota 2 beta"]
"""

import json
import re
import struct
import sys
from pathlib import Path

import cv2
import numpy as np

GAME_DIRS = [
    Path.home() / ".var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/dota 2 beta",
    Path.home() / ".local/share/Steam/steamapps/common/dota 2 beta",
]
PORTRAIT_FILE = re.compile(r"(npc_dota_hero_.+?)(?:_((?:alt|persona)\d*|carnival))?_png\.vtex_c")
OUT_DIR = Path("data/hero_portraits")
DXT5, PNG, BGRA = 2, 16, 28  # Valve's numbers for the image formats used here


def read_portrait_files(pak: Path) -> dict[str, bytes]:
    """Every file in the pak's panorama/images/heroes folder, as {file name: contents}."""
    raw = pak.read_bytes()
    _, version, tree_size = struct.unpack_from("<III", raw)
    tree_start = 28 if version == 2 else 12
    pos = tree_start

    def text() -> str:
        nonlocal pos
        end = raw.index(b"\0", pos)
        value = raw[pos:end].decode("utf-8", "replace")
        pos = end + 1
        return value

    files = {}
    while extension := text():
        while folder := text():
            while name := text():
                _, preload, archive, offset, size, _ = struct.unpack_from("<IHHIIH", raw, pos)
                start = pos + 18
                pos = start + preload
                if folder != "panorama/images/heroes":
                    continue
                if archive == 0x7FFF:  # stored in this file, after the tree
                    body = raw[tree_start + tree_size + offset:][:size]
                else:
                    with open(pak.with_name(f"pak01_{archive:03d}.vpk"), "rb") as f:
                        f.seek(offset)
                        body = f.read(size)
                files[f"{name}.{extension}"] = raw[start:pos] + body
    return files


def decode_dxt5(data: bytes, width: int, height: int) -> np.ndarray:
    """Unpack DXT5 (4x4 pixel blocks) to RGBA."""
    image = np.zeros((height, width, 4))
    for n in range(width // 4 * (height // 4)):
        block = data[n * 16:n * 16 + 16]
        a0, a1 = block[0], block[1]
        if a0 > a1:
            alphas = [a0, a1] + [((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)]
        else:
            alphas = [a0, a1] + [((5 - i) * a0 + i * a1) // 5 for i in range(1, 5)] + [0, 255]
        c0, c1 = (
            np.array([(c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31])
            for c in struct.unpack_from("<HH", block, 8)
        )
        colors = [c0, c1, (2 * c0 + c1) / 3, (c0 + 2 * c1) / 3]
        alpha_bits = int.from_bytes(block[2:8], "little")
        color_bits = int.from_bytes(block[12:16], "little")
        left, top = n % (width // 4) * 4, n // (width // 4) * 4
        for i in range(16):
            image[top + i // 4, left + i % 4, :3] = colors[color_bits >> 2 * i & 3]
            image[top + i // 4, left + i % 4, 3] = alphas[alpha_bits >> 3 * i & 7]
    return image


def decode_portrait(data: bytes) -> np.ndarray:
    """Turn a .vtex_c file into a BGR image."""
    pixels_start, _, _, blocks_offset, block_count = struct.unpack_from("<IHHII", data)
    for i in range(block_count):
        entry = 8 + blocks_offset + 12 * i
        if data[entry:entry + 4] == b"DATA":
            info = entry + 4 + struct.unpack_from("<I", data, entry + 4)[0]
    width, height = struct.unpack_from("<HH", data, info + 20)
    image_format = data[info + 26]
    pixels = data[pixels_start:]

    if image_format == PNG:
        return cv2.imdecode(np.frombuffer(pixels, np.uint8), cv2.IMREAD_COLOR)
    if image_format == BGRA:
        return np.frombuffer(pixels, np.uint8).reshape(height, width, 4)[:, :, :3]
    if image_format == DXT5:  # colors are stored as YCoCg: brightness in alpha, color in red/green
        co, cg, scale, y = np.moveaxis(decode_dxt5(pixels, width, height), 2, 0)
        scale = scale // 8 + 1
        co, cg = (co - 128) / scale, (cg - 128) / scale
        return np.clip(np.stack([y - co - cg, y + cg, y + co - cg], axis=2), 0, 255).astype(np.uint8)
    raise ValueError(f"Unknown image format {image_format}")


def main() -> None:
    game_dirs = [Path(sys.argv[1])] if len(sys.argv) > 1 else GAME_DIRS
    paks = [path / "game/dota/pak01_dir.vpk" for path in game_dirs]
    pak = next((path for path in paks if path.exists()), None)
    if pak is None:
        sys.exit("Dota 2 not found. Pass the path to the 'dota 2 beta' folder.")

    heroes = json.loads(Path("data/opendota_heroes.json").read_text(encoding="utf-8"))
    hero_ids = {hero["name"]: hero["id"] for hero in heroes}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    saved = set()
    count = 0
    for file_name, data in read_portrait_files(pak).items():
        match = PORTRAIT_FILE.fullmatch(file_name)
        if match is None or match[1] not in hero_ids:
            continue
        hero_id, variant = hero_ids[match[1]], match[2]
        out_name = f"{hero_id}_{variant}.png" if variant else f"{hero_id}.png"
        cv2.imwrite(str(OUT_DIR / out_name), decode_portrait(data))
        saved.add(hero_id)
        count += 1

    print(f"saved {count} portraits for {len(saved)}/{len(heroes)} heroes to {OUT_DIR}")
    for hero in heroes:
        if hero["id"] not in saved:
            print(f"MISSING {hero['id']} {hero['localized_name']}")


if __name__ == "__main__":
    main()
