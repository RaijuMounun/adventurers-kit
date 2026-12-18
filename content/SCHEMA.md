# Content schema

Content files describe game rules as data (spec 01, section 4). The engine reads them; it has no 5e numbers hard-coded except ability modifiers and proficiency.

## Layers

| Layer | Where | What |
| :- | :- | :- |
| SRD | `content/` in this repo | SRD 5.2.1 material only (CC-BY 4.0). |
| Local pack | Folder set in the app's settings; this table keeps it in the private trpg repo under `app-content/`. Never committed to this public repo. | 2024 Player's Handbook material, written as short Turkish explanations in our own words with `source: "phb p.<page>"`. |

Both layers use this schema. An entry in the local pack with the same `id` replaces the SRD entry; a new `id` adds one.

## Common fields

Every entry has:

| Field | Type | Notes |
| :- | :- | :- |
| `id` | string | `<kind>.<name>` in lowercase snake case, e.g. `condition.poisoned`, `feature.fighter.second_wind`. Never changes once used (saves refer to it). |
| `name` | string | Official English name, as in the books. |
| `name_tr` | string, optional | Turkish name only where the game uses one (e.g. weapons: "Hançer"). |
| `text_tr` | string | Natural Turkish, short sentences, official 5e terms in English. What it does at the table, with its numbers. |
| `source` | string | `srd` or `phb p.<page>`. |
| `tags` | list, optional | Lowercase Turkish context tags for the v0.3 helper (`orman`, `hayvan`, `karanlık`, `su`, `sosyal`, `savaş`...). |

Text is our own Turkish explanation, never a translation of book paragraphs.

## Formulas

A number in content is either a plain integer or one of:

```yaml
{by_level: [2, 2, 3, 3, 3]}        # class level 1..5
{ability_mod: cha, min: 1}         # ability modifier, optional minimum
prof                               # proficiency bonus
{sum: [10, {ability_mod: dex}]}    # sum of formulas
```

Abilities: `str`, `dex`, `con`, `int`, `wis`, `cha`.

## Kinds and their extra fields

### `condition.*` (`rules/conditions.yaml`)

| Field | Notes |
| :- | :- |
| `summary_tr` | One line for the character card chip. |
| `effects` | Reserved for automatic effects after the MVP (spec 01, decision 2). Leave out for now. |

### `skill.*` (`rules/skills.yaml`)

| Field | Notes |
| :- | :- |
| `ability` | The ability the skill uses. |

### `action.*` (`rules/actions.yaml`)

| Field | Notes |
| :- | :- |
| `action_type` | `action`, `bonus_action` or `reaction`. Features and spells use the same field name. |

### `armor.*` (`equipment/armor.yaml`)

| Field | Notes |
| :- | :- |
| `category` | `light`, `medium`, `heavy`, `shield`. |
| `base_ac` | Base AC (shield: the bonus). |
| `dex_cap` | `null` = no cap, `0` = Dex not added, `2` = at most +2. |
| `str_requirement` | Optional. Below this Strength, Speed drops by 3 m. |
| `stealth_disadvantage` | Optional, `true` if the armor gives Disadvantage on Stealth checks. |

### `weapon.*` (`equipment/weapons.yaml`)

| Field | Notes |
| :- | :- |
| `category` | `simple` or `martial`. |
| `range` | `melee` or `ranged`. |
| `damage` | Dice, e.g. `1d8`. |
| `versatile` | Two-handed damage, optional. |
| `properties` | `finesse`, `light`, `thrown`, `two_handed`, `heavy`, `loading`, `ammunition`. |
| `range_m` | Thrown and ranged weapons: `[normal, long]` in metres (5 ft = 1.5 m). Beyond normal range the attack has Disadvantage. |
| `mastery` | Id of a mastery in `tables/weapon_masteries.yaml`. |

### Tables (`tables/*.yaml`)

`spell_slots.yaml` holds the slot tables by class level (`full`, `half`, `pact`). `weapon_masteries.yaml` holds the eight mastery properties.

### `class.*` (`classes/<class>.yaml`)

| Field | Notes |
| :- | :- |
| `hit_die` | 6, 8, 10 or 12. |
| `hp_fixed_per_level` | The fixed HP per level after level 1 (House Rules §8). |
| `primary_abilities` | Shown as advice at character creation. |
| `save_profs` | Two abilities. |
| `skill_choices` | `{count, from: [skill ids]}`. |
| `weapon_training` | `simple`, `martial`, or weapon ids. |
| `armor_training` | `light`, `medium`, `heavy`, `shield`. |
| `spellcasting` | `null`, or `{ability, table: full \| half \| pact, cantrips: <formula>, prepared: <formula>, list: <spell list id>}`. |
| `levels` | Map of class level (1-5) to `{features: [feature ids], choices: [...]}`. |
| `subclasses` | Subclass ids. |

**Choices** a level asks the player to make. Each choice belongs to the level where the pick happens; the level-up plan (spec 01) reads only the new level's entry, so a pick that recurs (a fourth mastery weapon at level 4) is listed again at that level:

| `type` | Extra fields | Meaning |
| :- | :- | :- |
| `feat` | `category`, `count` | Pick feats of that category (e.g. `fighting_style`). |
| `weapon_mastery` | `count` | Pick this many more weapons whose mastery the character can use. |
| `subclass` | | Pick one of the class's subclasses. |
| `asi_or_feat` | | Ability Score Improvement or a general feat (House Rules §8, level 4). |
| `skills` | `count`, `from` | Extra skill proficiencies. |
| `expertise` | `count` | Expertise in skills the character is proficient in. |
| `spells` | `count`, `list`, `max_level` | New spells known or prepared. |

### `subclass.*` (in the class file)

| Field | Notes |
| :- | :- |
| `class` | The class id. |
| `levels` | Same shape as the class's `levels`. |

### `feature.*` (`features/<class>.yaml`)

| Field | Notes |
| :- | :- |
| `level` | Class level the feature comes at. |
| `action_type` | Optional: `action`, `bonus_action`, `reaction`. |
| `resource` | Optional: `{max: <formula>, recharge: {short_rest: none \| one \| all, long_rest: all}}`. Gets a "use" button. |
| `uses_resource` | Optional: id of another feature whose uses this one spends (e.g. Tactical Mind spends Second Wind). |
| `modifiers` | Optional list, see below. |

### `feat.*` (`feats/*.yaml`)

| Field | Notes |
| :- | :- |
| `category` | `origin`, `general`, `fighting_style`, `epic_boon`. |
| `prerequisite` | Optional, e.g. `{level: 4}`. |
| `repeatable` | Optional, `true` if it can be taken more than once. |
| `modifiers` | Optional list, see below. |

### Modifiers

A modifier changes a derived number (spec 01, section 5). Each is `{target, value}` or `{target, advantage: true}`, with an optional `when`.

| `target` | Meaning |
| :- | :- |
| `ac` | Armor Class. |
| `initiative` | Initiative. |
| `speed` | Speed in metres. |
| `crit_range` | Lowest d20 roll that is a Critical Hit (`value: 19`). |
| `ranged_weapon_attack`, `melee_weapon_attack` | Attack rolls with that kind of weapon. |
| `skill.<name>` | One skill's checks. |
| `save.<ability>` | One saving throw. |

Several modifiers on one target: numbers add up, `crit_range` takes the lowest value, `advantage` is a flag (more than one source still means one Advantage).

`when`: `wearing_armor`, `no_armor`, `no_heavy_armor`, `no_shield`. A modifier the engine cannot apply yet is still shown in the feature's text; the GM applies it.

### `spell.*` (`spells/<name>.yaml`, one spell per file)

One file per spell, so classes that share a spell (Cure Wounds: Bard, Cleric, Druid, Paladin, Ranger) never edit the same file. Only spells of level 0-3 (the highest a level-5 character casts).

| Field | Notes |
| :- | :- |
| `level` | 0 for a cantrip, 1-3. |
| `school` | Abjuration, Conjuration, Divination, Enchantment, Evocation, Illusion, Necromancy, Transmutation. |
| `casting_time` | `action`, `bonus_action`, `reaction`, or minutes/hours as text (`"1 minute"`). |
| `ritual` | `true` if it can be cast as a Ritual. |
| `range_m` | Metres (5 ft = 1.5 m), or `self`, `touch`. |
| `area` | Optional: `{shape: cone \| sphere \| line \| cube \| cylinder \| emanation, size_m: <number>}`. |
| `components` | `{v: true, s: true, m: "text"}` (`m: null` if none); `m_cost: true` if the material has a gold cost. |
| `duration` | `instant`, or text (`"1 minute"`, `"8 hours"`). |
| `concentration` | `true` if it needs Concentration. |
| `resolution` | `attack` (spell attack roll), `{save: <ability>}`, `auto` (always works), or `none`. |
| `damage` | Optional: `{dice: "1d10", type: fire}`, or a list of these for spells with two parts (Ice Knife). `type` may be a list: the caster picks one (Chromatic Orb). Cantrips also `scaling: {5: "2d10"}` (House Rules §5: cantrips grow at level 5). |
| `heal` | Optional: dice, e.g. `"2d8"` (the casting modifier is named in the text). |
| `higher_levels_tr` | Optional: what changes with a higher slot, in Turkish. |
| `text_tr` | What it does at the table, in our own words, short sentences, with numbers. |
| `tags` | Context tags for the v0.3 helper (e.g. Speak with Animals: `[hayvan, orman]`). |

### `spell_list.*` (`spell_lists/<class>.yaml`)

| Field | Notes |
| :- | :- |
| `spells` | Spell ids of levels 0-3 on that class's list in the SRD 5.2.1. |

The class's `spellcasting.list` points to it.

### `species.*` (`species/<name>.yaml`) and `background.*` (`backgrounds/<name>.yaml`)

| Field | Notes |
| :- | :- |
| `size` | Species: `small`, `medium`, or `[small, medium]` if the player picks. |
| `speed_m` | Species: Speed in metres. |
| `traits` | Species: feature ids, written as `feature.<species>.<trait>` in `features/species.yaml`. |
| `ability_options` | Background: the three abilities the +2/+1 or +1/+1/+1 goes into. |
| `skills` | Background: two skill ids. |
| `tool` | Background: tool name as text. |
| `feat` | Background: an origin feat id. |

**Choices outside classes.** A species, background or feat entry may have `choices`, in the same shape as a class level's choices. Two extra choice types cover them:

| `type` | Extra fields | Meaning |
| :- | :- | :- |
| `option` | `name_tr`, `from: [feature ids]` | Pick one of these trait bundles: Elf lineage, Dragonborn ancestry, Tiefling legacy, Gnome lineage, Goliath ancestry. Each option is a feature with its own text and modifiers. |
| `spell_list_pick` | `from: [spell_list ids]` | Pick which class list later `spells` choices come from (Magic Initiate). |

Existing types also apply here: `skills` (Human's Skillful), `feat` with `category: origin` (Human's Versatile), `spells` (Magic Initiate's cantrips and level-1 spell).
