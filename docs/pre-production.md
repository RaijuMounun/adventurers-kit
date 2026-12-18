# Adventurer's Kit: vision, scope and architecture

Status: **approved by the GM** (2026-12-16). Revised 2026-12-18: digital dice are the default (the table has no physical dice); adventure module added as v0.2 (ADR-11 to ADR-13); 2024 Player's Handbook content goes to a private local pack (ADR-7b).

## 1. Vision

A small, fast companion for one in-person D&D 5e table. The GM runs it on a PC, the players open it in their phone's browser over the home Wi-Fi. Everything a player or the GM needs during play is one tap away, explained in plain Turkish, with official 5e terms kept in English.

It replaces the parts of D&D Beyond and Foundry this table actually uses (character numbers, resources, rests, check rolls, rule text) and nothing else. From v0.2 it also runs the adventure at the table: worlds, NPCs, places and factions, facts the GM reveals to the players' phones as they learn them, and reminders that fit where the party is. Worlds and adventures are reusable and shareable, so other GMs (a friend of the GM's already writes adventures) can use it too. No maps, no accounts, no internet, no rulebook reading.

**Success looks like:** a whole session played with the app open, the GM never looking up a rule or a modifier, no player asking "what does this feature do?", and no argument about how much HP someone has.

## 2. Users and roles

| Role | Device | Can do |
| :- | :- | :- |
| **GM** | PC, browser tab on `localhost` | Everything: edit characters, change HP, conditions and resources, give Short/Long Rests, unlock level-ups and approve them, send roll requests, undo. |
| **Player** (4) | Phone browser, joins by QR code | See their own sheet live, open any rule text, roll dice, answer roll requests, **use** their own features and spells, make their level-up choices. |

**The trust rule (server-authoritative):** the real numbers live only on the GM's PC. A phone sends requests, never values.

- **Spending is the player's, restoring is the GM's.** A player can spend a spell slot or a feature use on their own (spending never helps them cheat). The GM gets a notice and can undo it with one tap. Anything that *raises* a number (HP, slots, Hit Dice, rests, level) comes only from the GM.
- **Digital dice are the default and are rolled on the server,** not on the phone, so a result cannot be faked with browser dev tools. The table has no physical dice, so rolling never leaves the app. Typing a physical result stays as an option, and the log marks it "fiziksel".

## 3. Why build it instead of using an existing tool

Honest comparison:

| Option | Good | Why not enough here |
| :- | :- | :- |
| D&D Beyond (free tier) | Sheets, dice, campaign view, phones | English only, every player needs an account, free content limited, does not know the house rules, heavy UI. |
| Dicecloud | Free, open source, fully customizable | As complex to set up as Foundry. |
| Foundry VTT | Powerful | Paid, built for maps and remote play, far too much. |
| Obsidian sheets (current) | Zero code, already written | No live sync, no rest buttons, no roll requests, the GM does all the bookkeeping. |

No existing tool combines Turkish rule text, these house rules, one-tap rests and GM-controlled sync. It is also a good learning project: a real-time client/server app with Rust, WebSockets, a typed web front end and a tested rules engine. **Verdict: worth building, if the MVP stays small.**

## 4. Scope

The rules come only from `trpg/TRPG/Rules/` (House Rules, Species and Backgrounds, class notes). The app mirrors them. It never adds a rule the house rules do not have. Levels 1-5 (the house-rules maximum). Content is added only for the classes the players actually pick.

### MVP (v0.1): what the first played session needs

1. **Party screen (GM):** one card per character with HP, temp HP, conditions, spell slots, feature uses and Hit Dice. Quick +/− controls.
2. **Short Rest / Long Rest:** one button each, per character or for the whole party. Each resource recharges by its own rule (Short-Rest features, Warlock slots on a Short Rest, everything on a Long Rest). On a Short Rest a player can spend Hit Dice (rolled on the server, Constitution modifier added), and the GM confirms.
3. **Rule text in Turkish:** tapping any feature, spell, condition, action or skill opens its explanation, on both screens.
4. **Player screen:** join by QR code or URL, pick a character, enter its PIN. A live sheet that is read-only for values, mobile first, and searchable.
5. **Use buttons:** a player taps a feature or spell ("Invisibility kullan"). The slot or use is spent, and the GM sees a notice with an undo button.
6. **Dice:** a free roller for players (d4-d20, Advantage/Disadvantage), with results visible to the GM.
7. **Roll requests:** the GM picks one, several or all players and a check (skill, ability, saving throw, attack, optional DC). Each player gets a prompt and rolls digitally or enters a physical result. The total, with the right modifier and proficiency, appears on the GM screen.
8. **Level-up:** the GM unlocks the next level for a character. The player goes through the steps on the phone: HP (fixed number or roll), the new features (shown with their Turkish text), choices where the level has them (subclass at 3, ASI or feat at 4, new prepared spells). The GM approves, then the sheet updates.
9. **Character entry (GM):** a form for the choices on the paper sheet (class, species, background, ability scores, proficiencies, equipment, spells). The app derives every number (modifiers, AC, saves, attack lines, spell DC).
10. **Session log and undo:** every change is recorded. The GM can undo recent actions.
11. **Save:** automatic, to a file on the GM's PC outside the repo, with rolling backups. Works with no internet.

### v0.2: adventure module

The app reads adventures written as folders (ADR-11) and runs them at the table.

1. **Worlds, adventures, campaigns.** A *world* holds the lasting lore (places, NPCs, factions). An *adventure* is a playable story set in a world. A *campaign* is one group playing one adventure: its characters, its log, and what it has revealed. The same adventure can be played again by another group, or by the same GM with new characters.
2. **GM adventure screen:** browse and search NPCs, locations, factions, scenes and clues. Each entry is shown with its GM-only and player-facing parts kept apart.
3. **Reveal to players:** every *fact* (a piece of knowledge about an NPC, place or faction) has a switch. When the GM turns it on, it appears in the players' **"Bildiklerimiz"** (what we know) tab, grouped by person, place and faction. The GM can also reveal a whole entry's player-facing summary.
4. **Quick add during play:** the GM types a new fact or note mid-session ("the innkeeper is the smuggler's brother"), optionally revealed at once. It is written back to the adventure folder, so it also shows in Obsidian.
5. **Party location:** the GM sets where the party is. The players see the place's player-facing description.

### v0.3: context helper

When the party enters a location, the GM screen shows a short helper panel:

- the location's encounters (with monster stat blocks from the GM Cheat Sheet),
- suggested checks with DCs written in the adventure (e.g. Survival DC 12 to find the trail),
- **party abilities that fit:** features and spells tagged with the same environment tags as the place (`orman`, `hayvan`, `karanlık`, `su`...), e.g. "Speak with Animals (Ayşe) burada işe yarayabilir".

Tags live in the content files (spells, features) and in the location's frontmatter, so the helper needs no AI and no extra writing at the table.

### Later (in rough order)

- Initiative and turn tracker; export the session log to the Obsidian session note (`Sessions/YYYY-MM-DD.md`).
- Character creation wizard (players build at session zero); import a character from its Obsidian note.
- **In-app adventure editor, two-way with the folder** (the long-term goal): write and edit worlds and adventures fully inside the app, while the folder stays the storage format, so Obsidian and the app can both edit the same adventure. Built on ADR-11, so no migration is needed.
- Sharing: export or import a world or adventure as a zip of its folder.
- Tauri desktop wrapper for the GM (a window instead of a browser tab, tray icon), using the same UI.
- Notes and inventory editing by players (as requests).

### Out of scope

Maps and tokens, remote or online play, accounts, cloud sync, homebrew rules editors, any rules beyond the house rules, Player's Handbook text in the public repo (it lives only in the local content pack, ADR-7b).

## 5. Architecture decisions

Short ADR (Architecture Decision Record) entries: decision, why, rejected alternatives.

**ADR-1. Local host, browser clients.** One process on the GM's PC is the server. The GM uses `http://localhost:PORT`, phones use `http://<pc-lan-ip>:PORT`, shown as a QR code. *Why:* nothing to install on phones, works offline on home Wi-Fi. *Rejected:* native mobile apps (install friction, two platforms), cloud backend (needs internet, accounts, hosting).

**ADR-2. Server-authoritative state with commands and events.** Clients send *commands* (`SpendSlot`, `RequestRoll`, `LongRest`). The server checks the sender's role and the rule, applies it, appends an *event* to the log and broadcasts the new state. *Why:* anti-cheat by design (see the trust rule), one source of truth, and undo plus the session log come for free from the event log. *Rejected:* clients editing shared state (needs conflict resolution, trusts phones).

**ADR-3. Rust server: axum + tokio, WebSocket.** HTTP serves the front end and a few REST endpoints (join, PIN). One WebSocket per client carries commands and state updates. *Why:* Rust is installed and is a learning goal, it builds to a single fast `.exe`, and its strong types suit a rules engine. *Rejected:* Node (no single binary, no Rust practice), Python (weaker typing, slower to scale the UI side), Dart server (only made sense with Flutter).

**ADR-4. Front end: Svelte 5 + TypeScript, built by Vite as a static SPA, embedded in the binary.** A single-page app (no server-side rendering). The Rust binary embeds the built files (e.g. `rust-embed`), so the release is one `.exe`. Mobile first for players, wide layout for the GM. *Why:* real HTML text (search, selection, smooth native scrolling), small bundles and fast load on phones, less boilerplate than React. *Rejected:* Flutter web (canvas rendering: slow first load, poor text search and scrolling for a text-heavy app), React (fine, but more code for the same result), SvelteKit with SSR (no need for a Node server).

**ADR-5. One source of truth for types.** Rust structs for state, commands and events generate TypeScript types (`ts-rs` or `specta`). *Why:* models are written once, and a server change that breaks the UI fails at compile time.

**ADR-6. Rules engine as a pure Rust crate (`rules`).** Derived numbers (modifiers, proficiency, saves, skills, AC, attack and damage lines, spell DC and attack, slots per level, HP per level, rest recharge, level-up steps) are pure functions with unit tests. Each test cites the House Rules section it checks. *Why:* the rules are the riskiest part to get wrong, and pure functions are the easiest to test. The UI only displays what the server computed.

**ADR-7. Content as data files in the repo.** Classes, features, spells, species, backgrounds, conditions, skills and actions are YAML files under `content/`, each with an English id and name, Turkish text, mechanics (uses, recharge, slot level, action type) and a source line. They are written from the trpg vault's rules notes and the SRD 5.2.1 (CC-BY 4.0, attribution in README and in the app's About screen). They are loaded and validated at startup. *Why:* content changes without code changes, it can be reviewed in diffs, and it stays consistent with the vault. *Rejected:* parsing the Obsidian notes at runtime (prose is not structured data, fragile), a database for content (overkill).

**ADR-7b. Two content layers: public SRD, private local pack.** The table's house rules use the 2024 Player's Handbook (any class, subclass, species, background, feat or spell in it), but this repo is public and must not contain the book's text. So content is loaded from two places with the same YAML schema: `content/` in the repo holds SRD 5.2.1 material only, and a **local content pack** in the user's data folder (e.g. `%APPDATA%\AdventurersKit\content\`) holds everything from the Player's Handbook (decided 2026-12-18: kept in the private trpg repo under `app-content/`, so it is versioned and backed up; the app's settings point to that folder), written as short Turkish explanations in our own words with a "PHB s. <page>" reference, never copied text. The local pack is never committed. Entries in the local pack override or extend the SRD layer by id. *Why:* the app covers every option the table uses, and the public repo stays clean. Other GMs (the friend) bring their own local pack.

**ADR-8. Campaign data outside the repo.** Characters, state and the event log are saved in one campaign file (JSON) in the user's data folder (e.g. `%APPDATA%\AdventurersKit\campaigns\<name>.json`). It is written atomically on every change, with the last N backups kept. *Why:* players' names and characters never enter the public repo, and saves survive a crash. *Rejected:* SQLite for v0.1 (a single small file is enough; revisit if the log grows large).

**ADR-9. Lightweight player identity.** A player picks their character and enters a 4-digit PIN the GM set. The browser keeps a session token so a reconnect or page refresh rejoins at once. The GM screen is accepted only from `localhost`. *Why:* stops a friend from playing someone else's character, with no accounts. It is not real security, and it does not need to be on a home LAN.

**ADR-10. Repo layout.**

```
adventurers-kit/
  crates/
    rules/      # pure rules engine + tests
    server/     # axum app, commands, event log, persistence
  web/          # Svelte 5 + Vite SPA (GM and player views)
  content/      # YAML: classes, spells, conditions... (Turkish text)
  docs/         # this doc, then one spec per feature
```

**ADR-11. Adventures are folders of Markdown with frontmatter; the folder is the source of truth.** A world or adventure is a folder: one `.md` file per entry (NPC, location, faction, scene, clue), each with YAML frontmatter that gives its type, id, tags, links and structured parts (facts, encounters, suggested checks). The body is free Markdown with `[[wikilinks]]`. Inside a file, GM-only text and player-facing text are marked apart (the exact syntax is decided in the v0.2 spec). Obsidian opens the folder as is, and the trpg repo's `adventure-prep` skill can write in this format. The app reads the folder, watches it for changes, and writes back only through narrow, format-preserving edits (append a fact, set a field), never by rewriting whole files. *Why:* writing stays in a real editor now, adventures are plain files that can be shared, diffed and versioned, and the planned in-app editor (later) becomes a second writer to the same files instead of a new storage format. *Rejected:* an app-only database for adventures (locks content in, loses Obsidian, makes sharing harder), a full two-way editor now (largest work item, postponed but designed for).

**ADR-12. Reveal state belongs to the campaign, not the adventure.** Which facts are revealed and where the party is are stored in the campaign file (ADR-8) by entry and fact id. Quick-add *content* goes to the adventure folder, while its *revealed* flag goes to the campaign. *Why:* the same adventure can be replayed from zero by another group, and the adventure files never hold one group's progress. Facts therefore need stable ids (generated when missing, kept in frontmatter).

**ADR-13. Data model hierarchy from day one.** `World → Adventure → Campaign → Characters + Event log`. The MVP uses one implicit world, adventure and campaign, but the types and the save format already have these levels. *Why:* v0.2 then adds content instead of migrating saves.

## 6. Non-functional requirements

- Player screen loads in under 1 s on the home LAN, and updates appear on every screen in under 200 ms.
- Works with no internet. On first run Windows asks to allow the app on private networks (the README explains this).
- The player UI works one-handed on a 6" phone. Any rule text is at most two taps away, with search.
- UI language: Turkish, official 5e terms in English, as in the vault.
- A crash or closed tab loses nothing (autosave plus reconnect).

## 7. Risks

| Risk | Mitigation |
| :- | :- |
| MVP grew (level-up and use buttons added) | Build in vertical slices: party screen + rests first, then player view, use buttons, rolls and level-up. Each slice gets its own spec and is playable. |
| Rules engine bugs give wrong numbers at the table | Unit tests per House Rules section; check against the sheets the `character-sheets` skill makes. |
| Content writing (Turkish text) takes longer than code | Only the classes in play, levels 1-5; reuse the vault's existing Turkish rule text. |
| Phones on the table distract players | The player screen is calm: no idle animations, no notifications except roll requests and reveals. |
| The adventure module grows into a full wiki tool | v0.2 only reads folders, reveals facts and quick-adds. The in-app editor waits until the module has been used at the table. |
| Writing back to Markdown corrupts a GM's notes | Narrow edits only (ADR-11), a backup before each write, and tests on real adventure folders. |
| Learning Rust async and Svelte at once | Start with the rules crate (plain Rust, no async), then a minimal WebSocket echo before real features. |

## 8. Next steps after approval

1. ~~Create the GitHub repo~~ (done 2026-12-16: github.com/RaijuMounun/adventurers-kit). README with the SRD attribution, license (code under MIT; content files under CC-BY 4.0 with attribution).
2. Feature specs in this order, each approved before code: (a) data model + rules engine, (b) party screen + rests, (c) player join + live sheet, (d) use buttons + notices + undo, (e) dice + roll requests, (f) character entry form, (g) level-up flow.
3. Content: YAML for the classes the players picked, from the vault's class notes.
4. After the MVP is played at the table: the v0.2 spec, starting with the adventure folder format (ADR-11), then the `adventure-prep` skill in the trpg repo is updated to write that format.
