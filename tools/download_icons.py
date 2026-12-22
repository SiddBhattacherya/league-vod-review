"""Download League's minimap objective icons from CommunityDragon into frontend/public/icons/.

They're Riot's art, so they're gitignored rather than committed: run this once after cloning.
"""
from pathlib import Path

import requests

BASE = "https://raw.communitydragon.org/latest/game/assets/ux/minimap/icons"
NAMES = ["dragon_infernal", "dragon_ocean", "dragon_mountain", "dragon_cloud", "dragon_hextech",
         "dragon_chemtech", "dragon_elder", "baron", "riftherald", "grub", "tower", "inhibitor"]
OUT = Path(__file__).resolve().parents[1] / "frontend" / "public" / "icons"

OUT.mkdir(parents=True, exist_ok=True)
for name in NAMES:
    r = requests.get(f"{BASE}/{name}.png", timeout=10)
    r.raise_for_status()
    (OUT / f"{name}.png").write_bytes(r.content)
print(f"{len(NAMES)} icons -> {OUT}")
