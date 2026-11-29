-- AKForeverRecipes core: namespace, safe calls, event dispatch, message bus, saved variables, session
-- log and slash commands.
--
-- The mission of this addon family, built for the WoW: Forever game mode: minimalistic UI additions that
-- bring out the utility Blizzard's UI does not give - minimal in nature, no Lua errors, always smooth. So:
-- nothing runs on a timer of its own, every entry point goes through ns.SafeCall, and every error is kept
-- for /akr diag.
--
-- What this addon is for: Blizzard's profession windows list the recipes you have. This addon knows every
-- recipe of every crafting profession, which of them each of your characters has, and where the rest come
-- from.
--
-- House rules: it only READS - the client's answer to "is this recipe learned", the profession skills, a
-- merchant's wares while their window is open. Nothing of Blizzard's is hooked, re-parented or hidden; the
-- window is ours alone; whatever the client hands over may be a secret value and is checked before it is
-- looked at.
local ADDON_NAME, ns = ...

ns.name = ADDON_NAME

local getMetadata = (C_AddOns and C_AddOns.GetAddOnMetadata) or GetAddOnMetadata
ns.version = (getMetadata and getMetadata(ADDON_NAME, "Version")) or "dev"
if string.find(ns.version, "@", 1, true) then
    ns.version = "dev" -- a working copy: the packager has not replaced the @project-version@ token
end
ns.version = (string.gsub(ns.version, "^v", ""))

local PRINT_PREFIX = "|cffffb347AKForeverRecipes|r: "

function ns:Print(...)
    local parts = {}
    for i = 1, select("#", ...) do
        parts[i] = tostring((select(i, ...)))
    end
    print(PRINT_PREFIX .. table.concat(parts, " "))
end

------------------------------------------------------------------------
-- Secret values. WoW: Forever runs the Midnight-era API, where some values handed to addons may be
-- held but not inspected.
------------------------------------------------------------------------
local issecret = type(issecretvalue) == "function" and issecretvalue or nil

function ns.IsSecret(value)
    if issecret then
        return issecret(value) and true or false
    end
    return false
end

function ns.AnySecret(...)
    for i = 1, select("#", ...) do
        if ns.IsSecret((select(i, ...))) then
            return true
        end
    end
    return false
end

-- The results of a getter as a list - or nil when the call failed or any result is secret.
function ns.Readable(fn, ...)
    if type(fn) ~= "function" then
        return nil
    end
    local ok, a, b, c, d, e, f = pcall(fn, ...)
    if not ok or ns.AnySecret(a, b, c, d, e, f) then
        return nil
    end
    return { a, b, c, d, e, f }
end

-- A string the addon may look at: not nil, not empty, not a secret value.
function ns.ReadableString(value)
    if ns.IsSecret(value) or type(value) ~= "string" or value == "" then
        return nil
    end
    return value
end

-- A number the addon may look at.
function ns.ReadableNumber(value)
    if ns.IsSecret(value) or type(value) ~= "number" then
        return nil
    end
    return value
end

------------------------------------------------------------------------
-- Safe calls: every distinct error is kept for /akr diag.
------------------------------------------------------------------------
ns.errors = {}

local function onError(err)
    err = tostring(err)
    local seen = ns.errors[err]
    ns.errors[err] = (seen or 0) + 1
    if not seen then
        local handler = geterrorhandler and geterrorhandler()
        if handler then
            handler(err)
        end
    end
    return err
end

function ns.SafeCall(fn, ...)
    return xpcall(fn, onError, ...)
end

------------------------------------------------------------------------
-- Session log (ring buffer), saved with /akr diag and on logout
------------------------------------------------------------------------
local LOG_MAX = 80
ns.sessionLog = {}

function ns:Log(kind, data)
    local log = ns.sessionLog
    log[#log + 1] = {
        t = math.floor(GetTime() * 1000) / 1000,
        k = kind,
        d = data,
    }
    if #log > LOG_MAX then
        table.remove(log, 1)
    end
end

------------------------------------------------------------------------
-- Internal message bus
------------------------------------------------------------------------
local listeners = {}

function ns:Listen(message, fn)
    listeners[message] = listeners[message] or {}
    table.insert(listeners[message], fn)
end

function ns:Fire(message, ...)
    local list = listeners[message]
    if not list then
        return
    end
    for i = 1, #list do
        ns.SafeCall(list[i], ...)
    end
end

------------------------------------------------------------------------
-- Game events: one frame, handlers per event, every handler in a SafeCall
------------------------------------------------------------------------
local eventFrame = CreateFrame("Frame")
local eventHandlers = {}
ns.unknownEvents = {}

eventFrame:SetScript("OnEvent", function(_, event, ...)
    local list = eventHandlers[event]
    if not list then
        return
    end
    for i = 1, #list do
        ns.SafeCall(list[i], event, ...)
    end
end)

function ns:On(event, fn)
    if not eventHandlers[event] then
        eventHandlers[event] = {}
        if not pcall(eventFrame.RegisterEvent, eventFrame, event) then
            ns.unknownEvents[event] = true
        end
    end
    table.insert(eventHandlers[event], fn)
end

-- "Interface action failed because of an AddOn": whoever is named, it is written down (every addon hears
-- the event for every addon).
ns.blockedActions = {}
for _, event in ipairs({ "ADDON_ACTION_BLOCKED", "ADDON_ACTION_FORBIDDEN" }) do
    ns:On(event, function(_, addonName, functionName)
        local entry = {
            event = event,
            addon = ns.ReadableString(addonName) or "?",
            fn = ns.ReadableString(functionName) or "?",
            combat = type(InCombatLockdown) == "function" and InCombatLockdown() and true or false,
        }
        entry.ours = entry.addon == ADDON_NAME
        if #ns.blockedActions < 20 then
            ns.blockedActions[#ns.blockedActions + 1] = entry
        end
        ns:Log("action_blocked", entry)
    end)
end

------------------------------------------------------------------------
-- Saved variables: ONE account-wide table. What a character has learned lives under
-- db.chars["First Last - Realm"] (or "First Last": profileKey), so that any character's recipes can be
-- read from any other; what merchants were seen to sell is account-wide. The account-wide part is bound
-- at ADDON_LOADED, the character's profile at PLAYER_LOGIN, when the client knows the name (bindProfile).
------------------------------------------------------------------------
local OPTION_DEFAULTS = {
    filter = "missing", -- what the window lists: "missing" | "all" | "known"
    tooltip = true,     -- a recipe item's tooltip: which of your characters can use it
}

local function squeezeRealm(realm)
    return (string.gsub(realm, "[%s%-]", ""))
end

local readable = ns.ReadableString

local function realmName()
    local realm = GetNormalizedRealmName and readable(GetNormalizedRealmName())
    if not realm and GetRealmName then
        realm = readable(GetRealmName())
        realm = realm and squeezeRealm(realm)
    end
    return realm
end

-- What the client answered for a name or a realm, for the report: never the value itself.
local function answered(value)
    if ns.IsSecret(value) then
        return "secret"
    elseif value == nil then
        return "nil"
    elseif value == "" then
        return "empty"
    end
    return type(value)
end

-- The character's full name ("First Last") and the realm, each nil when the client does not give it. On
-- WoW: Forever UnitFullName("player") answers the first name and the SURNAME (where other clients put the
-- realm): whatever sits in the second slot and is not the realm is the surname. The realm is NOT part of
-- who a character is here: since 2026-11-23 the client names none at all for characters it named one for
-- the day before - and the surname, taken for the realm then, began a second profile ("Purr - Gola"
-- beside "Purr Gola - Realm").
local function characterName()
    local name, slot
    if UnitFullName then
        name, slot = UnitFullName("player")
    end
    name = readable(name) or (UnitName and readable((UnitName("player"))))
    if not name then
        return nil
    end
    local realm = realmName()
    slot = readable(slot)
    if slot and not (realm and squeezeRealm(slot) == realm) then
        name = name .. " " .. slot
    end
    return name, realm
end

local function nameOf(key)
    return string.match(key, "^(.-) %- ") or key
end

local function realmOf(key)
    return string.match(key, " %- (.+)$")
end

-- The key a character was filed under on the days the game named no realm: "First - Last", the surname
-- where the realm goes. Nil for a character without a surname. (Guild.lua asks it for guildmates too.)
function ns.StrayKey(key)
    local first, last = string.match(nameOf(key), "^(%S+) (.+)$")
    local stray = first and (first .. " - " .. squeezeRealm(last)) or nil
    return stray ~= key and stray or nil
end

-- The key of a character's profile: the one it has - under the realm the client names, under no realm,
-- or under whatever realm it was saved with - and only for a character never seen a new one,
-- "First Last - Realm", or "First Last" while the client names no realm. One name, one profile.
local function profileKey(chars, name, realm)
    local exact = realm and (name .. " - " .. realm) or nil
    if exact and type(chars[exact]) == "table" then
        return exact
    end
    if type(chars[name]) == "table" then
        return name
    end
    local found
    for key, profile in pairs(chars) do
        if type(profile) == "table" and realmOf(key) and nameOf(key) == name and (not found or key < found) then
            found = key
        end
    end
    return found or exact or name
end

-- Missing values in `target` are filled from `source`, down into nested tables.
local function fillGaps(target, source)
    for field, value in pairs(source) do
        local existing = target[field]
        if existing == nil then
            target[field] = value
        elseif type(existing) == "table" and type(value) == "table" then
            fillGaps(existing, value)
        end
    end
end

-- Two profiles of one character become one. What the later scan read wins (skills, professions,
-- standings, level); a recipe keeps the earliest moment it was seen learned; of a cooldown the reading
-- taken last; settings and what was hidden stay the long-standing profile's, the other fills their gaps.
local KEEP = { options = true, hidden = true, cooldownsHidden = true }

local function mergeProfile(into, from)
    local later = (tonumber(from.scannedAt) or 0) > (tonumber(into.scannedAt) or 0)
    for field, value in pairs(from) do
        local had = into[field]
        if had == nil then
            into[field] = value
        elseif field == "learned" and type(had) == "table" and type(value) == "table" then
            for spell, at in pairs(value) do
                local mine = had[spell]
                if mine == nil or (type(mine) == "number" and type(at) == "number" and at < mine) then
                    had[spell] = at
                end
            end
        elseif field == "cooldowns" and type(had) == "table" and type(value) == "table" then
            for id, reading in pairs(value) do
                local mine = had[id]
                if type(mine) ~= "table" or (type(reading) == "table" and (tonumber(reading.at) or 0) > (tonumber(mine.at) or 0)) then
                    had[id] = reading
                end
            end
        elseif KEEP[field] then
            if type(had) == "table" and type(value) == "table" then
                fillGaps(had, value)
            end
        elseif later then
            into[field] = value
        end
    end
end

-- The strays of the days without a realm: a profile under "First - Last" (the surname where the realm
-- goes) beside the profile of "First Last" is that character's, and is folded into it - for every
-- character of the account, logged in or not. The guild's remembered characters, filed under the same
-- surname-as-realm, go back into the guild's one store. Gives the keys that were folded.
local function foldStrays(db)
    local chars = db.chars
    local pairsFound = {}
    for key, profile in pairs(chars) do
        local stray = ns.StrayKey(key)
        if stray and type(profile) == "table" and type(chars[stray]) == "table" then
            pairsFound[#pairsFound + 1] = { key = key, stray = stray }
        end
    end
    table.sort(pairsFound, function(a, b) return a.key < b.key end)
    local folded = {}
    for _, pair in ipairs(pairsFound) do
        local stray = chars[pair.stray]
        if type(stray) == "table" then -- two profiles of one name: the first takes it
            mergeProfile(chars[pair.key], stray)
            chars[pair.stray] = nil
            folded[#folded + 1] = pair.stray
            local strayRealm, realm = realmOf(pair.stray), realmOf(pair.key) or "?"
            for guildKey, store in pairs(type(db.guilds) == "table" and db.guilds or {}) do
                if realmOf(guildKey) == strayRealm and realm ~= strayRealm and type(store) == "table" then
                    local homeKey = nameOf(guildKey) .. " - " .. realm
                    local home = db.guilds[homeKey]
                    if type(home) ~= "table" then
                        db.guilds[homeKey] = store
                    else
                        home.chars = type(home.chars) == "table" and home.chars or {}
                        for member, entry in pairs(type(store.chars) == "table" and store.chars or {}) do
                            local had = home.chars[member]
                            if type(had) ~= "table" or (type(entry) == "table" and (tonumber(entry.at) or 0) > (tonumber(had.at) or 0)) then
                                home.chars[member] = entry
                            end
                        end
                    end
                    db.guilds[guildKey] = nil
                end
            end
        end
    end
    -- a stray of your own that a guild or a friend's list remembers is not somebody else
    for _, strayKey in ipairs(folded) do
        for _, store in pairs(type(db.guilds) == "table" and db.guilds or {}) do
            if type(store) == "table" and type(store.chars) == "table" then
                store.chars[strayKey] = nil
            end
        end
    end
    return folded
end

local function bindProfile()
    local name, realm = characterName()
    local told = {
        realm = realm or false,
        normalized = answered(GetNormalizedRealmName and GetNormalizedRealmName()),
        realmName = answered(GetRealmName and GetRealmName()),
    }
    if not name then
        told.key, told.note = false, "the client did not give the character's name at login"
        ns:Log("profile", told)
        return
    end
    local chars = ns.db.chars
    local key = profileKey(chars, name, realm)
    local cdb = chars[key]
    if type(cdb) ~= "table" then
        cdb = {}
        chars[key] = cdb
    end
    told.key, told.adopted = key, foldStrays(ns.db)
    if ns.cdb and ns.cdb ~= cdb then
        fillGaps(cdb, ns.cdb)
    end
    cdb.options = cdb.options or {}
    cdb.learned = cdb.learned or {} -- [recipe spell id] = when the client first said it is learned
    cdb.skills = cdb.skills or {}   -- [profession key] = { skill, max }
    cdb.profs = cdb.profs or {}     -- [profession key] = true: the professions this character has
    ns.characterKey, ns.cdb = key, cdb
    ns:Log("profile", told)
end

local function initDB()
    if type(AKForeverRecipesDB) ~= "table" then
        AKForeverRecipesDB = {}
        ns.savedStateSource = "none (first run, or the client did not load it)"
    else
        ns.savedStateSource = "client"
    end
    local db = AKForeverRecipesDB

    -- schema 1 was the cooking-only build: one skill per character, every learned recipe a cooking recipe
    if (db.schema or 2) < 2 then
        for _, cdb in pairs(type(db.chars) == "table" and db.chars or {}) do
            if type(cdb) == "table" then
                cdb.skills, cdb.profs = cdb.skills or {}, cdb.profs or {}
                if type(cdb.skill) == "number" then
                    cdb.skills.cooking = cdb.skills.cooking or { skill = cdb.skill, max = cdb.skillMax }
                end
                if type(cdb.skill) == "number" or (type(cdb.learned) == "table" and next(cdb.learned) ~= nil) then
                    cdb.profs.cooking = true
                end
                cdb.skill, cdb.skillMax = nil, nil
            end
        end
    end
    db.schema = 2
    db.loads = (db.loads or 0) + 1
    db.chars = db.chars or {}
    db.vendors = db.vendors or {} -- [recipe item id] = { [npc name] = { zone, price, side, at } }: recipes seen in a merchant's window
    db.trainerCosts = db.trainerCosts or {} -- [recipe spell id] = { cost, at }: what a trainer's own window asked for it

    ns.db = db
    ns.cdb = { options = {}, learned = {}, skills = {}, profs = {} } -- a stand-in until bindProfile, at PLAYER_LOGIN
end

function ns:GetOption(key)
    local options = ns.cdb and ns.cdb.options
    local value = options and options[key]
    if value == nil then
        return OPTION_DEFAULTS[key]
    end
    return value
end

function ns:SetOption(key, value)
    ns.cdb.options[key] = value
    ns:Fire("OPTION_CHANGED", key, value)
end

------------------------------------------------------------------------
-- Slash commands: modules register their own sub-commands; '/akr' alone opens the window
------------------------------------------------------------------------
local commands, commandOrder = {}, {}

function ns:RegisterCommand(name, help, fn)
    commands[name] = { help = help, fn = fn }
    commandOrder[#commandOrder + 1] = name
end

SLASH_AKFOREVERRECIPES1 = "/akforeverrecipes"
SLASH_AKFOREVERRECIPES2 = "/akr"
SLASH_AKFOREVERRECIPES3 = "/recipes"
SlashCmdList["AKFOREVERRECIPES"] = function(message)
    local name, rest = string.match(message or "", "^%s*(%S*)%s*(.-)%s*$")
    local command = commands[string.lower(name or "")]
    if command then
        ns.SafeCall(command.fn, rest or "")
        return
    end
    if (name or "") == "" and ns.Window then
        ns.SafeCall(ns.Window.Toggle, ns.Window)
        return
    end
    ns:Print("v" .. ns.version .. " commands:")
    for _, commandName in ipairs(commandOrder) do
        print("   |cffffd100/akr " .. commandName .. "|r - " .. commands[commandName].help)
    end
end

------------------------------------------------------------------------
-- Lifecycle
------------------------------------------------------------------------
ns:On("ADDON_LOADED", function(_, addonName)
    if addonName ~= ADDON_NAME then
        return
    end
    initDB()
end)

ns:On("PLAYER_LOGIN", function()
    bindProfile()
    ns:Log("login", {
        version = ns.version,
        character = ns.characterKey,
        loads = ns.db and ns.db.loads,
        savedState = ns.savedStateSource,
    })
    ns:Fire("LOGIN")
end)
