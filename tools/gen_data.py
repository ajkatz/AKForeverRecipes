# Writes Data/<Profession>.lua for every profession from the saved pages of foreverchanges.pro
# (tools/pages, see source.py), tools/binds.json (fetch_binds.py: how each recipe item binds) and
# tools/found_sources.json (research.py: sources the pages do not have, each with where it was found)
# and tools/trainer_costs.json (what a trainer asks for each recipe it teaches: { "<spell id>": copper },
# read 2026-11-13 in a browser from Wowhead's Forever spell lists, wowhead.com/forever/spells/professions/
# <profession> and secondary-skills/<cooking|first-aid>, the "trainingcost" of every row) and
# tools/specializations.json (the specialization a recipe needs: { "<spell id>": <the specialization's
# spell id> }, read 2026-11-14 from the same Wowhead lists, the "specialization" of every row - Leatherworking,
# Blacksmithing and Engineering have them; the profession pages only know Engineering's) and
# tools/wowhead_drops.json (creatures that drop a recipe item the pages only name one faction's vendor or
# quest for, read 2026-11-15 from Wowhead's Forever item pages - without them the other faction never saw
# the recipe) and tools/trainer_teachers.json (recipes only a profession's Master trainers teach - every
# profession, read 2026-11-18 from Wowhead's Forever NPC pages; the file says how, and which
# professions are still unread) and tools/rep_requirements.json (gen_rep.py: the reputation standing a
# recipe item asks for - the client's own item table) and tools/client_facts.json (client.py: what the
# client's own tables say of each recipe and recipe item - reagents, skill colours, the listed price, the
# skill a recipe item asks for; it also writes binds.json now, so fetch_binds.py is no longer needed).
#
#   python tools/client.py
#   python tools/research.py
#   python tools/gen_rep.py
#   python tools/gen_data.py
#
# What a page leaves open is filled by hand in OVERRIDES below, each marked as taken from Classic.
# Not shipped to players (.pkgmeta ignores tools/).
import datetime
import json
import os
import re

import source

SIDE = {"a": "A", "h": "H"}
ROOT = os.path.dirname(source.HERE)

# Recipes a page lists without a source, whose Classic source is well known. classic = True marks the
# entry "as in Classic, not confirmed for Forever" in the window.
OVERRIDES = {
    13028: {"taught": {"npc": "Henry Stern", "zone": "Razorfen Downs"}, "classic": True},  # Goldthorn Tea
    24801: {"quests": [{"name": "Sharing the Knowledge", "zone": "Silithus", "level": 55, "side": ""}], "classic": True},  # Smoked Desert Dumplings
}

# The Feast of Winter Veil as it runs in Forever, read 2026-12-15 (its first day) on foreverchanges.pro/winter-veil:
# what the stalls were seen selling, and the recipes the gift holds. For three of those the profession pages had
# only Classic's 0.02% drop of one creature: the gift takes its place. classic = False: seen in Forever.
_GIFT = {"objects": [{"name": "Smokywood Pastures Special Gift"}], "drops": [], "classic": False}
OVERRIDES.update({
    44950: {"vendors": [{"npc": "Nardstrum Copperpinch", "zone": "Undercity", "side": "h", "price": 5000}], "classic": False},   # Green Winter Clothes
    44958: {"vendors": [{"npc": "Wulmort Jinglepocket", "zone": "Ironforge", "side": "a", "price": 5000},                        # Red Winter Clothes
                        {"npc": "Khole Jinglepocket", "zone": "Stormwind City", "side": "a", "price": 5000}], "classic": False},
    21923: _GIFT,   # Elixir of Frost Power
    21913: _GIFT,   # Edge of Winter
    21943: _GIFT,   # Gloves of the Greatfather
    # Orcish War Leggings: Blizzard's patch notes of 2026-11-17 ("The Old Ways" grants the recipe by an item; who
    # lacks it gets a replacement from Sumi once the quest is done), with Wowhead's Forever item page 7994, read 2026-12-15
    9957: {"quests": [{"name": "The Old Ways", "zone": "Orgrimmar", "level": 40, "side": "h"}],
           "vendors": [{"npc": "Sumi", "zone": "Orgrimmar", "side": "h", "price": 500}], "classic": False, "via": "Wowhead"},
    # Thistle Tea: the page names a recipe item nothing gives (7678); the one the two rogue quests reward and
    # Smudge Thunderwood sells is 18160 (QuestieDB's Forever database, read 2026-12-15)
    9513: {"recipe": {"id": 18160, "name": "Recipe: Thistle Tea"},
           "quests": [{"name": "Klaven's Tower", "level": 24, "side": "a"},
                      {"name": "Mission: Possible But Not Probable", "level": 24, "side": "h"}],
           "vendors": [{"npc": "Smudge Thunderwood", "zone": "Alterac Mountains"}], "via": "Questie"},
    # Guardian Cloak: the page names the dead pattern 4295 ("Double-stitched Leather Gloves OLD", skill 125); the
    # real one is 5974 (skill 160), out of chests (QuestieDB's Forever database, read 2026-12-15)
    7153: {"recipe": {"id": 5974, "name": "Pattern: Guardian Cloak"},
           "objects": [{"name": "Solid Chest", "zone": "Arathi Highlands"}, {"name": "Solid Chest", "zone": "Stranglethorn Vale"},
                       {"name": "Horde Chest", "zone": "Arathi Highlands"}, {"name": "Alliance Chest", "zone": "Arathi Highlands"},
                       {"name": "Alliance Chest", "zone": "Alterac Mountains"}], "via": "Questie"},
    # Field Repair Bot 74A: read off the schematic lying in Blackrock Depths (QuestieDB's Forever database holds that
    # object, 179552; as in Classic - nobody is on record reading it in Forever)
    22704: {"objects": [{"name": "Schematic: Field Repair Bot 74A", "zone": "Blackrock Depths"}], "classic": True, "via": "Questie"},
})

# The six vessels of the healers' legendary staff, Taldramir: each crafter's recipe comes in a quest line that a
# "Letter of Recommendation: <profession>" starts, given out by the craft vendors of the Azeroth Commerce Authority
# (Alliance, Redridge Mountains) and Durotar Supply and Logistics (Horde, outside the Crossroads). Wowhead's
# walkthrough (forever/guide/raids/taldramir-the-whispering-wood-legendary-walkthrough, updated 2026-12-13, read
# 2026-12-15): its letters are seen in game, the quests' own names "TBD" and parts of it datamined.
for _spell, _craft in ((1277779, "Alchemy"), (1277780, "Blacksmithing"), (1277781, "Enchanting"),
                       (1277782, "Engineering"), (1277783, "Leatherworking"), (1277784, "Tailoring")):
    OVERRIDES[_spell] = {"quests": [
        {"name": "Letter of Recommendation: " + _craft, "zone": "Redridge Mountains", "level": 60, "side": "a"},
        {"name": "Letter of Recommendation: " + _craft, "zone": "The Barrens", "level": 60, "side": "h"}], "via": "Wowhead"}

HEADER = """-- GENERATED by tools/gen_data.py - do not edit by hand; edit the generator and run it again.
-- Source: foreverchanges.pro/professions/%s (recipes), read %s, and the Forever client's own tables (how
-- recipe items bind; reagents and skill numbers the page lacks).
--
-- One entry per recipe, in the order of the skill it needs (the fields are described in Data.lua). The
-- entries are built the first time somebody asks for this profession - a character without it never pays
-- for them.
local _, ns = ...

ns.Data.Register({ key = %s, name = %s, line = %d, short = %s, icon = %s, count = %d, readOn = %s }, function(R, I)
-- the reagents these recipes name: I(item id, name, icon)
%s
"""


def lua(value):
    if value is None:
        return "nil"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return repr(value)
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def fields(pairs):
    return "{ " + ", ".join(k + " = " + lua(v) for k, v in pairs if v is not None and v != "") + " }"


def levels(level):
    if isinstance(level, list):
        return level[0], level[-1]
    return level, level


VIA = {"questie": "Questie", "wowhead": "Wowhead"}


def price_step(price):
    """the steps trainer and vendor prices come in at that size"""
    if price >= 1000:
        return 100
    if price >= 100:
        return 50
    if price >= 10:
        return 5
    return 1


def reported(cost):
    """Wowhead takes every reported price for one paid with a 5% discount and shows price / 0.95 (105 for
    100, 10526 for 10000; AKForeverTraining's tools/prices.py has the proof). The round price such a number
    was made from, or None when the number is no such thing."""
    if not cost or cost <= 0 or cost % price_step(cost) == 0:
        return None
    for price in (round(cost * 0.95), int(cost * 0.95) + 1, int(cost * 0.95)):
        if price > 0 and price % price_step(price) == 0 and cost in (round(price / 0.95), int(price / 0.95)):
            return price
    return None


def from_client(key, rows, counts):
    """What the client's own tables add to a page's rows (tools/client.py), before anything is written:
       - reagents and the skill at which it turns green, where the page has neither (Enchanting's rods,
         wands, oils and trinkets: the page lists them without);
       - the skill a recipe item itself asks for, where the page says another (six Slippers patterns);
       - a vendor's price a tenth below the item's listed price is a price somebody with a reputation
         discount reported: the listed price is what a stranger pays."""
    for r in rows:
        fact = CLIENT_SPELLS.get(str(r["spell"])) or {}
        if fact.get("season"):
            raise SystemExit("%s (%d) is filed under SEASON OF DISCOVERY in the client: not Forever's" % (r["name"], r["spell"]))
        if not r["reagents"] and fact.get("reagents"):
            r["reagents"] = [{"id": i, "count": n, "name": (ICONS.get(i) or {}).get("n") or CLIENT_NAMES.get(str(i)),
                              "icon": (ICONS.get(i) or {}).get("k")} for i, n in fact["reagents"]]
            counts["reagents from the client"] = counts.get("reagents from the client", 0) + 1
        if r["green"] == r["yellow"] and fact.get("low") == r["yellow"] and fact.get("high") == r["grey"] and r["grey"] > r["yellow"]:
            r["green"] = (r["yellow"] + r["grey"]) // 2
            counts["green from the client"] = counts.get("green from the client", 0) + 1
        item = CLIENT_ITEMS.get(str(r["formula"]["id"])) if r["formula"] else None
        if item:
            if item.get("rank") and item["rank"] != r["learn"]:
                counts["learn from the recipe item"] = counts.get("learn from the recipe item", 0) + 1
                r["learn"] = item["rank"]
            for v in r["source"].get("vendors") or []:
                if v.get("price") and item.get("buy") and v["price"] != item["buy"] and v["price"] == round(item["buy"] * 0.9):
                    v["price"] = item["buy"]
                    counts["vendor price undiscounted"] = counts.get("vendor price undiscounted", 0) + 1


def extra_rows(key, rows):
    """the recipes of tools/extra_recipes.json the page lacks, in the shape of source.load's rows"""
    have, result = {r["spell"] for r in rows}, []
    for e in EXTRA.get(key, []):
        if e["spell"] in have:
            continue
        fact = CLIENT_SPELLS.get(str(e["spell"])) or {}
        low, high = fact.get("low") or e["learn"], fact.get("high") or e["learn"]
        result.append({
            "spell": e["spell"], "item": e.get("item"), "name": e["name"], "icon": e.get("icon") or "trade_engraving",
            "learn": e["learn"], "yellow": low, "green": low, "grey": high,   # from_client() puts green between them
            "new": True, "kind": e.get("kind") or "", "stats": [], "effect": e.get("effect") or "", "count": 1,
            "formula": e["formula"], "source": {k: e[k] for k in ("vendors", "quests", "drops") if e.get(k)}, "byQuest": False,
            "reagents": [], "station": None,   # from_client() fills the reagents
        })
    return result


# raids that only Forever has: a drop counted there was counted in Forever
FOREVER_RAIDS = {"Barrow Deeps", "Hyjal Summit"}


def write_profession(prof, binds, today, totals, found):
    key, name, line, page, short, icon = prof
    rows, skipped = source.load(key, binds, found)
    rows += extra_rows(key, rows)
    found_sources, auto = found.get("sources", {}), set(found.get("auto", []))
    counts = {"recipes": 0, "vendor": 0, "quest": 0, "drop": 0, "trainer": 0, "auto": 0, "found": 0, "unknown": 0, "bop": 0, "nobind": 0}
    for r in rows:   # a recipe item the page has wrong: put right before its skill and price are looked up
        r["formula"] = OVERRIDES.get(r["spell"], {}).get("recipe") or r["formula"]
    from_client(key, rows, counts)
    rows.sort(key=lambda r: (r["learn"], r["name"], r["spell"]))
    out = []
    w = out.append
    used_items = {}   # reagent and station items: id -> (name, icon)
    no_name = 0
    for r in rows:
        src = dict(r["source"])
        over = OVERRIDES.get(r["spell"], {})
        src.update({k: v for k, v in over.items() if k in ("quests", "vendors", "drops", "objects")})
        formula = r["formula"]
        # what the research found: a source for a recipe that had none, or another quest for one that had
        extra = found_sources.get(str(formula["id"])) if formula else None
        via = None
        if extra and extra.get("adds"):
            src["quests"] = list(src.get("quests") or []) + extra["quests"]
        elif extra:
            for k in ("vendors", "quests", "drops", "world", "objects", "cost", "somewhere"):
                if extra.get(k):
                    src[k] = extra[k]
            via = ", ".join(VIA[w] for w in extra.get("from", []) if w in VIA) or None
            counts["found"] += 1
        via = over.get("via") or via
        # a creature Wowhead's item page saw dropping the recipe item, where the pages name no drop
        more = WOWHEAD_DROPS.get(str(formula["id"])) if formula else None
        on_wowhead = bool(more and not src.get("drops"))
        if on_wowhead:
            src["drops"] = more
            counts["wowhead drop"] = counts.get("wowhead drop", 0) + 1

        level = None
        kind = r["kind"]
        m = re.match(r"^level (\d+)$", kind)
        if m:
            level, kind = int(m.group(1)), ""
        # what the made thing gives, one entry per line of an opened card: its stats, then its effect - an
        # effect that is itself a row of bonuses ("+9 Defense Rating +9 Spell Power") is taken apart
        stats = list(r["stats"])
        effect = r["effect"]
        parts = effect_parts(effect, r.get("lines") or [])
        if parts:
            stats += parts
        elif re.match(r"^\+\d", effect):
            stats += re.split(r" (?=\+\d)", effect)
        elif effect:
            stats.append(effect)

        vendors, quests = src.get("vendors") or [], src.get("quests") or []
        drops = list(src.get("drops") or [])
        for thing in src.get("objects") or []:
            drops.append({"npc": thing.get("name"), "zone": thing.get("zone"), "object": True})
        world = src.get("world")
        somewhere = src.get("somewhere") or []
        has_source = bool(vendors or quests or drops or world or somewhere or src.get("trainers") or src.get("capitals") or src.get("made") or over.get("taught"))
        by_quest = r["byQuest"] and not quests
        comes_with_skill = r["spell"] in auto and not formula and not has_source and not by_quest
        trainer = (not has_source) and (not formula) and (not by_quest) and (not comes_with_skill)
        # a recipe item nothing is known to give, for a recipe the trainers teach (a trainer's own list had it, or
        # Wowhead has the trainer's price): the trainer is the way, and the item is not worth naming
        if formula and not has_source and not by_quest and (r["spell"] in CONFIRMED or str(r["spell"]) in TRAINER_COSTS):
            trainer, formula = True, None
            counts["trainer, not its recipe item"] = counts.get("trainer, not its recipe item", 0) + 1
        # ... and one with a vendor for its item that a trainer's own list had as well: both ways are named
        elif formula and has_source and r["spell"] in CONFIRMED and not src.get("trainers"):
            trainer = True
            counts["trainer as well"] = counts.get("trainer as well", 0) + 1
        # (a recipe whose item page was read is no longer "as in Classic": the page's sold-by list named the
        # same vendors and its drop was counted on Forever)
        classic = (bool(over.get("classic")) or src.get("read") == "classic" or r["spell"] in CLASSIC_TEACHERS) and not on_wowhead
        if over.get("classic") is False:   # seen in Forever, whatever the page says
            classic = False
        if any(d.get("zone") in FOREVER_RAIDS for d in drops):   # no Classic source can name these
            classic = False

        w("R({")
        w("    spell = %d,%s name = %s, icon = %s," % (r["spell"], (" item = %d," % r["item"]) if r["item"] else "", lua(r["name"]), lua(r["icon"])))
        w("    learn = %d, yellow = %d, green = %d, grey = %d,%s%s" % (
            r["learn"], r["yellow"], r["green"], r["grey"],
            (" level = %d," % level) if level else "",
            " new = true," if r["new"] else ""))
        if kind:
            w("    kind = %s," % lua(kind))
        if stats:
            w("    stats = { %s }," % ", ".join(lua(s) for s in stats))
        if r["reagents"]:
            for g in r["reagents"]:
                if g["name"]:
                    used_items[g["id"]] = (g["name"], g["icon"])
                else:
                    no_name += 1
            w("    reagents = { %s }," % ", ".join("{ %d, %d }" % (g["id"], g["count"]) for g in r["reagents"]))
        if r["station"] and r["station"]["name"]:
            used_items[r["station"]["id"]] = (r["station"]["name"], None)
            w("    station = %d," % r["station"]["id"])
        spec = SPEC_WORDS.get(SPECIALIZATIONS.get(str(r["spell"]))) or r.get("spec")
        if spec:
            w("    spec = %s," % lua(spec))
            counts["spec"] = counts.get("spec", 0) + 1
        if r["count"] > 1:
            w("    makes = %d," % r["count"])
        if formula:
            known = binds.get(str(formula["id"])) or CLIENT_ITEMS.get(str(formula["id"])) or {}
            bind = known.get("bind")
            if bind is None and formula.get("bound") is not None:
                bind = "pickup" if formula["bound"] else "none"
            if bind is None:
                counts["nobind"] += 1
            item_line = fields([("id", formula["id"]), ("name", formula["name"]), ("bop", True if bind == "pickup" else None), ("bind", "?" if bind is None else None)])
            # "Requires Timbermaw Hold - Honored": { the faction's id, its name, the standing (4 Friendly .. 7 Exalted) }
            need = REP.get(str(formula["id"]))
            if need and need.get("name") and 4 <= need["standing"] <= 7:
                item_line = item_line[:-2] + ", rep = { %d, %s, %d } }" % (need["faction"], lua(need["name"]), need["standing"])
                counts["rep"] = counts.get("rep", 0) + 1
            w("    recipe = %s," % item_line)
            counts["bop"] += 1 if bind == "pickup" else 0
        if trainer:
            cost = TRAINER_COSTS.get(str(r["spell"]))
            if reported(cost):
                cost = reported(cost)  # Wowhead's 5% taken back out
                counts["trainer price put right"] = counts.get("trainer price put right", 0) + 1
            guess = r["new"] and r["spell"] not in CONFIRMED  # a trainer's own list had it: no guess
            w("    trainer = true,%s%s" % (" unsure = true," if guess else "", (" cost = %d," % cost) if cost else ""))
            counts["confirmed"] = counts.get("confirmed", 0) + (1 if r["new"] and not guess else 0)
            counts["cost"] = counts.get("cost", 0) + (1 if cost else 0)
            counts["trainer"] += 1
        teachers = TEACHERS.get(r["spell"])
        if teachers and not trainer:
            raise SystemExit("%s (%d) has named trainers in trainer_teachers.json but is not a trainer's recipe" % (r["name"], r["spell"]))
        if teachers:
            w("    teachers = {")
            for t in teachers:
                w("        %s," % fields([("npc", t["npc"]), ("zone", t.get("zone")), ("side", SIDE.get(t.get("side"))), ("title", t.get("title")), ("faction", t.get("faction"))]))
            w("    },")
            counts["named trainers"] = counts.get("named trainers", 0) + 1
        if comes_with_skill:
            w("    auto = true,")
            counts["auto"] += 1
        if by_quest:
            w("    byQuest = true,")
        if somewhere:
            w("    somewhere = { %s }," % ", ".join(k + " = true" for k in somewhere))
        if via:
            w("    via = %s," % lua(via))
        if over.get("taught"):
            w("    taught = %s," % fields([("npc", over["taught"]["npc"]), ("zone", over["taught"]["zone"])]))
        cost = src.get("cost")
        if cost and cost.get("currency") == "Merchant's Favor":
            w("    favor = %d," % cost["amount"])
        if src.get("trainers"):
            w("    trainersSell = %d," % src["trainers"])
        if src.get("capitals"):
            w("    capitals = true,")
        if world:
            w("    world = { %d, %d }," % (world[0], world[-1]))
        if src.get("made"):
            w("    made = { %s }," % ", ".join(lua(x) for x in src["made"]))
        if vendors:
            w("    vendors = {")
            for v in vendors:
                w("        %s," % fields([("npc", v["npc"]), ("zone", v.get("zone")), ("side", SIDE.get(v.get("side"))), ("price", v.get("price")), ("limited", v.get("limited") or None)]))
            w("    },")
            counts["vendor"] += 1
        if quests:
            w("    quests = {")
            for q in quests:
                w("        %s," % fields([("name", q["name"]), ("level", q.get("level")), ("zone", q.get("zone")), ("side", SIDE.get(q.get("side")))]))
            w("    },")
            counts["quest"] += 1
        if drops:
            w("    drops = {")
            for d in drops:
                lo, hi = levels(d.get("level"))
                w("        %s," % fields([("npc", d["npc"]), ("zone", d.get("zone")), ("chance", d.get("chance")), ("min", lo), ("max", hi), ("object", d.get("object")), ("fished", d.get("fished"))]))
            w("    },")
        if drops or world:
            counts["drop"] += 1
        if classic:
            w("    classic = true,")
        if not has_source and not trainer and not by_quest and not comes_with_skill:
            counts["unknown"] += 1
            UNKNOWN.add(formula["id"] if formula else 0)
        w("})")
        counts["recipes"] += 1

    item_lines = "\n".join("I(%d, %s%s)" % (i, lua(n), (", " + lua(k)) if k else "") for i, (n, k) in sorted(used_items.items()))
    counts["reagent items"] = len(used_items)
    counts["reagents without a name"] = no_name
    head = HEADER % (page, today, lua(key), lua(name), line, lua(short), lua(icon), counts["recipes"], lua(today), item_lines)
    file_name = name.replace(" ", "") + ".lua"
    os.makedirs(os.path.join(ROOT, "Data"), exist_ok=True)
    open(os.path.join(ROOT, "Data", file_name), "w", encoding="utf-8", newline="\n").write(head + "\n".join(out) + "\nend)\n")
    print("%-15s %s  skipped %d %s" % (key, counts, len(skipped), skipped[:2]))
    for k, v in counts.items():
        totals[k] = totals.get(k, 0) + v
    return file_name


_EXTRA = os.path.join(source.HERE, "extra_recipes.json")
EXTRA = json.load(open(_EXTRA, encoding="utf-8")) if os.path.exists(_EXTRA) else {}
_SPECS = os.path.join(source.HERE, "specializations.json")
SPECIALIZATIONS = json.load(open(_SPECS, encoding="utf-8")) if os.path.exists(_SPECS) else {}
# the specialization's spell -> the word the tables carry (Lookup.lua has the whole names)
SPEC_WORDS = {
    20219: "Gnomish", 20222: "Goblin",
    10656: "Dragonscale", 10658: "Elemental", 10660: "Tribal",
    9788: "Armorsmith", 9787: "Weaponsmith", 17039: "Swordsmith", 17040: "Hammersmith", 17041: "Axesmith",
}
_REP = os.path.join(source.HERE, "rep_requirements.json")
REP = json.load(open(_REP, encoding="utf-8")) if os.path.exists(_REP) else {}
_DROPS = os.path.join(source.HERE, "wowhead_drops.json")
WOWHEAD_DROPS = json.load(open(_DROPS, encoding="utf-8")).get("drops", {}) if os.path.exists(_DROPS) else {}
_COSTS = os.path.join(source.HERE, "trainer_costs.json")
TRAINER_COSTS = json.load(open(_COSTS, encoding="utf-8")) if os.path.exists(_COSTS) else {}
# recipes not every trainer teaches: spell id -> the trainers who do (tools/trainer_teachers.json says where
# each group was read)
_TEACHERS = os.path.join(source.HERE, "trainer_teachers.json")
_TEACHERS_FILE = json.load(open(_TEACHERS, encoding="utf-8")) if os.path.exists(_TEACHERS) else {}
TEACHERS = {}
CLASSIC_TEACHERS = set()  # recipes whose named trainers are Classic's, not read for Forever
for _group in _TEACHERS_FILE.get("groups", []):
    for _spell in _group["spells"]:
        TEACHERS[int(_spell)] = _group["teachers"]
        if _group.get("classic"):
            CLASSIC_TEACHERS.add(int(_spell))
# recipes new in Forever that a trainer's list was seen to hold: "Any trainer", no longer "Probably"
CONFIRMED = set(_TEACHERS_FILE.get("confirmed", {}).get("spells", []))
# the client's own tables (tools/client.py)
_CLIENT = os.path.join(source.HERE, "client_facts.json")
_CLIENT_FILE = json.load(open(_CLIENT, encoding="utf-8")) if os.path.exists(_CLIENT) else {}
CLIENT_SPELLS, CLIENT_ITEMS, CLIENT_NAMES = _CLIENT_FILE.get("spells", {}), _CLIENT_FILE.get("items", {}), _CLIENT_FILE.get("names", {})
# every item any profession page names, with its icon: a reagent the client adds to one page is often on another
ICONS = {}
for _prof in source.PROFESSIONS:
    for _id, _item in (source.decode_at(source.payload(_prof[3]), '"items":{', back=len('"items":')) or {}).items():
        if _item.get("n"):
            ICONS.setdefault(int(_id), _item)


def effect_parts(effect, lines):
    """An effect that is several of the made item's own tooltip lines in a row ("Improves your chance to
    hit by 1.0%. Increases damage and healing done by magical spells and effects by up to 11.") taken
    apart along those lines, one bonus an entry - or None when it is not exactly that (then it stays whole).
    The pages word the bonuses as the game's tooltip does since their 2026-12 reading."""
    pieces = []
    for line in lines:
        m = re.match(r"^(Equip|Use|Chance on hit): (.+)$", line)
        if m:
            pieces += [line, m.group(2)]
    parts, rest = [], effect
    while rest:
        piece = next((p for p in sorted(pieces, key=len, reverse=True) if rest == p or rest.startswith(p + " ")), None)
        if not piece:
            return None
        parts.append(piece)
        rest = rest[len(piece):].lstrip(" ")
    return parts if len(parts) > 1 else None


UNKNOWN = set()   # the recipe items of the recipes written without a source


def main():
    binds = source.load_binds()
    # the day the profession pages were saved, not the day this ran
    pages = os.path.join(source.HERE, "pages")
    saved = max(os.path.getmtime(os.path.join(pages, f)) for f in os.listdir(pages) if f.endswith(".html"))
    today = datetime.date.fromtimestamp(saved).isoformat()
    totals = {}
    found = source.load_found()
    files = [write_profession(prof, binds, today, totals, found) for prof in source.PROFESSIONS]
    print("total", totals)
    # research.py's list of leftovers, less those the overrides and the trainers' lists answered
    left = os.path.join(source.HERE, "still_unknown.json")
    if os.path.exists(left):
        entries = [e for e in json.load(open(left, encoding="utf-8")) if e["item"] in UNKNOWN]
        json.dump(entries, open(left, "w", encoding="utf-8", newline="\n"), indent=1)
        print("without a source:", ", ".join(e["name"].split(": ", 1)[-1] for e in entries))
    print("TOC lines:")
    for name in files:
        print("Data\\" + name)


main()
