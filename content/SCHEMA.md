# Content schema

Content files describe game rules as data (spec 01, section 4). The engine reads them; it has no 5e numbers hard-coded except ability modifiers and proficiency.

## Layers

| Layer | Where | What |
| :- | :- | :- |
| SRD | `content/` in this repo | SRD 5.2.1 material only (CC-BY 4.0). |
| Local pack | `%APPDATA%\AdventurersKit\content\` (never committed) | 2024 Player's Handbook material, written as short Turkish explanations in our own words with `source: "phb p.<page>"`. |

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

### Classes, features, spells, species, backgrounds, feats

Shapes are in spec 01 (sections 4.2 and 4.3). Their exact field lists are added here together with the first class content.
