# What the Forever client's own tables say about our recipes, written to tools/client_facts.json - and how
# every recipe ITEM binds, written into tools/binds.json (which fetch_binds.py used to fill from Wowhead's
# tooltip service, one request an item).
#
#   python tools/client.py        (after the pages are saved; before research.py and gen_data.py)
#
# Source: the client's tables as wago.tools exports them, build CLIENT_BUILD (the `wowf` line of
# World of Warcraft\.build.info), kept under tools/pages/research as <Table>.<build>.csv; delete them or
# raise CLIENT_BUILD to read a newer build.
#
# WHY (the audit of 2026-11-28). The profession pages and Wowhead are other people's reading of the game;
# these tables are the game. Checked against them, 2,172 recipes agreed on skill colours, reagents, what
# is made and how the recipe item binds - except where the pages have nothing to say: Enchanting's rods,
# wands, oils and trinkets came without reagents and without the skill at which they turn green.
# gen_data.py fills those gaps from here, and takes from here what a recipe item itself asks for.
#
# WHAT THE TABLES CANNOT SAY: whether a recipe is in Forever at all. The client still carries every
# Season of Discovery recipe (filed under trade-skill categories named "SEASON OF DISCOVERY") and Classic
# leftovers that never shipped. Which recipes exist is the pages' word, never this file's: it only
# answers about recipes the pages name. "season" below marks a spell filed under Season of Discovery, so
# a page that ever lists one is noticed.
#
# client_facts.json:
#   { "build": "...",
#     "spells": { "<spell>": { "line": skill line, "low": yellow from, "high": grey from, "auto": comes with the
#                              skill, "season": true (a Season of Discovery category),
#                              "reagents": [[item, count], ...], "makes": [item, count] } },
#     "items":  { "<recipe item>": { "name", "bind": "pickup"|"equip"|"use"|"none", "spell": what it teaches,
#                                    "unique": bool, "buy": listed price in copper, "rank": the skill it asks } },
#     "names":  { "<item>": name }   (the reagents) }
# Not shipped to players.
import csv
import io
import json
import os
import urllib.request

import source

CACHE = os.path.join(source.HERE, "pages", "research")
OUT = os.path.join(source.HERE, "client_facts.json")
BINDS = os.path.join(source.HERE, "binds.json")
WAGO = "https://wago.tools/db2/%s/csv?build=%s"
CLIENT_BUILD = "1.60.1.71091"
BIND = {0: "none", 1: "pickup", 2: "equip", 3: "use", 4: "quest"}
csv.field_size_limit(10 ** 9)


def table(name):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "%s.%s.csv" % (name, CLIENT_BUILD))
    if not os.path.exists(path):
        request = urllib.request.Request(WAGO % (name, CLIENT_BUILD), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=300) as response:
            data = response.read()
        with open(path, "wb") as out:
            out.write(data)
    with io.open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def main():
    lines = {p[2] for p in source.PROFESSIONS}
    season = {num(r["ID"]) for r in table("TradeSkillCategory") if (r.get("Name_lang") or "").upper() == "SEASON OF DISCOVERY"}
    reagents = {}
    for r in table("SpellReagents"):
        got = [[num(r["Reagent_%d" % i]), num(r["ReagentCount_%d" % i])] for i in range(8) if num(r["Reagent_%d" % i]) > 0]
        if got:
            reagents[num(r["SpellID"])] = got
    makes, learns = {}, {}
    for r in table("SpellEffect"):
        spell, effect = num(r["SpellID"]), num(r["Effect"])
        if effect == 24 and num(r["EffectItemType"]) and spell not in makes:   # create item
            makes[spell] = [num(r["EffectItemType"]), max(1, num(r["EffectBasePointsF"]))]
        elif effect == 36 and num(r["EffectTriggerSpell"]):                     # learn spell
            learns.setdefault(spell, []).append(num(r["EffectTriggerSpell"]))

    spells = {}
    for r in table("SkillLineAbility"):
        line = num(r["SkillLine"])
        if line not in lines:
            continue
        spell = num(r["Spell"])
        entry = {"line": line, "low": num(r["TrivialSkillLineRankLow"]), "high": num(r["TrivialSkillLineRankHigh"])}
        if num(r["AcquireMethod"]) in (1, 2):
            entry["auto"] = True
        if num(r["TradeSkillCategoryID"]) in season:
            entry["season"] = True
        if spell in reagents:
            entry["reagents"] = reagents[spell]
        if spell in makes:
            entry["makes"] = makes[spell]
        spells[str(spell)] = entry

    # which item teaches which of those spells: its use effect is the spell itself, or a spell that teaches it
    effect_of = {num(r["ID"]): r for r in table("ItemEffect")}
    teaches = {}
    for r in table("ItemXItemEffect"):
        e = effect_of.get(num(r["ItemEffectID"]))
        if not e:
            continue
        used = num(e["SpellID"])
        for spell in ([used] if num(e["TriggerType"]) == 6 else []) + learns.get(used, []):
            if str(spell) in spells:
                teaches.setdefault(num(r["ItemID"]), spell)

    sparse = {num(r["ID"]): r for r in table("ItemSparse")}
    wanted = set(source.formula_ids()) | set(teaches)
    items, names = {}, {}
    for item in sorted(wanted):
        row = sparse.get(item)
        if not row:
            continue
        items[str(item)] = {
            "name": row.get("Display_lang") or "", "bind": BIND.get(num(row["Bonding"]), "none"), "spell": teaches.get(item),
            "unique": num(row.get("MaxCount")) == 1, "buy": num(row.get("BuyPrice")), "rank": num(row.get("RequiredSkillRank")),
        }
    for entry in spells.values():
        for item, _ in entry.get("reagents", []):
            if item in sparse:
                names[str(item)] = sparse[item].get("Display_lang") or ""
    json.dump({"build": CLIENT_BUILD, "spells": spells, "items": items, "names": names},
              open(OUT, "w", encoding="utf-8", newline="\n"), indent=0, sort_keys=True)

    # binds.json: the client's word for every recipe item the pages name
    binds = source.load_binds()
    added, changed, absent = 0, [], []
    for item in source.formula_ids():
        client = items.get(str(item))
        if not client:
            if str(item) not in binds:
                absent.append(item)
            continue
        old = binds.get(str(item))
        new = {"bind": client["bind"], "spell": client["spell"] or (old or {}).get("spell"), "unique": client["unique"], "name": client["name"]}
        if old is None:
            added += 1
        elif old.get("bind") != new["bind"]:
            changed.append("%d %s: %s -> %s" % (item, client["name"], old.get("bind"), new["bind"]))
        binds[str(item)] = new
    json.dump(binds, open(BINDS, "w", encoding="utf-8", newline="\n"), indent=1, sort_keys=True)
    print("build %s: %d profession spells (%d under Season of Discovery), %d recipe items" % (
        CLIENT_BUILD, len(spells), sum(1 for s in spells.values() if s.get("season")), len(items)))
    print("binds.json: %d added, %d changed, %d recipe items the client has no row for %s" % (added, len(changed), len(absent), absent[:10]))
    for line in changed:
        print("   " + line)


main()
