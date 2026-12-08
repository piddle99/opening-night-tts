"""Builds the Tabletop Simulator save for Opening Night.

python build.py                -> images load from this folder (works on this PC only)
python build.py <base-url>     -> images load from <base-url>/images/... (e.g. a GitHub raw URL)
"""
import json, random, re, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
IMG = ROOT / "images"
BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else ROOT.as_uri()
TITLE = "Opening Night - A Broadway Campaign"
PX = 70  # pixels per 5-ft square


def font(size, bold=False):
    return ImageFont.truetype(f"C:/Windows/Fonts/georgia{'b' if bold else ''}.ttf", size)


# --- maps: name -> (squares wide, squares tall, floor colour, rooms (x, y, w, h, label, colour)) ---
MAPS = {
    "The Rattlecask Cellar": (24, 18, "#3b3128", [
        (1, 1, 7, 6, "Stairs & Prop Storage", "#6b5a45"),
        (9, 1, 7, 6, "Costume Room", "#6a4b5e"),
        (17, 1, 6, 9, "Boiler Room", "#7a4a35"),
        (1, 8, 15, 9, "Rat Warren (old tunnel)", "#463c33"),
        (17, 11, 6, 6, "Collapsed Wall", "#3f362d")]),
    "Brasswing Spire Gala": (28, 20, "#2d2a3a", [
        (1, 1, 16, 12, "Glass Ballroom", "#8c7a52"),
        (18, 1, 9, 6, "Gallery", "#5e4f7a"),
        (18, 8, 9, 5, "Kitchen", "#5c5c5c"),
        (1, 14, 16, 5, "Balcony", "#3f5a6b"),
        (18, 14, 9, 5, "Service Stair", "#4a4a4a")]),
    "The Gilded Lantern": (26, 22, "#22201f", [
        (6, 1, 14, 7, "Stage", "#7a5230"),
        (6, 8, 14, 2, "Orchestra Pit", "#3a2f2a"),
        (4, 11, 18, 10, "House Seating", "#6b2a2a"),
        (1, 1, 4, 9, "Dressing Rooms", "#4f4a5e"),
        (21, 1, 4, 5, "Prop Loft", "#55483a"),
        (21, 6, 4, 4, "Playwright's Office", "#3d4f45")]),
    "Rooftops of Broadway": (30, 16, "#1b2230", [
        (1, 1, 9, 14, "Billboard Roof", "#5a5a66"),
        (11, 1, 9, 9, "Water Tower Roof", "#4d5560"),
        (11, 11, 9, 4, "Fire Escape Alley", "#2f2f35"),
        (21, 1, 8, 14, "Theater Roof", "#5f5868")]),
    "The Belvedere Theater": (30, 24, "#1f1a1a", [
        (8, 1, 14, 8, "Stage", "#7a5230"),
        (2, 1, 5, 8, "Wings (Left)", "#3e3a36"),
        (23, 1, 5, 8, "Wings (Right)", "#3e3a36"),
        (8, 9, 14, 2, "Orchestra Pit", "#3a2f2a"),
        (5, 12, 20, 7, "House Seating", "#7a2424"),
        (5, 20, 20, 3, "Lobby", "#8c7a52"),
        (2, 10, 2, 13, "Fly Gallery (above)", "#4a4a5a"),
        (26, 10, 3, 13, "Green Room", "#3d4f45")]),
}

SRD = "Stats from SRD 5.1. "
STATS = {
    "Giant Rat": "AC 12, HP 7, Spd 30. Bite +4, 1d4+2 piercing. Pack Tactics. CR 1/8",
    "Swarm of Rats": "AC 10, HP 24, Spd 30. Bites +2, 2d6 piercing (1d6 at half HP). Swarm. CR 1/4",
    "Bandit": "AC 12, HP 11. Scimitar +3, 1d6+1. Light crossbow +3, 1d8+1. CR 1/8",
    "Thug": "AC 11, HP 32. Two mace attacks +4, 1d6+2. Pack Tactics. CR 1/2",
    "Bandit Captain": "AC 15, HP 65. Two scimitar +5 (1d6+3) and one dagger +5 (1d4+3). Parry. CR 2",
    "Spy": "AC 12, HP 27. Two shortsword +4, 1d6+2. Cunning Action, Sneak Attack 2d6. CR 1",
    "Imp": "AC 13, HP 10, fly 40. Sting +5, 1d4+3 + 3d6 poison (DC 11 Con half). Invisibility, shapechanger. CR 1",
    "Specter": "AC 12, HP 22, fly 50. Life Drain +4, 3d6 necrotic, max HP reduced. Incorporeal. CR 1",
    "Flying Sword": "AC 17, HP 17, fly 50. Longsword +3, 1d8+1. Antimagic susceptible. CR 1/4",
    "Ghost": "AC 11, HP 45. Withering Touch +5, 4d6+3 necrotic. Horrifying Visage, Possession, Etherealness. CR 4",
    "Doppelganger": "AC 14, HP 52. Two slams +6, 1d6+4. Surprise Attack +3d6, Read Thoughts, shapechanger. CR 3",
    "Animated Armor": "AC 18, HP 33. Two slams +4, 1d6+2. CR 1",
    "Mage": "AC 12 (15 mage armor), HP 40. 9th-level wizard: fireball, counterspell, greater invisibility, suggestion, misty step, shield. CR 6",
}

# chapter -> (map, [(token name, kind, notes)])  kind: monster/npc/boss
CHAPTERS = [
    ("Chapter 1: The Open Call", "The Rattlecask Cellar", [
        ("Pip Fennimore", "npc", "Gnome owner of the Rattlecask."),
        ("Odessa Vane", "npc", "Half-elf composer of The Clockwork Nightingale."),
        *[(f"Giant Rat {i}", "monster", STATS["Giant Rat"]) for i in range(1, 5)],
        ("Swarm of Rats", "monster", STATS["Swarm of Rats"]),
        ("Wick (Bandit)", "monster", STATS["Bandit"]),
        ("Tallow (Bandit)", "monster", STATS["Bandit"])]),
    ("Chapter 2: Money Talks", "Brasswing Spire Gala", [
        ("Lady Aurelia Brasswing", "npc", "Young brass dragon in disguise. Do not fight. AC 17, HP 110, CR 6."),
        ("Velvet Jack Rourke", "npc", "Racketeer backer."),
        ("Bertie Rourke", "npc", "Jack's nephew. Can't sing."),
        ("Vesper Crane", "boss", "Social only this chapter. " + STATS["Mage"]),
        ("Crane's Thug", "monster", STATS["Thug"]),
        *[(f"Thief {i} (Bandit)", "monster", STATS["Bandit"]) for i in range(1, 4)]]),
    ("Chapter 3: Out of Town", "The Gilded Lantern", [
        ("Mother Hesper", "npc", "Caretaker of the Gilded Lantern."),
        ("Ellery Thorne (Ghost)", "boss", STATS["Ghost"]),
        ("Specter 1", "monster", STATS["Specter"]),
        ("Specter 2", "monster", STATS["Specter"]),
        ("Flying Sword 1", "monster", STATS["Flying Sword"]),
        ("Flying Sword 2", "monster", STATS["Flying Sword"])]),
    ("Chapter 4: Marquee Wars", "Rooftops of Broadway", [
        ("Hollis Belvedere", "npc", "Owner of the Belvedere Theater."),
        ("Teodor Marsh", "npc", "The troupe's lead actor."),
        ("Rosie Thatch", "boss", STATS["Bandit Captain"]),
        ("Rosie's Thug 1", "monster", STATS["Thug"]),
        ("Rosie's Thug 2", "monster", STATS["Thug"]),
        ("Crane's Spy", "monster", STATS["Spy"]),
        ("Pickwick (Imp)", "monster", STATS["Imp"])]),
    ("Chapter 5: Opening Night", "The Belvedere Theater", [
        ("Vesper Crane", "boss", STATS["Mage"]),
        ("False Teodor (Doppelganger)", "boss", STATS["Doppelganger"]),
        ("Stage Knight 1", "monster", "Animated Armor. " + STATS["Animated Armor"]),
        ("Stage Knight 2", "monster", "Animated Armor. " + STATS["Animated Armor"]),
        ("Silver Overture", "boss", "Music box. AC 15, HP 20, immune psychic and poison. Break it to free the voices."),
        ("Ambrose Quill", "npc", "The critic."),
        ("Teodor Marsh", "npc", "The real lead, locked in a trunk.")]),
]
RING = {"hero": "#2f6fd6", "npc": "#2f9e5b", "monster": "#c23b3b", "boss": "#7d3cc2"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def draw_map(name, w, h, floor, rooms):
    im = Image.new("RGB", (w * PX, h * PX), floor)
    d = ImageDraw.Draw(im)
    for x, y, rw, rh, _, col in rooms:
        d.rectangle([x * PX, y * PX, (x + rw) * PX, (y + rh) * PX], fill=col)
    for i in range(0, w * PX, PX):
        d.line([i, 0, i, h * PX], fill="#141414", width=2)
    for j in range(0, h * PX, PX):
        d.line([0, j, w * PX, j], fill="#141414", width=2)
    for x, y, rw, rh, label, _ in rooms:
        d.rectangle([x * PX, y * PX, (x + rw) * PX, (y + rh) * PX], outline="#111", width=8)
        d.text(((x + rw / 2) * PX, (y + rh / 2) * PX), "\n".join(textwrap.wrap(label, 16)), font=font(34, True),
               fill="#f3ead8", anchor="mm", align="center", stroke_width=3, stroke_fill="#111")
    d.text((14, 8), name, font=font(28, True), fill="#ffd76a")
    f = f"map-{slug(name)}.png"
    im.save(IMG / f)
    return f


def draw_token(name, kind):
    f = f"token-{slug(name)}.png"
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, 252, 252], fill="#f3ead8", outline=RING[kind], width=18)
    d.text((128, 128), "\n".join(textwrap.wrap(name, 12, break_long_words=False)[:4]), font=font(26, True),
           fill="#222", anchor="mm", align="center")
    im.save(IMG / f)
    return f


def url(f):
    return f"{BASE}/images/{f}"


def obj(name, x=0.0, z=0.0, s=(1, 1, 1), **kw):
    t = {"posX": x, "posY": 1.5, "posZ": z, "rotX": 0, "rotY": 180, "rotZ": 0,
         "scaleX": s[0], "scaleY": s[1], "scaleZ": s[2]}
    return {"GUID": f"{random.randrange(16 ** 6):06x}", "Name": name, "Transform": t, **kw}


def tile(name, f, w, h):
    # ponytail: assumes a Custom_Tile at scale 1 is ~2 units wide, so 1 square ~= 1 unit; rescale in TTS if off
    return obj("Custom_Tile", s=(w / 2, 1, h / 2), Nickname=name,
               CustomImage={"ImageURL": url(f), "ImageSecondaryURL": "", "WidthScale": 0,
                            "CustomTile": {"Type": 0, "Thickness": 0.1, "Stackable": False, "Stretch": True}})


def token(name, kind, notes, x=0.0, z=0.0):
    return obj("Custom_Token", x, z, (0.35, 1, 0.35), Nickname=name, Description=notes,
               CustomImage={"ImageURL": url(draw_token(name, kind)), "ImageSecondaryURL": "", "WidthScale": 0,
                            "CustomToken": {"Thickness": 0.2, "MergeDistancePixels": 15.0,
                                            "StandUp": False, "Stackable": False}})


def notebook():
    tabs, sections = {}, re.split(r"^## ", (ROOT / "campaign.md").read_text(encoding="utf-8"), flags=re.M)[1:]
    for i, sec in enumerate(sections):
        title, body = sec.split("\n", 1)
        players = "(Players)" in title
        tabs[str(i)] = {"title": title.strip(), "body": body.strip(), "id": i,
                        "color": "Grey" if players else "Black",
                        "visibleColor": {"r": 0.5, "g": 0.5, "b": 0.5} if players else {"r": 0.25, "g": 0.25, "b": 0.25}}
    return tabs


def main():
    IMG.mkdir(exist_ok=True)
    objs = []
    for i, (chapter, map_name, cast) in enumerate(CHAPTERS):
        w, h, floor, rooms = MAPS[map_name]
        contents = [tile(map_name, draw_map(map_name, w, h, floor, rooms), w, h)]
        contents += [token(n, k, (SRD if k != "npc" else "") + notes) for n, k, notes in cast]
        objs.append(obj("Bag", -16 + i * 8, 14, Nickname=chapter, ColorDiffuse={"r": 0.6, "g": 0.1, "b": 0.15},
                        ContainedObjects=contents))
    objs += [token(f"Hero {i}", "hero", "Rename me to your character.", -6 + i * 3, -12) for i in range(1, 5)]
    objs += [obj("Counter", 24, z, Nickname=n, Counter={"value": 0}) for n, z in
             (("BUZZ", 6), ("BACKING", 0), ("QUALITY", -6))]
    for i, die in enumerate(["Die_4", "Die_6", "Die_8", "Die_10", "Die_12", "Die_20"]):
        objs.append(obj("Infinite_Bag", -24, 10 - i * 4, Nickname=die.replace("Die_", "d"),
                        ContainedObjects=[obj(die)]))
    objs.append(obj("Notecard", 0, -4, Nickname="START HERE",
                    Description="DM: open the Notebook (top menu) and read 'Start Here (DM)'. "
                                "Each chapter's map and tokens are in the red bags."))
    save = {"SaveName": TITLE, "GameMode": TITLE, "Date": "", "Gravity": 0.5, "PlayArea": 0.5,
            "Table": "Table_RPG", "Sky": "Sky_Museum", "Note": "", "Rules": "", "XmlUI": "",
            "LuaScript": "", "LuaScriptState": "", "ObjectStates": objs, "TabStates": notebook(),
            "VersionNumber": ""}
    out = ROOT / "Opening Night.json"
    out.write_text(json.dumps(save, indent=2), encoding="utf-8")

    # self-check: every referenced image exists, every chapter bag has a map
    text = out.read_text(encoding="utf-8")
    for f in re.findall(r"/images/([\w.-]+)", text):
        assert (IMG / f).exists(), f
    assert all(b["ContainedObjects"][0]["Name"] == "Custom_Tile" for b in objs[:5])
    print(f"Wrote {out.name}: {len(objs)} table objects, {len(list(IMG.iterdir()))} images, base {BASE}")


if __name__ == "__main__":
    main()
