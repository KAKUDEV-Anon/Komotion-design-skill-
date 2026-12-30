#!/usr/bin/env python3
"""Fetch the kaku SFX pack (16 sounds, all CC0) into a project folder.

    python3 sfx_fetch.py --out ./sfx

Skips files that already exist. Prints a manifest at the end.
Source: Openverse (api.openverse.org) -> Freesound previews. Licence: CC0 1.0 (public domain,
no attribution required). Trimmed to <= 3 s, normalised to -16 LUFS, 192 kbps MP3.
"""
import argparse
import json
import os
import subprocess
import sys

PACK = [
    ("whoosh-deep",     "https://cdn.freesound.org/previews/351/351256_2247456-hq.mp3", "Deep Whoosh #1",              "Kinoton",        "https://freesound.org/people/Kinoton/sounds/351256"),
    ("whoosh-air",      "https://cdn.freesound.org/previews/60/60026_71257-hq.mp3",     "Swosh swoosh whoosh air",     "qubodup",        "https://freesound.org/people/qubodup/sounds/60026"),
    ("pop-blip",        "https://cdn.freesound.org/previews/401/401542_2331641-hq.mp3", "Pop Sound",                   "ConarB13",       "https://freesound.org/people/ConarB13/sounds/401542"),
    ("pop-bubble",      "https://cdn.freesound.org/previews/253/253956_1196472-hq.mp3", "Bubble Pop",                  "Mafon2",         "https://freesound.org/people/Mafon2/sounds/253956"),
    ("pop-tight",       "https://cdn.freesound.org/previews/254/254892_1385065-hq.mp3", "bubble pop out",              "tsidilin",       "https://freesound.org/people/tsidilin/sounds/254892"),
    ("pop-soft",        "https://cdn.freesound.org/previews/174/174695_1850811-hq.mp3", "Sci-Fi Bubble Pop",           "paespedro",      "https://freesound.org/people/paespedro/sounds/174695"),
    ("click-ui",        "https://cdn.freesound.org/previews/488/488534_5382295-hq.mp3", "UI click",                    "Ranner",         "https://freesound.org/people/Ranner/sounds/488534"),
    ("click-button",    "https://cdn.freesound.org/previews/253/253168_4404552-hq.mp3", "SFX UI Button Click",         "suntemple",      "https://freesound.org/people/suntemple/sounds/253168"),
    ("notify-chime",    "https://cdn.freesound.org/previews/235/235911_2391840-hq.mp3", "Notification Sound",          "yfjesse",        "https://freesound.org/people/yfjesse/sounds/235911"),
    ("notify-bell",     "https://cdn.freesound.org/previews/380/380482_6512973-hq.mp3", "Chime Notification",          "Jofae",          "https://freesound.org/people/Jofae/sounds/380482"),
    ("impact-hit",      "https://cdn.freesound.org/previews/172/172779_2430808-hq.mp3", "Impact",                      "chriskalos",     "https://freesound.org/people/chriskalos/sounds/172779"),
    ("impact-boom",     "https://cdn.freesound.org/previews/535/535592_9015615-hq.mp3", "BOOM IMPACT 2",               "XHALE303",       "https://freesound.org/people/XHALE303/sounds/535592"),
    ("riser-sweep",     "https://cdn.freesound.org/previews/244/244249_3986112-hq.mp3", "impact riser 01",             "soramoosic",     "https://freesound.org/people/soramoosic/sounds/244249"),
    ("riser-dark",      "https://cdn.freesound.org/previews/396/396160_4882128-hq.mp3", "Scary Hits & Risers 002",     "Xinematix",      "https://freesound.org/people/Xinematix/sounds/396160"),
    ("glitch-digital",  "https://cdn.freesound.org/previews/458/458065_1316332-hq.mp3", "Digital Glitch v1",           "tadaizm",        "https://freesound.org/people/tadaizm/sounds/458065"),
    ("glitch-static",   "https://cdn.freesound.org/previews/458/458064_1316332-hq.mp3", "Digital Glitch v2",           "tadaizm",        "https://freesound.org/people/tadaizm/sounds/458064"),
]


def main():
    ap = argparse.ArgumentParser(description="Fetch the kaku SFX pack (14 sounds, CC0)")
    ap.add_argument("--out", default="./sfx", help="destination folder")
    ap.add_argument("--force", action="store_true", help="re-download files that exist")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    manifest = []
    for name, url, title, creator, page in PACK:
        dst = os.path.join(a.out, name + ".mp3")
        if os.path.exists(dst) and not a.force:
            print(f"skip  {name}.mp3 (exists)")
        else:
            r = subprocess.run(["curl", "-sL", "--max-time", "60", "-o", dst, "-w", "%{http_code}", url],
                               capture_output=True, text=True)
            if r.stdout.strip() != "200" or os.path.getsize(dst) < 1000:
                print(f"FAIL  {name}.mp3  (HTTP {r.stdout.strip()})")
                continue
            print(f"ok    {name}.mp3  {os.path.getsize(dst) // 1024} KB")
        manifest.append({"file": name + ".mp3", "title": title, "creator": creator,
                         "licence": "CC0 1.0", "source": page, "url": url})

    with open(os.path.join(a.out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print(f"\n{len(manifest)} sounds in {a.out} · manifest.json written · CC0 1.0")


if __name__ == "__main__":
    main()
