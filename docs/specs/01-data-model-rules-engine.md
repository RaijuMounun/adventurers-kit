# Spec 01: data model and rules engine

Status: **approved by the GM** (2026-12-18)
Depends on: [pre-production](../pre-production.md) (ADR-5, ADR-6, ADR-7, ADR-7b, ADR-13)

## 1. Goal

A pure Rust library (`crates/rules`) and a content loader (`crates/content`) that together can:

- hold everything about a character the table needs, levels 1-5,
- derive every number on the paper sheet from the player's choices,
- apply every change that happens in play (damage, healing, spending, rests, death saves, level-up),
- and be tested without a server or UI.

No networking, no files written, no UI in this spec. Specs 02+ build on it.

**Done when:** the crates compile, `cargo test` passes, three test characters (a martial, a full caster, a Warlock) produce the same numbers as a sheet made by hand from the House Rules, and a full rest/damage/level-up scenario runs in a test.

## 2. Principles

1. **Engine generic, content specific.** The engine knows *kinds* of rules (a resource that recharges, a modifier to a skill, a slot table). The class YAML says *which*. Adding a class or subclass is a content change, not a code change.
2. **Pure functions.** `fn(&State, input) -> Result<State, RuleError>` style. No clock, no randomness inside: dice results are passed in, so tests are exact. (The server rolls; see spec 05.)
3. **Store choices, derive numbers.** A character stores what the player chose (scores, class, picks) and what changes in play (current HP, used slots). Modifiers, AC, saves and attack lines are always computed, never stored, so they cannot go stale.
4. **Escape hatch.** The GM can override any derived number (e.g. AC 15 because of a magic item the content does not know). An override is stored with a short reason and shown with a marker.
5. **Each rule cites its source.** Code comments and tests name the House Rules section (e.g. `// HR §7 Short Rest`).

## 3. Data model

Top-level hierarchy (ADR-13). In the MVP there is one implicit world and adventure.

```rust
struct Campaign {
    id: CampaignId,
    name: String,
    world_id: WorldId,          // implicit "default" in MVP
    adventure_id: AdventureId,  // implicit "default" in MVP
    characters: Vec<Character>,
    settings: CampaignSettings, // e.g. max_level = 5
    // event log: spec 04
}
```

### 3.1 Character: choices (rarely change)

```rust
struct Character {
    id: CharacterId,
    name: String,               // character name (never the player's real name)
    pin: Pin,                   // ADR-9, set by the GM
    species: ContentId,         // e.g. "species.elf"
    background: ContentId,
    base_scores: Abilities,     // standard array after placement, before background
    background_bonus: Abilities,// the +2/+1 or +1/+1/+1
    levels: Vec<LevelRecord>,   // one per level gained, in order (see 3.3)
    skill_profs: Set<Skill>,
    expertise: Set<Skill>,
    save_profs: Set<Ability>,   // from the class
    equipment: Equipment,       // armor, shield, weapons (ids) + free-text items
    spells: SpellChoices,       // cantrips, prepared spells (ids)
    feats: Vec<ContentId>,
    notes: CharacterNotes,      // quirk, bond, want: free text
    overrides: Vec<Override>,   // escape hatch (principle 4)
    play: PlayState,            // 3.2
}
```

### 3.2 PlayState: what changes at the table

```rust
struct PlayState {
    damage_taken: u32,                // current HP = max HP − damage_taken (floored at 0)
    hp_temp: i32,
    hit_dice_spent: u8,
    resources: Map<ResourceId, u8>,   // uses SPENT (not remaining), so a max change never breaks it
    slots_spent: [u8; 9],             // index 0 = level-1 slots
    pact_slots_spent: u8,             // Warlock: count and slot level come from the pact table
    conditions: Set<ConditionId>,     // Unconscious, Prone, Poisoned...
    concentration: Option<ContentId>, // the spell being concentrated on
    death_saves: DeathSaves,          // successes, failures, stable
}
```

Storing *spent* counts and damage taken (not remaining) is deliberate: when a maximum changes (level-up, a Charisma or Constitution change), current values stay correct with no migration. A character at full HP who gains a level is still at full HP.

### 3.3 Level records

```rust
struct LevelRecord {
    class: ContentId,             // MVP: same class every level (no multiclass)
    level: u8,                    // character level reached
    hp_gain: HpGain,              // Fixed or Rolled(n); level 1 is always max die
    choices: Vec<LevelChoice>,    // subclass, ASI/feat, new spells, skill picks...
}
```

Keeping one record per level makes level-up undoable (drop the last record) and lets the sheet say what each level gave.

## 4. Content schema (YAML)

Loaded from `content/` (SRD, in repo) and the local pack (ADR-7b), merged by id. Validated at startup; an unknown id or a bad formula stops loading with a clear error that names the file and line.

### 4.1 Formulas

A small, closed set, so content never needs code:

| Formula | Meaning | Example |
| :- | :- | :- |
| `2` | fixed | Channel Divinity uses at level 2 |
| `{by_level: [2,2,3,3,3]}` | by class level 1..5 | Rage uses |
| `{ability_mod: cha, min: 1}` | ability modifier | Bardic Inspiration uses |
| `prof` | proficiency bonus | Alert feat on Initiative |
| `{sum: [...]}` | sum of formulas | Unarmored Defense: `{sum: [10, {ability_mod: dex}, {ability_mod: con}]}` |

### 4.2 Class file (shape)

```yaml
id: class.fighter
name: Fighter
source: srd            # or "phb p.91" in the local pack
hit_die: 10
hp_fixed_per_level: 6  # HR §8
save_profs: [str, con]
armor_training: [light, medium, heavy, shield]
spellcasting: null     # or {ability: wis, table: full | half | pact | <custom table>}
levels:
  1: { features: [feature.fighter.second_wind, feature.fighter.weapon_mastery, feature.fighter.fighting_style] }
  2: { features: [feature.fighter.action_surge, feature.fighter.tactical_mind] }
  3: { choices: [subclass] }
  4: { choices: [asi_or_feat] }
  5: { features: [feature.fighter.extra_attack, feature.fighter.tactical_shift] }
```

Spell slot tables (full, half, pact for levels 1-5) are content too, in `content/tables/spell_slots.yaml`, so the engine has no 5e numbers hard-coded except ability modifiers and proficiency.

### 4.3 Feature file (shape)

```yaml
id: feature.fighter.second_wind
name: Second Wind
text_tr: >
  Bonus Action ile soluklanırsın ve 1d10 + Fighter level'ın kadar HP geri kazanırsın.
action: bonus_action
resource:
  max: {by_level: [2,2,2,3,3]}
  recharge: { short_rest: one, long_rest: all }
modifiers: []          # e.g. [{target: initiative, value: prof}] for Alert
tags: []               # for the v0.3 context helper, e.g. [orman, hayvan]
```

Spells, species, backgrounds, feats, conditions, skills, actions and equipment follow the same pattern: `id`, `name` (English), `text_tr`, optional `resource`, `modifiers`, `tags`, mechanics fields. The full field list per type goes in `content/SCHEMA.md` during implementation.

## 5. Derived numbers

All in `rules::derive`, each returns a value plus a short *breakdown* ("d20 + 3 (Str) + 2 (prof)") that the UI can show when tapped.

| Number | Rule | Source |
| :- | :- | :- |
| Ability score | base + background bonus + ASIs, max 20 | HR §2, §8 |
| Modifier | floor((score − 10) / 2) | HR §2 |
| Proficiency bonus | +2 at levels 1-4, +3 at 5 | HR §3, §8 |
| Saving throw | mod + prof if proficient | HR §1 |
| Skill | mod + prof if proficient, + prof again with expertise | HR §9 |
| Passive Perception | 10 + Perception | full 5e, not in House Rules yet: add one line there before implementing |
| Max HP | level 1: hit die max + Con; each later level: fixed or rolled + Con; recomputed when Con changes | HR §8 |
| Hit Dice | count = level, die = class hit die | HR §7 |
| AC | best of the base formulas that apply (armor, unarmored, feature) + shield if that formula allows it (`allows_shield: false` e.g. Monk's Unarmored Defense) + modifiers | HR §4 armor table |
| Initiative | Dex mod + modifiers | HR §3 |
| Speed | species speed + modifiers, shown in metres (5 ft = 1.5 m) | HR §3 |
| Weapon attack | ranged and finesse weapons: Dex mod; all other melee weapons, thrown or not: Str mod; + prof if trained (not for improvised weapons). Unarmed strike: Str mod + prof to hit, 1 + Str damage | HR §4 |
| Weapon damage | weapon die + same mod; mastery text if the class has that weapon's mastery | HR §4 |
| Spell save DC | 8 + prof + casting mod | HR §5 |
| Spell attack | prof + casting mod | HR §5 |
| Spell slots | from the class's slot table by level | HR §5 |
| Resource max | evaluated formula | content |

## 6. Operations (state changes)

Each is a pure function in `rules::ops`, returns the new state or a `RuleError` (in Turkish-ready form: an error code the UI translates).

| Operation | Behaviour | Source |
| :- | :- | :- |
| `damage(n)` | temp HP first, then HP; at 0 HP: Unconscious, death saves start; damage at 0 HP adds one failure; triggers a Concentration reminder (DC = max(10, n/2)) | HR §5, §6 |
| `heal(n)` | lowers `damage_taken`, never below 0; from 0 HP clears death saves and Unconscious | HR §6 |
| `set_temp_hp(n)` | temp HP does not stack: keep the higher | full 5e, not in House Rules yet: add one line there before implementing |
| `spend_resource(id, n)` / `spend_slot(level)` / `spend_pact_slot()` | fails if none left; a pact slot is cast at the pact table's slot level | HR §5 |
| `restore_resource` / `restore_slot` | GM-only at the command layer (trust rule) | pre-production §2 |
| `short_rest(hit_dice_rolls)` | each roll + Con mod heals (min 0 per die); resources with `short_rest` recharge; `pact_slots_spent` resets | HR §7 |
| `long_rest()` | full HP, all Hit Dice back, all slots and resources, temp HP to 0, death saves reset | HR §7 |
| `death_save(d20)` | 10+ success, ≤9 failure, 1 = two failures, 20 = up at 1 HP; 3 successes = stable; 3 failures = **dead only if the fight is marked deadly**, otherwise stable + a "bedel" notice to the GM | HR §6 (house) |
| `add_condition` / `remove_condition` | | HR conditions |
| `start_concentration(spell)` | ends the previous one | HR §5 |
| `level_up_plan(character)` | returns the steps for the next level: HP choice, new features, required choices (subclass, ASI/feat, spells) | HR §8 |
| `apply_level_up(character, answers)` | validates the answers against the plan, appends a `LevelRecord` | HR §8 |

The "deadly fight" flag lives in `CampaignSettings` as a switch the GM turns on before a fight (spec 02 adds the button).

## 7. Out of scope for this spec

- Commands, roles and the event log (spec 04), networking (spec 03), dice rolling (spec 05), UI.
- Multiclassing (House Rules do not use it; the `LevelRecord.class` field leaves the door open).
- Exhaustion, encumbrance, ammunition counting, money tracking.
- Automatic effects of conditions on rolls (decision 2 in section 9).

## 8. Tests

- **Unit tests** for every row of sections 5 and 6, each citing its House Rules section.
- **Golden characters** (invented, in `crates/rules/tests/fixtures/`): a level 1 and level 5 Fighter, a level 3 Cleric, a level 4 Warlock. Expected numbers are written by hand from the House Rules in the test file, with the arithmetic in comments.
- **Scenario test:** create → damage to 0 → death saves → heal → short rest with 2 Hit Dice → long rest → level-up to 3 with a subclass → numbers match.
- **Content validation test:** every YAML file in `content/` loads, every referenced id exists.

## 9. Decisions (2026-12-18)

1. **HP at level-up follows HR §8 as written:** the player takes the class's fixed number + Con mod (Fighter 6, Wizard 4...) or rolls the class Hit Die + Con mod and keeps the result. The phone offers both; the server rolls.
2. **Condition effects:** the MVP shows the condition on the character card with its Turkish text. Automatic effects (e.g. a Poisoned character's roll request comes pre-set to Disadvantage) are a planned follow-up after the MVP is played; the `ConditionId` content gets an optional `effects` field then, with no data migration.
3. **MVP content:** the classes the players pick (no characters exist yet), added as they are chosen, levels 1-5, plus everything every character needs (all conditions, skills, actions, armor and weapon tables). 
4. **Content format: YAML.** It allows comments, reads like plain text in a diff, matches the frontmatter the adventure folders use (ADR-11), and `serde_yaml`-style crates read it into the same Rust types. JSON stays the wire and save format.
