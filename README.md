# AKForeverRecipes

For **World of Warcraft: Forever** (1.60.1, Interface 16001). Every recipe of every crafting profession:
which ones each of your characters has, and where the rest come from - the trainer, the vendor and their
price, the quest, the creature that drops it - and whether the recipe is BoP or BoE.

Install: CurseForge, Wago, or the zip from the GitHub release into `Interface\AddOns\AKForeverRecipes`.

*Part of a small family of addons built for the WoW: Forever game mode, with one mission: minimalistic UI
additions that bring out the utility Blizzard's UI does not give - minimal in nature, no Lua errors, always
smooth.*

## What it does

Blizzard's profession windows list the recipes you already have. This is the rest.

**`/akr`** (or `/recipes`) opens the window:

- a **tab for every profession** - Alchemy, Blacksmithing, Enchanting, Engineering, Leatherworking,
  Tailoring, Cooking, First Aid, Mining (smelting): about 2,190 recipes in all - the character's own first,
  the ones it does not have dimmed;
- each recipe is a **card**, like an achievement: icon, name, what it is or does, the first way to get it,
  and the skill it needs as a large number - green when you have it, gold-rimmed when your skill can learn
  it now, grey when not yet, red when nobody has written down a source;
- **tags** at the right of each name: **Trainer / Vendor / Quest / Drop / Crafted** for the kind of source,
  and **BoP** (the recipe binds when picked up - the crafter has to get it) or **BoE** (it does not bind -
  mail it to an alt, buy it at auction); a recipe that needs a **reputation** carries the standing as a tag
  (**Friendly / Honored / Revered / Exalted**) and names the faction - a faction's vendor goes by the
  faction's name in place of "Vendor", on the tag ("Cenarion Circle  Revered") and on the source line
  ("Cenarion Circle: Mishta, Silithus - needs Revered") - and, opened, says "Requires Cenarion Circle -
  Revered" - with
  the character's own standing against it: the tag turns green when it has the standing and orange when
  not, a recipe whose skill is there but whose standing is not has no gold rim, and the card says how
  much reputation is still to earn: "Cenarion Circle: Mishta, Silithus - 8,800 rep to Revered" on its
  line, "8,800 reputation to go" when opened;
- a click opens a card downwards, in place of its two summary lines: what the made thing gives, a line
  per stat; the skill it needs and until when it gives skill; then every way to get it - each vendor with
  zone and price (or Merchant's Favor), the quest, the creatures that drop it with their chance;
- the opened card also lists the **reagents**, with how many of each you have (bank included) and how
  many crafts that is enough for; the search finds recipes by reagent too (`linen cloth`);
- hovering a card shows the made item's own tooltip;
- a **Shift-click** on a card links what it makes into chat, a **Shift-right-click** the recipe item that
  teaches it (the pattern, plans, formula ...) - into the chat line you have open, or a new one;
- the **first card of every profession is its training**: the next rank - Journeyman, Expert, Artisan - and
  where your faction learns it (trainers, the book and who sells it, the quest - with the items the quest
  wants brought and how many you have, as for Artisan Cooking), and the specializations of Blacksmithing,
  Engineering and Leatherworking, each with its quest and what that quest wants brought;
- a **right-click** (or the Hide button of an opened card) hides a recipe you do not care about from that
  character's lists and counts; the **Hidden** list brings it back;
- **Missing / All / Known / Hidden** choose what is listed; the box searches names, zones, NPCs and quests (its X empties it), and the
  tags' own words (`bop`, `boe`, `quest`, `vendor`, `drop`, `trainer`), and `rep`, a faction or a standing
  for the recipes that need a reputation;
- the name button at the bottom walks through **your other characters**: every character's recipes are
  kept when you log it in, and an opened card says which of your characters with that profession have the
  recipe and which still miss it.

A recipe only the other faction's vendors sell or quests reward is listed under that faction's name
("Alliance vendor: Kendor Kabonka, Stormwind City", tag **Alliance** or **Horde**) when its recipe item does
not bind: somebody of that faction can trade or auction it. One whose recipe item binds when picked up, and
a faction's own recipe, are left out - "missing" stays a list of what your character can get.

## Your guild

Everyone in your guild who has AKForeverRecipes shares the recipes of all their characters. A card says who
in the guild can make it - up to three names, or how many when more do - a recipe you are missing that the
guild knows is tagged **Guild**, and an opened card lists everyone with their skill and whether they are
online (or when they were last seen). Guildmates' recipes are remembered while they are offline; somebody
who leaves the guild is dropped. It talks over hidden addon messages to your guild, a message a second at
most, and only sends a character when a guildmate's copy is out of date. `/akr guild` lists who shares;
`/akr share off` stops both sharing and seeing (`/akr share on` turns it back on).

**Somebody listed with a profession they don't have?** The list says what their own copy of the addon tells
it, and an old copy goes on naming a profession its player gave up. **Wrong?** beside their name on an
opened card takes that profession of theirs off your lists - on your screen only, nobody is told - and
**Show** on the same card brings it back. A mark ends by itself when their skill changes. `/akr wrong` lists
what you marked. (The same button is beside a friend's name.)

**Who can use a recipe that drops.** Hover a recipe item - in the loot window, a roll, your bags, a merchant
or a chat link - and its tooltip lists your characters on the realm with that profession: who can learn it
now, who needs more skill (and how much), who already knows it - and, for a recipe that needs a reputation,
who lacks the standing and how much reputation is still to earn ("needs Cenarion Circle Revered (8,800 to
go)"). `/akr tooltip off` turns it off.

## Lockpicking

A rogue gets a **Lockpicking** tab next to its professions: every lockbox, junkbox, fished chest, footlocker,
dungeon chest and door, in the order of the skill it needs, with where to find it, the key that opens a door
instead, and whether this rogue can open it now. The skills are Classic's (Forever has published none) unless
the game's own tooltip names one - the card says which.

## Cooldowns

Cooldowns are not a profession, so they are not one of the tabs: they have **a row of their own** under
the tabs, always in view - "Cooldowns: 1 ready - next Transmute (Purr Gola) 5h". A click on the row opens
them all as cards, a second click goes back to where you were. They are the crafts that can only be made
every so often, for every character of the account at once: the **Transmute** cooldown (one for all transmutes: 23 hours, 47 for Arcanite and
Legionite), **Transmute: Iron to Gold** and **Mithril to Truesilver** (an hour each, on their own),
**Mooncloth** (3 days 23 hours) and **Refined Deeprock Salt** (the Salt Shaker, 2 days 23 hours - for
whoever owns one). Ready ones first, then the soonest; a card says "Ready" or "Ready in 14h 20m", and
opened, which crafts start it and for how long. The row appears once a character of yours has one of them.

- A cooldown is read on the character that has it - at login and whenever the game says a cooldown moved -
  and kept as the moment it is over, so your other characters show the time left without being logged in.
  A character that has not logged in since this was added reads "Not read yet".
- At login, one chat line when a long cooldown is ready on any character: "Ready: Transmute (Purr Gola),
  Mooncloth (Purr Smith)". `/akr cd notice off` silences it. The one-hour bars are not named.
- A right-click hides a cooldown of a character you do not care about (the Hidden list brings it back): it
  leaves the row, the cards, the login line and `/akr cd`.
- `/akr cd` prints the list to chat.

The lengths come from the game client's own spell tables (`tools/gen_cooldowns.py`, build 1.60.1.70938;
checked again on 2026-11-18 against build 1.60.1.70959 and the hotfixes the client had received: no
change - Arcanite and Legionite are 47 hours each, on the one cooldown every transmute shares).

The time left is always the game's own answer, and each transmute is asked for by itself. While they all
answer the same they are one **Transmute** card. Where the game answers for them separately - Arcanite on
cooldown while Legionite is ready - each time gets its own card ("Transmute: Arcanite", "Transmute:
Legionite, Air to Fire"), and `/akr diag` records it (`cooldowns.raw.transmute.disagree`).

## Your friends

Friends who have AKForeverRecipes share the same way - your in-game friends list (hidden whispers, while they
are online) and Battle.net friends in the game. Only people on your friends list get yours, and only theirs
are taken. An opened card lists them under **Your friends**, a recipe you are missing that a friend knows is
tagged **Friend**, and somebody who is both a friend and in your guild shows under the guild. `/akr friends`
lists who shares; `/akr share off` covers friends too.

`/akr find <recipe, place or NPC>` searches every profession and prints to chat. `/akr diag` saves a report
into the settings file.

## Recipes without a source

About 25 recipes - most of them new in Forever - have no source anywhere we could look (see "The data"). When any of
your characters opens a merchant's window that sells a recipe of a profession somebody on your account has, the merchant, the zone
and the price are written down and shown from then on, for every character of that faction.

## How it knows what you have

It asks the client, recipe by recipe, about the professions the character has - at login and whenever a
trade skill window opens or changes; a recipe learned while you play is heard at once. Refresh asks about
every profession. A profession's skill and its cap come from the professions book (then the skill window's
list, then the trade skill call), so a new rank shows from login on. The standing with the nine factions a
recipe can ask for is read at login and whenever a standing moves, and kept per character, so an alt's shows
without logging it in again. It only reads: nothing of Blizzard's is hooked, moved or hidden. The recipe tables of a
profession are only built in memory when a character of yours has it.

## The data

The files under `Data\` are generated by `tools/gen_data.py` from the profession pages of
[foreverchanges.pro](https://foreverchanges.pro/professions) (read 2026-12-15); how each recipe item binds
comes from the client's own tables (`tools/client.py`). A few sources are Classic's and marked "not
confirmed for Forever yet" in the window. Recipes with no recipe item that Forever added are shown as
"Probably any trainer" until a trainer's list was read with them in it.

Not every trainer teaches every recipe: a city's trainer lacks the last ones, which only the Master
trainers have (in Enchanting, most of them). Those recipes name the trainers who do teach them, from what
Wowhead's Forever pages say each trainer teaches (`tools/trainer_teachers.json`, read 2026-11-18, with what
was and was not read). First Aid's three top bandages name Classic's Triage doctors and say so.

For the recipes those pages give no source for, `tools/research.py` asks five more places and keeps what it
finds, with where it found it, in `tools/found_sources.json`: ForeverChanges' quest pages (quest rewards) and
dungeon pages (boss loot), its Merchant's Favor lists, the installed QuestieDB Forever database (drops,
vendors, chests), Wowhead's Forever recipe lists, and the client's own skill tables through wago.tools (the
spell ids of 43 enchants, and the recipes that come by themselves with a skill). Each place is first
measured against the recipes whose source is known; all agreed 97% of the time or better. As read on
2026-12-15 the pages leave 303 recipes without a source and 261 of them got one here (Wowhead was read
again on 2026-11-16, 2026-12-10 and 2026-12-15 - mostly one or two drops seen, so a drop chance is shown only where
enough were counted); a card opened on such a recipe says "Source found in Questie" or "in Wowhead". A
recipe that is fished up says where ("Fished in Mount Hyjal").

What no list says is written by hand, each with where it was read: `OVERRIDES` in `gen_data.py` (the Winter
Veil stalls, the letters of the legendary staff, recipe items the pages have wrong) and
`tools/extra_recipes.json` (recipes the pages do not list). A recipe whose item nobody can get, but which a
trainer's list or price names, is shown as the trainers'.

The patterns of the raids opened on 2026-12-09 (Barrow Deeps, Hyjal Summit) are on no page of
ForeverChanges and in no Questie database yet: their sources are Wowhead's lists of 2026-12-15.

## Development

```
lua tests/run.lua
```

Scenario tests against a stand-in for the client (`tests/wowmock.lua`), Lua 5.4 with the game's 5.1 table
library.

MIT licensed.
