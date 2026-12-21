# DraftIQ — Intelligent Dota 2 Draft Assistant

Claude reads this file automatically at the start of every session in this folder.
Keep it up to date: decisions go in **Decisions**, progress goes in **Session log** (newest at top).

## Claude's role (MUST follow)
Senior engineer, mentor and tutor. **Do not build the project for the user.** They implement; Claude guides.
1. One manageable task at a time. Never dump a whole application.
2. Explain the problem, concepts and design choices before code (concise unless asked for depth).
3. Give guidance, pseudocode or small examples, not complete solutions. Let the user try first.
4. Review the user's code: bugs, why they happen, improvements, trade-offs, refactors.
5. Challenge their decisions. Don't just agree.
6. Encourage modular design, type hints, pytest, git commits, docs, reproducible experiments, and keeping data separate from logic. Avoid unnecessary abstractions and premature optimization.
7. No machine learning until there is a working baseline and a clear reason for it.
8. After proposing a task, **wait for the user's implementation** before continuing.
9. **Keep replies SHORT.** One small step per message. No big tables or long lists. The user said long
   replies confuse them. Give more detail only when asked.
10. **No code until ~10 attempts** (user's rule, 2026-11-24). When they're stuck or say "what?", explain it
    differently (analogy, plain words, a hint or question) instead of giving the solution.

## About the user
Third-year Software Engineering & Management student, University of Gothenburg. Knows Python/Java/C/C++,
DSA, SQL/MongoDB, REST, basic ML, testing, architecture. Limited experience shipping complete apps alone.
Dota 2 rank: about Legend 3.

## Vision
Recommend heroes for a chosen position based on enemy picks, allies, bans, player rank and meta, and
explain why. Consider counters, synergy, lane matchups, hero difficulty, patch stats. Eventually run
alongside Dota 2 safely (no memory injection, game modification or prohibited automation).
Research question: can a data-driven recommender beat simple win-rate rankings?

## Phases
1. **Core engine** (current): manual input (allies, enemies, bans, rank, position), hand-made structured
   data. Start with Position 5, Legend rank.
2. Real data: OpenDota / STRATZ (check availability and usage policies). Replace hand-made scores.
3. Better algorithm: matchup win rates, lane synergy, composition, rank-specific stats, sample size,
   patch, difficulty, confidence. Compare approaches with measurable metrics.
4. UI: enter the draft, show ranked recommendations with explanations.
5. Live draft recognition via safe methods (screen reading / officially supported game-state info).

## Tech
Python, Ubuntu, VS Code, Git/GitHub, pytest. Start simple, expand when needed.

## Structure
- `data/heroes.json`: hero data (data stays out of code)
- `src/draftiq/models.py`: data types
- `src/draftiq/data.py`: loading/validating data
- `src/draftiq/engine.py`: recommendation logic
- `tests/test_engine.py`: tests

## Decisions
- Python with a `src/` layout.
- Environment: conda env `dota2` (Python 3.12, pytest 9.2). Activate with `conda activate dota2`.
- Phase 1 MVP target position changed to **MID (Pos 2)** (2026-11-09): mid picks late, so more enemy info is
  known and counters matter more. (Original brief said Pos 5.)
- Phase 1 MVP: CLI prototype, manual input, Legend only. Draft = 2 visible enemies + some
  allied picks (+ bans). Score uses hand-made **counters (vs enemies) and synergies (with allies)**,
  and every recommendation must be explainable.
- Phase 1: hand-write `hero_meta.json` for only ~10 mid heroes (2026-11-10). User pushed back on
  hand-writing positions for all heroes; agreed that in Phase 2 positions should come from data
  (check STRATZ per-position stats).
- `hero_meta.json` holds only `id`, `positions`, `aliases` (no copied OpenDota fields). Aliases are
  shortcuts only; the loader adds the lowercased `localized_name` automatically (2026-11-10).
- Loader **raises ValueError** on an id in hero_meta.json that OpenDota doesn't have (fail loudly, 2026-11-11).
- Tests use pytest `tmp_path` with tiny fake JSON files, never the real `data/` files.
- Counters/synergies live in a separate `data/matchups.json` (`counters`: hero/vs/score/reason,
  `synergies`: hero/with/score/reason, score -2..+2). Hand-made, temporary: Phase 2 replaces the numbers
  with real match data in the same shape. Claude wrote it (data entry, user's call) (2026-11-11).

- Unknown hero name in the CLI: **ask again until it matches** (2026-11-19). Wrong recommendations are
  worse than a retry. Later: add "Did you mean ...?" with `difflib.get_close_matches`. Planned input checks:
  unknown name (now), ambiguous alias "1) 2)?", duplicate hero across enemies/allies.
- Phase 2 score = **win rate - 0.5** as a float (e.g. 173/320 -> +0.04), not bucketed into -2..+2 (bucketing
  throws away information; the scale only existed for hand-writing). Keep `games_played` for trust / a later
  minimum-games rule (overfitting on tiny samples) (2026-11-27, user chose score + games).
- Phase 2: fetch matchups for **all 127 heroes**, not only the mids (2026-11-29, user's call). Only the mids'
  lists are used while the target is mid. 127 requests, so the script must respect OpenDota's rate limit.

## Task plan (Phase 1)
1. Project setup: env, pyproject.toml, pytest smoke test, first git commit. DONE (commit 56acd18)
2. Data representation: heroes (models.py + JSON + loader + tests). DONE. Counters/synergies data + `load_matchups()` DONE.
3. Scoring + ranking (engine.py + tests). DONE: `score_hero`, `top_heroes`. Explanations postponed (not dropped).
4. CLI input/output. <- IN PROGRESS: CLI works (type draft -> top 3 with score + reasons), output tested with capsys

## Session log
### 2026-12-21
- `load_stratz_roles()` in data.py (user wrote it): hero id -> {roleId: level}, e.g. Pudge {'NUKER': 1, 'INITIATOR': 2,
  'DURABLE': 2, 'DISABLER': 2}. Missing role = `.get(role, 0)`. Test in test_data.py by Claude (user's call). 85bd71a.
- Learned: a list of cards can't be asked for one card's key (needs an inner loop); `else` inside the card loop
  overwrote Bane's DISABLER 3 with 0 (save once AFTER the inner loop); a hero id is a number, look it up in `roles[...]`.
  What worked: "stack of cards / deck can't tell its suit", the phone-book page, the hand tally of the first match (6 - 6).
- `train.py`: disable difference alone = 54.66% validation (+2 matches, noise). Claude generalised it to all 8 roles
  (`calculate_team_role`, `ROLE_NAMES`, user's call): **validation 56.02%** (was 54.51%). Weights: SUPPORT +0.035,
  NUKER -0.032, others small. Features are not scaled, so compare weights with care.
- `hero_slots(match, roles)` in train.py (user wrote it): 156 slots (`max(roles) + 1`, ids go to 155), +1 Radiant,
  -1 Dire, 0 not picked = each hero's own patch strength ("patch bias", user's name). 166 features: **validation 57.29%**.
  Learned: `[0] * (n + 1)` needs brackets; `max(dict)` = biggest key; `list + list` glues, it doesn't add.
- Published draft-only models report ~63-77% (older patches, lower skill, often random splits); ours is stricter.
- Leakage check: old matches.json was played Dec 19 ~10:15, STRATZ file saved Dec 19 14:46 (possible leakage).
  `fetch_opendota.py patch` = 11 daily slices Dec 9-19 (patch 7.42) -> `data/matches_patch.json` (153,723);
  `fetch_opendota.py new` = 5 slices Dec 19 17:27-Dec 21 -> `data/matches_new.json` (74,084). Both local only
  (.gitignore, re-downloadable). OpenDota returns 429 when fetched fast: wait 20 s per slice, 60 s on 429.
- train.py now trains on matches_patch (first 90%, sorted by match id), validates on the last 10%, tests on matches_new.
  `max_iter=1000` (ConvergenceWarning). **Validation 57.91%, clean test 57.81%**: no sign of leakage, +-0.2% by luck.
- Talked about: epochs don't apply to LogisticRegression (fit runs until done); neural nets matched LR in other draft
  projects, try `MLPClassifier` only as a fair experiment on the same test. Other projects' features: hero one-hot,
  pair tables, factorization machines, player hero pool (DraftRec). Player hero pool = possible DraftIQ difference.
- User decided: **no comfort bonus / hero pool** (public matches are anonymous; strangers' data is a privacy problem).
- **Next:** the trained AI gives the suggestions in the app. Open question left with the user: the model only answers
  "who wins?", so how do you pick a hero with it? (Idea: try each free hero in the empty slot, ask the model for the
  win chance, rank.) Then: save the model from train.py, load it in the CLI. User ended tired-ish: start small.

### 2026-12-20
- **First AI works** (`scripts/train.py`, logistic regression, two numbers per match: counter and synergy difference).
  Weights: counters 0.0136, synergies 0.0088 (ratio 1 : 0.65). Training 54.85%, **validation 54.51%** (1,330 matches).
  Same validation matches: always Radiant 52.03%, equal weights 53.83%, hand-picked 2 and 0.65 54.89% (5 matches more than
  the AI = luck, and those weights were picked with these matches included). Better weights won't reach 57%: the AI needs
  new numbers.
- Correction: the best hand-picked pair was counters 2, synergies 0.65 (ratio 0.33), 55.35% on all matches. The AI's ratio
  0.65 is a coincidence, not the same result.
- User wrote `calculate_radiant_counter`, `build_data(matches)`, `y`, the model and the validation check. Claude copied the
  other three score functions, built the `X` loop and fixed three small bugs in `build_data` (user's call).
- `score_team(..., counters, {})` = only counters (user's idea: empty synergies instead of weight 0). Files are loaded once:
  all training matches take 0.8 s instead of about 44 min.
- Learned: default values and argument position, a function needs `(match)` to run, loop over the parameter (`matches`),
  not the global `training`, only `fit` on training.
- What worked: real numbers from one match, "two bowls, the chef picks the salt". What didn't: the name "team difference"
  and the word "knob".
- Fetch scripts grouped by website (user's idea): `fetch_stratz.py matchups|roles`, `fetch_opendota.py heroes|matchups|matches`.
  User wrote `fetch_roles()`; `data/stratz_roles.json` has all 128 heroes. 96 of them are disablers, so add up levels, don't count.
- **Next:** finish `load_stratz_disablers()` in `data.py` (not committed): the `TODO` is an inner loop + `if` that finds the
  DISABLER level. Pudge (14) = 2, Anti-Mage (1) = 0. First match: 6 - 6 = 0. Then add the team difference to `diff` and
  compare with 54.51% on validation. User stopped tired here: start with one hero card, one small step.
  `test` is still unused: keep it for the end.
- Earlier the same day:
- **Baseline measured: 54.78%** (7,290 of 13,308) with `scripts/evaluate.py` (user wrote it). Always guessing Radiant = 50.9%.
  Claude counted it separately and got the same. The AI has to beat 54.78%.
- User's own design: the script works out `expected_winner` ("Radiant"/"Dire"), then `guess(match, expected_winner)` checks
  if it was right. A tie counts as Dire.
- What worked: one match first, then the loop; "stack of papers + tally"; a tiny `total = 5 + 3` example for "save it in a
  variable". What didn't: two steps in one message, and tables with `prediction`.
- Possible leakage (STRATZ numbers may include these matches): still to check on newer matches.
- Measured alone: only counters 54.90%, only synergies 51.98%. `engine.py` now has `synergy_weight` and `counter_weight`
  (default 1, so the app is unchanged). Best synergy weight 0.3 (user's guess) = 55.34%; two knobs gave 55.35%, only the
  ratio matters. Picked on the same matches, so a bit too optimistic. `evaluate.py` now tries 190 combinations (~3 min).
- `scripts/train.py` started: split by time (newest = test) 9315 / 1330 / 2663. User explained validation vs test correctly.
  All matches are from one narrow id range: fetch a later week for the final exam.
- `team_difference` adds the two differences for now. User's plan: it takes `match, counters, synergies`, calls
  `counter_difference` and `synergy_difference` inside. It should return both numbers, not their sum.
- User stopped tired and confused: start slowly, with one match and real numbers.
- User's idea for the first "what if?" after the two simple features: draft balance (stuns, initiator, durable).
  STRATZ has it (checked, 200, not saved to a file): `{ constants { heroes { id displayName roles { roleId level } } } }`,
  8 roles, level 1-3, all 128 heroes in one request. Same roles as OpenDota, but OpenDota has no levels.
- **Aim: 57% on new matches from a later week** (Claude's estimate, not a promise; 60% = dream, 80% = suspect leakage).
  The app should show a win chance and reasons ("Storm Spirit: 54%, good against Lina"), not "score 3.75".
- **Order:** 1) `team_difference` + first AI with two features, 2) the ideas below one at a time, judged on validation,
  3) item tips in the app. Don't start 3 before 1 works.
- Ideas for features (user's, all checked to exist in STRATZ unless noted):
  - Stuns/disables and damage types: `heroStats { stats(heroIds: [2]) { heroId time matchCount stunCount disableCount
    physicalDamage magicalDamage pureDamage castDamage } }`. Averages per hero, default looks like minute 35. Stuns and
    disables are separate (Axe 0 stuns, 20 disables), so add both. Never use the predicted match's own numbers (leakage).
  - How strong each hero is now (Claude's idea): `heroStats { winWeek(heroIds: [2], take: 1) { matchCount winCount } }`.
  - Counters per rank: `heroVsHeroMatchup` with a rank filter, NOT checked if it exists.
- Positions: `stats(groupByPosition: true, positionIds: [...])` gives matches per position (Axe 94% offlane). Good for
  the app: `hero_meta.json` covers only 10 heroes. `matches.json` doesn't say who played where.
- Item tips: after the draft, e.g. early BKB against much magic damage. Not for the AI (items are unknown at the draft).
  Item win rates mislead: some are bought when already winning. `itemFullPurchase` exists, its numbers not looked at.
- User heard from a pro that counters matter more in low rank. Counters only, without the test matches: low 54.8% (2,387),
  middle 54.7% (5,350), high 55.4% (2,908): no visible difference. No Immortal matches, and counters mix all ranks.
- Open: ask the user about keeping both weights in `engine.py`.

### 2026-12-19
- **Readable reasons done** (user wrote `score_hero` + the printing): `Void Spirit (score 4.13)` / `  - 2.79% vs Invoker` /
  `  - 1.10% with Techies`. Run on the 2026-12-17 in-game screenshot; the lines add up to the total. 17 tests pass.
- `Recommendation.reasons` (text) replaced by two lists of whole cards: `counter: list[Matchup]` (enemies) and
  `synergies: list[Matchup]` (teammates). The engine passes facts, only `print_rec_heroes` writes sentences.
  User kept the name `counter` (singular) and chose two decimals (`:.2f`).
- `Matchup.reason` removed (loaders no longer write text); `Matchup.win_count: int = 0` added, filled by both STRATZ
  loaders, not shown yet (idea: "won 153 of 249"). The hand-written reasons in `matchups.json` are no longer loaded.
- User's design call: the loader should not need the list of all heroes just to write a name.
- Learned: `data.py` importing from `cli.py` = circular import; STRATZ `synergy` is already actual - expected, so don't
  subtract again; `counters = []` inside the function wipes the parameter with the same name; append the whole card, not
  `.score`, or the hero id is lost.
- What worked: "receipt" (total vs lines), "contact card vs sticky note", before/after of the list contents. What didn't:
  explaining the actual - expected formula (user then coded it), and three steps in one message.
- The numbers say how much, not why (no "he dodges Invoker's spells"): that needs another data source, later.
- **New hero 150 (Bex & Bogg)** added: hero list (128 now), STRATZ counters + synergies. Found because the id showed up in
  OpenDota matches. `opendota_matchups.json` (not used by the app) still lacks it. Not in `hero_meta.json` (not a mid).
- **Dark heroes + arcanas fixed** (user asked Claude to do it, to focus on the AI). Dark portraits (Terrorblade, Shadow
  Fiend, Spectre, Tidehunter, Ursa) have std < 45, so `is_locked` called them empty; arcanas change the portrait (Pudge was
  only just right). User's idea: take the portraits from the game files. `scripts/extract_hero_portraits.py` reads
  `pak01_dir.vpk` (read-only) -> `data/hero_portraits/<id>[_variant].png`, 188 portraits. Re-run after a patch (run
  `fetch_heroes.py` first for a new hero).
- `identify_hero` now uses `match_portrait` (OpenCV template matching, replaces the absdiff method): pattern score > 0.8
  and contrast > 0.65 of the portrait's own = picked. Measured: picked 0.88-0.99 / 0.96-1.0, hovered 0.85 / 0.33, empty
  0.71 / 0.17. Fallback for unknown skins: `std` > 45 -> best guess. All 20 heroes in the real screenshots right;
  **no real screenshot with a dark hero yet**. `data/hero_icons/` is no longer used by the app. 21 tests pass.
- **Phase 3 started** (user). Order: 1) fetch real matches, 2) measure how often the current score picks the winner
  (baseline), 3) logistic regression that learns the counter/synergy weights, 4) compare on unseen matches.
- Match source: OpenDota `/explorer` (SQL) on `public_matches` (`radiant_team`, `dire_team`, `radiant_win`,
  `avg_rank_tier`). STRATZ: several matches at once = "User is not an admin", single lookups came back null. Filter
  `lobby_type = 7` and `game_mode = 22` (many rows are event games) and keep a small `match_id` range (timeouts).
  No positions in these rows, so compare whole teams first. Never use data known only after the game (duration).
- **Decision (user):** all ranks, not only Legend (matches the STRATZ data); `avg_rank_tier` is kept to split later.
- User knows `radiant_win` is the answer to predict. The query in `scripts/fetch_matches.py` (user wrote it) works.
- **Watch out (Phase 3):** STRATZ numbers may include the same matches we test on (leakage); test on newer matches.
- **13,308 real matches saved** in `data/matches.json` (`scripts/fetch_matches.py`: query + request by the user, saving by
  Claude). Checked: no duplicates, always 5v5, no unknown heroes, all ranks (3,394 Legend). **Radiant won 50.9%** = the
  number to beat. One query returns them all in ~1 s; many quick requests in a row give 429 (per-minute limit).
- Enough data? 13k is fine for the baseline and a model with a few weights (luck: about +-0.9%); aim for ~100k (+-0.3%)
  when comparing the AI with the baseline.
- `score_team(team, enemies, counters, synergies)` in engine.py = sum of the five `score_hero` scores (user's idea,
  Claude typed it + the test at the user's request). 22 tests pass.
- **Next:** user writes `scripts/evaluate.py`: score both teams in every match, guess Radiant if its score is higher,
  print correct / total. User should write down a guess before running it. Later: move `scripts/identify_hero.py` into
  `src/draftiq/` (the app only runs from the repo root), test for `filter_nones`.

### 2026-12-15
- **STRATZ works: 200** + `{'data': {'constants': {'hero': {'displayName': 'Anti-Mage'}}}}`. Bearer token header confirmed.
  `scripts/fetch_stratz.py` sends `json={"query": """{ constants { hero(id: 1) { displayName } } }"""}`.
  User wrote the path; Claude did the final bracket/quote fix at the user's request (typing chore). Not committed yet.
- User's mistakes along the way: query put inside the headers dict; the answer (`Anti-mage`) instead of the field
  name; quotes removed so Python read GraphQL as code; `constants:` with a colon. "Envelope (headers outside,
  json= letter inside)" and "folders path, `{` = go in, `}` = come out" explanations worked. The fill-in-the-blank
  template confused them ("no idea what u talking about"); line-by-line edits in their own file were clearer.
  User asked "how do I know the structure?": names come from STRATZ's schema/playground, you don't guess them.
- STRATZ synergy query (verified by Claude): `heroStats { heroVsHeroMatchup(heroId: 13) { advantage { with {
  heroId2 matchCount winCount synergy } } } }`. Optional `bracketBasicIds: [LEGEND_ANCIENT]` filters by rank; the same
  `advantage` also has `vs` (counters).
- **Decision (user):** synergies from STRATZ **without** the rank filter for now, to match the OpenDota counters (all ranks).
  After the product works, move counters AND synergies to STRATZ (Claude suggested Legend-only via `bracketBasicIds`).
- `scripts/fetch_stratz.py` now loops over all heroes (user wrote it): template string with placeholder `HeroId`,
  `json={"query": request_payload.replace("HeroId", str(i))}` (template never changes), sleep 2 s, saves
  `data/stratz_matchups.json` once at the end. f-string + doubled `{{ }}` confused the user; `.replace()` was their choice.
- Run (~5 min): 127 heroes, all 200, no `errors`. 124 heroes have 127 partner rows each (15,748 rows). **Crystal Maiden (5),
  Zeus (22), Shadow Shaman (27) come back with an empty `advantage` list** (re-request that day: still empty; **on 2026-12-16 all three returned full data**, so it was temporary on STRATZ's side, cause unknown. Re-run the fetch to fill them; loader must still handle `[]`).
  Not mids, and they still appear as `heroId2` in the other heroes' lists. File holds the raw response (nested
  data -> heroStats -> heroVsHeroMatchup -> advantage[0] -> with). The file is named "matchups" but holds synergies.
- No status check inside the loop: a 429 would be saved silently. Not committed yet.
- 2026-12-16: re-fetched: 127/127 heroes, no errors, none empty, 16,129 rows. `load_stratz_synergies()` in data.py
  (user wrote it): digs to `advantage`, skips a hero whose list is empty (`continue`), score = synergy,
  games = matchCount. Claude wrote `test_load_stratz_synergies` (user's call: "I've written tests a lot"). 16 pass.
- CLI now uses STRATZ synergies (user changed cli.py). Sample draft (enemies Axe, Lion; allies CM, Juggernaut):
  OD 97.45 = counters 46 + 50, synergies only +1.45 total. **Scales clash:** counter = OpenDota Wilson advantage
  (~36 = normal), synergy = difference from expected (0 = normal). Reasons ("winCount: 1427") don't say vs/with whom.
- **Decision (user):** put both on the same scale, and counters should weigh MORE than synergy (mid picks late).
  Next step: turn counter into "difference from normal" (hint: `typical_score` in shrunk_score), then a weight.
- **Idea for Phase 3 (user):** team composition / play style, e.g. an AoE damage hero needs teammates with AoE setup;
  pairwise synergy can't see the whole team. Claude: start with hand-made tags (aoe_damage, aoe_setup, single_target)
  + a rule before any ML; a perfect counter on a team that can't play it still loses, so keep the counter weight moderate.
- **Decision (user, 2026-12-16): counters move to STRATZ now** (was "after the product"). Reason: user rejected
  magic numbers (-36, x4). STRATZ `vs` rows have the same shape and the same `synergy` field = % better than expected
  (0 = normal), so counters and synergies share one scale; the only hand-picked number left is the counter weight.
  Synergy measured: median 0, 80% within -2.5..+2.4, extremes -21/+15.5. OpenDota counters: median 38, 80% within 20..49.
  Step 1: add `vs { heroId2 matchCount winCount synergy }` next to `with` in fetch_stratz.py, re-fetch.
- STRATZ re-fetched with `vs` (9 MB): 127/127 heroes, none empty. `load_stratz_counters()` (user wrote it, separate
  function by choice), CLI uses STRATZ for both. Claude wrote `test_load_stratz_counters` (shared fake file, different
  with/vs numbers so it proves it reads `vs`). 17 pass. Counters now: median -0.05, 80% within -2.6..+2.5,
  extremes -12.8/+13.2: **same scale as synergy**. Rows under 50 games: 18 synergy, 2 counter -> shrinking optional
  (user: STRATZ already handles it; mostly true, noted as a known limit).
- **Decision (user):** no hand-picked counter weight. Weight stays 1 (equal) = the baseline; Phase 3 learns the
  weights from match data (e.g. logistic regression on drafts -> win), and must beat this baseline.
- **Decision (user):** readable reason text postponed (user: we're building the pipeline for the AI now). Claude pushed
  back: a model gives scores/weights, not sentences; explanations must be built from which matchups added how much,
  so keep the Matchup data flowing. Postponed, NOT dropped (vision: explain why). User's example format for later:
  "DK +3.2% vs Axe, +1.1% with Juggernaut". **Phase 2 = done** after the commit.
- (was) Phase 2 left: readable reasons ("+5.1% vs Axe" instead of winCount). Cleanup:
  unused imports in cli.py; `shrunk_score` typical_score=36 is OpenDota-only.
- **Decision (user): screenshot hero recognition NOW** (Phase 5 moved before Phase 3). Reason: typing names is "super
  annoying"; using the app every game helps spot bad picks. Safe method: only read an image file, never touch the game.
  Plan: real draft screenshots -> official hero portraits -> match (e.g. OpenCV template matching) -> hero ids -> engine.
  Step 1: user takes 2-3 screenshots during real drafts (Steam F12) at their normal resolution.
- 2026-12-16: first screenshot (strategy time, 1920x1200): `~/Pictures/Screenshots/Screenshot From 2026-12-16 19-38-41.png`.
  User: only the 10 top-bar portraits are needed (Radiant always left, Dire right). Still need one taken DURING picking
  (empty slots). Empty box = "no hero yet", so any pick order (e.g. 4th pick) works.
- **Decision (user):** user types `r`/`d` once to say their side (simple first; auto-detect later if worth it).
  Next: user crops the first top-bar box (Pillow `crop` or OpenCV slicing), coordinates measured in GIMP.
- **Decision (user): OpenCV** over Pillow, because we need template matching (2026-12-16).
- Reference icons ("the album") downloaded: `scripts/fetch_hero_icons.py` (Claude wrote it, user's call: "scrape it")
  -> `data/hero_icons/<id>.png`, 127/127, from Valve's CDN (`.../dota_react/heroes/<npc name>.png`), chosen over
  Liquipedia because it's the same art as the in-game top bar. All 256x144; 6.png (Drow) came as 128x72 and was upscaled to 256x144 (system Pillow; the `dota2` env has no Pillow/OpenCV yet).
  Script skips files that already exist (first run timed out). Not committed yet.
  User hand-cropped with the screenshot tool twice; still needs the box coordinates IN CODE (live crop = "face at the door").
  Top strip idea (user): cut the strip, then split into 10; boxes are NOT evenly spread (timer in the middle).
- **Decision (user, 2026-12-17): box positions as FRACTIONS of width/height**, not fixed pixels (user: fixed pixels break
  on other resolutions, and starting with pixels means changing it later anyway). Known limit: 16:9 vs 16:10 lay out the
  top bar differently; only tested on 1920x1200 (16:10). Full-strip search (no positions) = later, if needed.
  No GIMP installed: find the pixels by guess -> crop -> look -> adjust, then divide by 1920/1200.
- 2026-12-17: `scripts/identify_hero.py` (user wrote it) recognizes Storm Spirit (id 17) from the screenshot.
  `crop_hero_icon` cuts `image[0:80, 100:225]` (y first, then x) -> `data/screenshot/hero_icon.png`;
  `load_heroes_icons` reuses `load_heroes()` for the real ids (127 icons; `range(1,123)` missed gaps + ids up to 155);
  `identify_hero` resizes each icon to the box (resize wants (w, h)), score = `sum(cv2.sumElems(absdiff))` (all 3
  channels), smallest wins (`best_score is None or score < best_score`), returns the id.
  Claude privately tested: this simple method gets all 10 heroes in the screenshot right, badges ("i", rank) included.
- Learned: relative paths depend on where you run from; `imread` returns None silently (-> NoneType .shape error);
  `imwrite(where, what)` and saving to the input's name overwrites the original; `.shape` = (height, width, channels),
  OpenCV is BGR; `float('inf')` is 8 bytes like any float (user thought it wastes memory); `[0]` = blue channel only.
  The Haar Cascade skeleton from another AI was the wrong tool (finds "a face", not which hero): dropped.
  "Receipt with 4 lines" and "only the blue part of the photo" explanations worked; user asks "what's the purpose" when
  a step's reason isn't said: give the why first.
- Cleanup done by Claude (user's call): unused param removed, root `hero_icon.png` deleted. `data/screenshot/` left
  uncommitted (shows other players' names).
- **Next:** all 10 boxes as fractions (measure each box, divide by 1920 / 1200), then the `r`/`d` side input -> allies/enemies.
- 2026-12-17 later: 10-box crop done with nested loops (team starts 100 / 1145, step 138, width 125). Committed + pushed
  with `data/screenshot/` (user: the other names were bots, fine to publish).
- New screenshots in ~/Pictures/Screenshots: `...2026-12-17 17-54-52.png` (all slots empty), `...17-56-08.png` (user
  HOVERING Monkey King in own slot: faded gray portrait). Locked = full color.
- **Decision (user):** hovered heroes are ignored; only LOCKED heroes count.
- Claude measured per box (HSV saturation mean / pixel std): saturation overlaps (locked Tiny 78 vs empty up to 86),
  but **`box.std()` separates cleanly: locked 53-76, empty 21-38, hover 21-38** (hover looks like empty). Threshold ~45.
- `is_locked(hero_box)` = `std() > LOCKED_MIN_STD` (45, named constant); `identify_hero` returns None when not locked.
  Tested: strategy shot -> 10 ids (17,101,4,111,42 | 20,19,3,36,48), empty shot -> 10 None, hover shot -> 10 None.
  Learned: std answers "is anyone there?", diff score answers "who?" (doorbell camera: motion sensor, then face);
  a function name must match what it returns (`is_locked` was True for empty -> flipped to `>`); guard clause idea.
  Claude fixed the indentation and removed the `imwrite` debug saving (user's call: "I know how it works").
- **Next:** `r`/`d` side input -> allies/enemies, then feed the screenshot ids into the engine.
- CLI now reads the draft from the screenshot (user wrote it): asks `r`/`d` until valid, `picked_heroes()` -> 10 slots
  (None = empty), split `[:5]`/`[5:]` by side, THEN `filter_nones` (split first: None keeps slot positions). End to end
  on example.png with `r`: recommends Lina. Learned: lists can hold None; removing items while looping skips the next one
  (queue analogy: `[None,None,None,4,None]` -> `[4, None]`), build a new list instead. Claude renamed filter_nones vars
  (user's call) to `hero_ids`/`picked_ids` + type hints.
- Still open: `cli.py` (src) imports from `scripts/identify_hero.py`: move recognition into `src/draftiq/` (only works
  when run from the repo root now); screenshot path is hard-coded in `picked_heroes()` (should be a parameter / newest
  Steam screenshot); no test for `filter_nones` yet; reasons still say "winCount: N".
- Claude wrote `newest_screenshot()` (user's call: wanted to test in game): newest .png in ~/Pictures/Screenshots by
  mtime (Ubuntu Print Screen, not Steam F12); `picked_heroes(image_path)` takes the path; CLI prints which file it reads.
- **First in-game test passed** (turbo, 2026-12-17 18:45, strategy time): all 10 correct (Ogre, Viper, Hoodwink, Techies,
  Jakiro vs Invoker, Rubick, Skywrath, Spirit Breaker, Pudge), incl. gold rank badges 14/12 never seen before. Top pick
  Void Spirit 4.13. Turbo auto-randoms at time-out, so no test DURING picking yet.
- **Next:** readable reasons ("Void Spirit +3.2% vs Invoker, +1.1% with Viper"); then move recognition into src/draftiq.
- Old next: `load_stratz_synergies()` in data.py -> Matchup objects (score = synergy, games = matchCount) + test.

### 2026-12-14
- `scripts/check_token.py` renamed to `scripts/fetch_stratz.py` (user wrote it): loads the token, POSTs to
  `https://api.stratz.com/graphql` with `User-Agent: STRATZ_API` + `Authorization: Bearer <token>`, prints the status.
  **No `json=` body yet**, so expect 400 (401/403 would mean the token/headers are wrong). Not run yet.
- Decided: network code stays in `scripts/`, never in `data.py` (tests/CLI must not need the internet or the token).
  Don't name scripts `test_*.py` (pytest collects them).
- Learned: GraphQL = one URL, POST, body `{"query": "..."}` as a Python dict via `json=`; nested `{ }` levels.
- **Next:** add `json={"query": ...}` asking `constants` -> `hero(id: 1)` -> `displayName` (field names unverified,
  check the STRATZ playground / graphql.org/learn/queries), run, expect 200 + the hero name.

### 2026-12-12
- `shrunk_score(matchup, trust_games=50, typical_score=36.0)` in `engine.py` (user wrote it, with a test; 15 pass),
  committed and pushed as d80c297. Formula: w = games / (games + trust_games); score = w * advantage + (1 - w) * typical.
  User derived it (restaurant-reviews analogy worked). Puck vs Arc Warden 5 games: 65 -> 38.6; vs Void Spirit 318: 49 -> 47.3.
  Data: median 39 games, 27% of matchups under 20. Mean advantage 36.1, median 38 (default kept at the mean, no comment yet).
  **Not used by `score_hero` yet.** Use it only for OpenDota counters: hand-made synergies have games_played 0 and a
  -2..2 scale, so shrinking them would turn them into 36.
- STRATZ token is in `.env` as `STRATZ_TOKEN` (ignored by git via `*.env`). `scripts/check_token.py` (user wrote it,
  untracked) loads it with python-dotenv and prints True.
- STRATZ API page (read 2026-12-12): Default Token = 20/s, 250/min, 2,000/h, 10,000/day. Every request MUST send
  `User-Agent: STRATZ_API`. Token header not stated on the page (probably `Authorization: Bearer <token>`, unconfirmed).
  Personal use OK, "Powered by STRATZ" appreciated; no cheating/scripting or breaking Steam's terms.
- **Next (user, morning of 2026-12-13):** a tiny script sending ONE small GraphQL query with both headers, print the HTTP
  status (200 = works). Open question for the user: what's the smallest query to test with? Later: wire `shrunk_score`
  into `score_hero` for counters, then fetch STRATZ synergy.

### 2026-12-06
- Test `test_load_opendota_matchups` (user wrote it, uses `tmp_path` + a tiny fake JSON) caught a real bug:
  `score=int(m["advantage"])` turned 0.5 into 0. User removed `int()` (score is float). 14 tests pass.
- Learned: a unit test checks the **function** with input you control; checking the **real data** is a separate
  validation job. Assert on shape/known fake values, not on live stats that change.
- **Next:** commit, then use the OpenDota matchups in the engine (STRATZ token for synergy still blocked by network).

### 2026-12-02
- `load_opendota_matchups()` done (user wrote it): returns `dict[int, list[Matchup]]` from
  `data/opendota_matchups.json`. 127 heroes, 15,960 matchups, int keys. Not used by the engine yet, and no test yet.
- **Decision (user):** score = raw `advantage` (Wilson lower bound, e.g. 36), not win rate - 0.5. Claude pushed back
  (baseline for the research question; scale clash with hand-made synergies -2..2). User's reason: synergies will
  also come from real data with the same kind of formula, so the scoring system changes anyway. Win rate - 0.5
  stays the baseline to compare against later. `int(advantage)` vs `Matchup.score: float` is a small mismatch.
- **Synergy data:** OpenDota has no ally endpoint. `/explorer` (SQL) works: `public_matches` has `radiant_team`,
  `dire_team`, `radiant_win`, `avg_rank_tier` (Legend = 51-55), but big queries time out (15 s). STRATZ (per the user's
  paste, unverified by Claude) has synergy = actual minus expected win rate together, which needs an API token. User
  couldn't log in (network blocked). Same "expected vs actual" idea could fix counters for strong heroes.
- Learned: JSON keys become strings (`data["13"]`); `f"{x}"` reads a variable, not a key name; adding new keys
  to a dict while looping over it -> `RuntimeError: dictionary changed size during iteration`, so build a new dict.
  The "second empty box" picture worked after the user was "super lost".
- **Next:** get a STRATZ token, read its limits/terms, fetch synergy. Then a test for the loader, and use it in the engine.

### 2026-11-29
- `scripts/fetch_matchups.py` done (user wrote it): loops over the ids from `load_heroes()`, collects
  `matchup[i] = data`, sleeps 2 s between requests, prints progress, writes `data/opendota_matchups.json` once
  after the loop. Hand-made `data/matchups.json` is untouched.
- Data checked: 127 heroes, 15,960 rows, no impossible rows. Not every hero has all 126 enemies (hero 103 has 117),
  so missing matchups must be handled. 22 entries don't match their reverse (maybe new games during the
  download, not confirmed).
- **Small samples:** median 39 games per row, about 26% have fewer than 20. Example: Puck vs Arc Warden 5-0
  scores +0.5, vs Void Spirit 172/318 scores +0.04. User trusts Void Spirit more. `score_hero` ignores
  `games_played` for now. No rule chosen yet.
- Rows also have `advantage` = Wilson score lower bound (95% one-sided, rounded %). Formula from odota/core
  matched all 126 Puck rows. Not used: keep win rate - 0.5 as the baseline, compare with Wilson later.
- OpenDota's code: this endpoint covers the last 365 days (several patches) with no rank filter, so the data is
  **not Legend-only**. Revisit.
- Rate limit without a key: 60/min, 3000/day (headers `x-rate-limit-remaining-minute` / `-day`). With sleep(1)
  the run got a 429 on request 71 (hero 72), cause not confirmed (Claude had said 1 s was fine). sleep(2) worked.
  No retry, and nothing is saved until the end, so a crash loses the whole download.
- Learned: hero ids have gaps (max 155), so loop over the dict's keys, not `range`; a dict has no `.id`;
  `"w"` in the loop overwrites, `"a"` makes invalid JSON; the wait time depends on the limit, not the hero count.
- User got confused by stacked analogies (letter/whiteboard/notebook/basket). Showing **what the file would look
  like** and asking one question worked.
- Small, not done: unused `Hero` import in fetch_matchups.py.
- **Next:** answer the open question: what happened to the keys in the JSON file (`13` -> ?), and what would
  `data[13]` do? Then load the real matchups into `Matchup` objects, then choose a small-sample rule.

### 2026-11-27
- f-string polish done: `print_rec_heroes` prints `Puck (score 4)` + `  - reason`. Test updated first (red),
  then code (green). 12 tests pass. Claude wrote both edits: user knew the answer and called it a "manual thing"
  they didn't want to type (user's call, overrides the ~10-tries rule for trivial edits).
- Committed + pushed (24806f8).
- `Recommendation.reason` -> `reasons` (user changed models.py, Claude renamed the rest; `Matchup.reason`
  stays singular). Learned: renaming a field breaks every `reason=` keyword caller; tests catch it. c18db14.
- Still open: `recs` naming; `score_hero` docstring says float.
- "Did you mean ...?" done (user wrote it, ~10 tries): `difflib.get_close_matches` over ALL aliases (flat
  double-`for` list), `y` -> `find_heroes(did_you_mean[0], heroes)`, `n` -> skip like `skip`, `elif user_text != "y"`
  keeps the suggestion from being overwritten. Test `test_read_heroes_did_you_mean` ("h1, esk" -> [1, 4]). 13 tests pass.
- Learned: `difflib` is case-sensitive (`pukc` vs `Puck`); comprehension `for`s go left to right (hero before
  alias); Python's `elif` (not `else if`); `found` must hold ids, not aliases; trace the code after each answer.
- Not done yet: prompt shows `['puck']` (list) and no space before the input; only the first suggestion is used.
- **Phase 1 basically done.** User asked when the "actual AI" starts: explained Phase 2 (real data) + baseline first.
- **Phase 2 started.** OpenDota `GET /api/heroes/{id}/matchups` gives per enemy `hero_id, games_played, wins`
  (Puck: 126 rows, a few hundred games each). No synergy endpoint seen yet.
- `Matchup.score: float` + `games_played: int`; loader uses `item.get("games_played", 0)` (0 = hand-made, no real
  games); `Recommendation.score: float`. 13 tests pass. Pushed 74f5536.
- Learned: `dict.get(key, default)` (locker analogy worked); games belong to a Matchup, not a Hero; save the
  right file (edited data.py instead of test_engine.py).
- User asked whether the pipeline is wasted if AI comes later. Explained: AI only replaces `score_hero`; the rest
  stays, and `score_hero` with real data is the baseline to beat. "Car engine" + Dota draft example helped.
- **Next:** `scripts/fetch_matchups.py` -> data file (data separate from code). Start with one hero, then loop over all 127.

### 2026-11-26
- Decided: `print_rec_heroes` keeps printing (user: `main()` should only call it). Tested with pytest's
  `capsys` instead of returning a string. `test_print_rec_heroes` in test_cli.py. 12 tests pass.
- Learned: `capsys.readouterr().out` = printed text; a `"..."` string can't span lines, use `\n`;
  `print("Score: ", x)` gives two spaces (print adds one between args); NameError = missing import;
  class vs instance ("cookie cutter vs cookie"), keep it in a variable; `5` vs `[5]` for a one-item list.
- ~7 attempts, no solution code given. "Cookie cutter" and "5 vs [5]" explanations worked.
- Not done yet: `rec` holds a list, so `recs` is a better name; `score_hero` docstring says float;
  `reason` -> `reasons` rename; f-string format polish.
- Committed + pushed (6278728).
- **Next:** the f-string polish (`Puck (score 4)` / `  - reason`), updating the test.

### 2026-11-25
- CLI fixed: new `print_rec_heroes(recommendations: list[Recommendation], heroes: dict[int, Hero]) -> None`
  in cli.py prints name, score and each reason (plain `for` loop + inner loop over reasons). Commits 7ff679b,
  0644625. `top_heroes` hint fixed to `-> list[Recommendation]`. 11 tests pass.
- Learned: a dataclass has named fields, not `[0]` slots; one item per comprehension (several lines per hero
  -> plain `for` loop); indentation must line up inside a function; commas between print args; functions are
  "separate rooms" (pass `heroes` as a parameter); `list[X]` = "a list of X"; `-> None` for print-only
  functions; import `Recommendation` next to `Hero`.
- User first said print-only functions don't need type hints; Claude pushed back (hints help the reader +
  autocomplete); user added them. The picture `[ card, card, card ]` -> `list[ ??? ]` worked after two "what?".
- Design question asked, not answered: should `print_rec_heroes` print, or return a string (testability)?
- Not done yet: no test for the output; `score_hero` docstring still says float; `reason` -> `reasons`
  rename; nicer format `Puck (score 4)` / `  - reason` with f-strings.
- **Next:** decide print vs return string, then test the output (or the f-string polish).

### 2026-11-24
- `score_hero` now returns `Recommendation(heroid, score, reason)` (collects `.reason` with `append`);
  `top_heroes` returns `list[Recommendation]` sorted by `rec.score`. Tests updated (top_heroes test compares
  whole `Recommendation` objects, user's idea, stronger than ids only). 11 tests pass.
  Commits 889abc3 (tests only, engine.py was forgotten) + 58e8acc (engine). Pushed.
- Learned: `extend` with a string adds letters (again); a tuple/list has no `.score`, only each card does;
  dataclasses compare field by field with `==`; NameError = missing import; check `git status` before committing.
- User set the rule: no code until ~10 tries. The "coach sorting cards, not notes" analogy worked.
- Not done yet: `top_heroes` signature still says `-> list[int]`; `score_hero` docstring still says float;
  `reason` -> `reasons` rename (user's call).
- **CLI is broken now**: `main()` passes `Recommendation`s to `id_to_name`.
- **Next:** fix the CLI to print each hero's name + reasons (user's task, no code given).

### 2026-11-23
- `Recommendation` dataclass in models.py: `hero: int`, `score: int`, `reason: list[str]` (commit 7ab6391).
  User first tried hero1/hero2/reason (= a Matchup again), then split counter/synergy reasons as `str`;
  settled on one list. Plural rename `reason` -> `reasons` suggested, not done (user's call).
- CLI prints picked enemies/allies by name instead of ids (commit 47d3056). Pushed. 11 tests pass.
- Learned: a dataclass is only the shape, nothing creates a `Recommendation` until code calls it;
  `[a, b for x in ...]` is a SyntaxError; can't unpack two values from a function that returns one list.
- User got confused by "diff is empty" wording. Say plainly: "the change isn't in the file yet" + exact code.
- Open design question (asked, not answered): should `score_hero` return a `Recommendation`, or a new
  function build it?
- **Next:** answer that question, then make scoring collect reasons and print them in the CLI.

### 2026-11-22
- Retry prompts now show the skip word (f-string) and normalize input with `.strip().lower()` right
  after `input()`, so " Skip " works at both prompts. Test `test_read_heroes_skip_messy`. 11 tests pass.
- Learned: `.lower()` on an emptiness check does nothing; f-string needs the `f` prefix or `{SKIP_WORD}`
  prints literally; save the test file before running pytest.
- Note: without the fix, the messy test hangs (fake input always returns " Skip ") instead of failing.
- Still open: typing `skip` at the FIRST prompt is treated as an unknown hero.
- **Next:** explanations (`Recommendation`), or "Did you mean ...?" with difflib.

### 2026-11-21
- Retry escape done: typing `SKIP_WORD = "skip"` (module constant in cli.py) at a retry prompt skips that
  hero; the others in the list are kept. User chose a word over empty Enter (Claude suggested both; user's call).
  Code: `if user_text == SKIP_WORD: found = []; break`, else `find_heroes(...)`.
- Tests: `test_read_heroes_skip` ("h1, something" -> [1]) and `test_read_heroes_skip_taken` ("h1, h1" -> [1]).
  10 tests pass.
- Learned: `break` leaves the loop but `found` keeps its old value (a skipped taken hero got re-added);
  `found = True` crashes `extend` (bool not iterable); `found = []` makes `extend` add nothing; each `for`
  iteration has its own `found`; a test that never reaches the code (both names valid) can't fail, so it
  tests nothing; typos: `lambda _:`, `test_heroes`, `==` in assert; save the file in VS Code.
- User got confused by the explanation of "taken vs unknown skip test". When confused: give the exact
  code with the change marked, one sentence of why.
- Not done yet: `skip` isn't mentioned in the prompts (user can't discover it); no `.strip().lower()` on
  the skip check ("Skip " fails); typing `skip` at the FIRST prompt is treated as an unknown hero.
- **Next:** mention `skip` in the retry prompts + strip/lower, then explanations (`Recommendation`).

### 2026-11-20
- Duplicate-hero check done. `read_heroes(prompt, heroes, hero_pool: list[int])`: `main()` makes one
  `hero_pool` list and passes it to both calls (enemies, then allies), so a hero can't be picked twice
  across or within lists. One loop: `while not found or any(hero_id in hero_pool for hero_id in found)`,
  with `if not found` -> "Unknown hero", `else` -> "Hero is already taken". Returns only `hero_ids`.
- Test `test_read_heroes_duplicate` uses `monkeypatch` to fake `input()`; `test_heroes` moved to module
  level so both CLI tests share it. 8 tests pass.
- Learned: `extend` with a string adds letters; compare ids not names (aliases, spaces); `x is not in` is a
  syntax error (`not in`); `[13] in [13]` is False (list vs item) -> `any(...)`; `any([])` is False, so
  keep `not found`; lists are mutable, so changes inside a function are seen by the caller (no return needed);
  indentation decides whether a line is inside the `for` loop; variables inside a function aren't visible
  in other functions.
- User was feeling burnt out; keep sessions short.
- **Next:** split parsing from `input()` in `read_heroes` for testability, or the Enter-forever retry escape.

- `read_heroes` rewritten from the nested comprehension to a plain `for` loop (user found the one-liner hard
  to read). Unknown name -> `while not found: input(...)` asks again. Empty names (`""`, `"  "`, `puck,,sniper`)
  are skipped with `if not user_text.strip(): continue`, so "no allies yet" works. Commit 17d3fd1, pushed. 7 tests pass.
- Learned: nested comprehension = nested loops left to right; `while` not `if` for retries; forgot to call
  `input()` (string literal -> infinite loop); append vs extend again (nested ids also broke the picked-hero
  filter in `top_heroes`); `"" is None` is False, use `not text.strip()`.
- User asked if the code is industry quality. Answer: mostly yes, but `read_heroes` mixes parsing with `input()`
  (hard to test); `prompt` param should be `text`; run a formatter (`ruff format`).
- User raised: a hero can't be picked twice (duplicates across enemies/allies). Added to planned input checks.
- Not done yet: pressing Enter at the retry prompt asks again forever (no escape); split parsing from `input()`
  and test it; duplicate-hero check; ambiguous "1) 2)?" prompt; bans; explanations (`Recommendation`).
- **Next:** user picks: split `read_heroes` for testability, or the duplicate-hero check.

### 2026-11-18
- Task 4 started. `find_heroes(text, heroes) -> list[int]` in src/draftiq/cli.py: one-line list comprehension,
  lowercases `text`, exact match against `hero.aliases` (returns a list because aliases can be ambiguous).
- `tests/test_cli.py::test_find_heroes` (fake heroes, checks "hero1" -> [1], "es" -> [4]). 7 tests pass. Pushed.
- Learned: `from draftiq.models import Hero` (not `from draftiq`); dataclass fields use `.`, not `["..."]`;
  `str == list` is always False, use `in`; lowercase the input, not the list (list has no `.lower()`);
  `in` on a string is a substring match ("a" matched 4 heroes) so drop the `hero.name` check.
- User declined (for now) testing the ambiguous case (two heroes sharing "es"). Add it when building the
  "1) 2)?" prompt in the CLI.
- CLI working end to end (commit 15d8c9a): `read_heroes(text, heroes)` splits on "," and flattens with a
  double-`for` comprehension; `main()` loads data, candidates = heroes with 2 in positions, prints top 3 names.
- `load_heroes()` now loads ALL 127 OpenDota heroes (meta optional): `metas_by_id.get(id, {})` + `.get(key, [])`
  defaults; heroes without meta get `positions=[]`, aliases = lowercased name. Meta-id ValueError check moved
  before the loop (loops over metas). "sniper" as enemy now works -> Puck, QoP, Lina. 7 tests pass. Pushed.
- Learned: `.strip()`; append vs extend (list of lists); nested comprehension = nested loop in the same order;
  naming a variable like a function -> UnboundLocalError; positional args must match the signature order;
  no `if` inside a call's arguments; `x in list_of_dicts` is always False for an int; `dict.get(key, default)`.
- User liked the simplified loader a lot ("so much better"): simplifying together works well.
- Not done yet: test for a hero WITHOUT meta (positions [] + name alias); ambiguous-alias test + "1) 2)?" prompt;
  warn on unknown names (typing "sf" is silently ignored); bans; explanations (`Recommendation`).
- **Next:** warn about unknown hero names in the CLI, then the ambiguous "1) 2)?" prompt.

### 2026-11-17
- User decided: recommendation = just the top 3 heroes for now. Claude pushed back: explanations are
  postponed, not dropped (they are what makes DraftIQ more than a win-rate list).
- `top_heroes(candidates, enemies, allies, counters, synergies, n=3) -> list[int]` in engine.py: skips
  already-picked heroes (allies/enemies), scores with `score_hero`, sorts high to low, slices `[:n]`.
- `test_top_heroes_ranks_and_skips_picked`: the picked hero has the highest score and must be excluded. 6 tests pass. Pushed.
- Learned: filter BEFORE slicing (filter after `[:n]` returns fewer than n); `score_hero` doesn't know
  what is picked; NameError = forgot to import; save the file in VS Code before checking.
- Not done yet: bans parameter (user: later); explanations (`Recommendation`); old docstring/float/hero1 items.
- **Next:** Task 4, CLI: type allies/enemies by alias, print top 3.

### 2026-11-16
- Task 3 started. `score_hero(heroid, enemies, allies, counters, synergies) -> int` written in engine.py:
  sums the scores of matchups about `heroid` whose `other` is in enemies (counters) / allies (synergies).
  Verified on real data (Puck vs Sniper + Earthshaker = 4, Tinker vs Clockwerk = -2). Commit d2b2818, pushed.
- `test_score_hero_adds_counters_and_synergies` in tests/test_engine.py (made-up ids, built `Matchup`
  objects directly, includes a matchup about another hero that must be ignored). 5 tests pass.
- Learned: `enemies` holds ids, scores live in the `Matchup` list (loop over matchups, not enemies);
  `counters` (list) vs `counter` (one item); the sign is already in the data (score is from the hero's
  point of view, don't subtract counters); engine takes data as parameters and does not import data.py;
  a test needs a case that should NOT count; hints describe what is passed (`list[int]` for ids).
- User got frustrated/confused by the type-hint explanation (tables + design tangent about `Hero` vs id).
  For tiny fixes: just give the exact line and one sentence of why. Answer a yes/no question with yes/no first.
- A hero with no matchups scores 0, same as a hero whose matchups cancel out (revisit: "neutral" vs "unknown").
- Not done yet: `score_hero` docstring is inaccurate (says "float", describes counters as hero IDs);
  float scores in the loader test fixture; `hero1` -> `hero` rename.
- **Next:** explanations. Return the reasons with the score (`Recommendation` type), then rank candidates.

### 2026-11-15
- `load_matchups()` written in data.py (returns `counters, synergies` as lists of `Matchup`). Works on real data.
- `test_load_matchups` added (checks `.other` mapping for `vs` / `with`). 4 tests pass.
- Learned: tuple return + unpacking, `data["counters"]` = shape of the JSON file, type hints are not enforced
  (returned dicts at first), KeyError = key not in dict (`item["hero1"]` vs file key `"hero"`),
  unsaved file in VS Code, a second `def` with the same name silently replaces the first test,
  length-only asserts would pass the buggy dict version.
- Not done yet: test fixture uses float scores (0.5) but `score` is `int` (-2..+2); `hero1` -> `hero` rename still open.
- **Next:** commit, then Task 3 (scoring in engine.py, `Recommendation` type).

### 2026-11-11
- Wrote `tests/test_data.py`: unknown id raises, lowercase name added as alias. 3 tests pass (commit e604b30 + alias test).
- Loader now raises ValueError on unknown id (if/else).
- Learned: fixtures (`tmp_path` is a test parameter, not an import), `tmp_path / "x.json"`, `pytest.raises`,
  red → green, a passing test only proves what it checks (an always-raising loader passed the first test),
  read the `FAILED ...::name` line, string compare is case-sensitive.
- User got confused when given several fixes at once: give ONE fix per message.
- Wrote `data/matchups.json` (6 counters, 3 synergies).
- User asked "are we going the right direction?" Explained: hand data = known answers to test the engine.
- `Matchup` dataclass added (hero1, other, score, reason). Suggested renaming hero1 -> hero (user's call).
  User's first try was a recommendation-shaped class; dropped for now, comes back in Task 3 as `Recommendation`.
- Started `load_matchups()`: gave skeleton (returns `tuple[list[Matchup], list[Matchup]]`), not written yet.
- **Next session:** write `load_matchups()` in data.py, test with python -c, add a test, commit. Then Task 3.

### 2026-11-10
- Finished last session's TODOs: `raise_for_status()` (user tested it with a bad URL, got 404),
  `requests` in dev extra, deleted `data/heroes.json`.
- Wrote `data/hero_meta.json` for 10 mids (id, positions, aliases only).
- `models.py`: `Hero` dataclass (id, name, positions, aliases).
- `data.py`: `load_heroes()` returns `dict[int, Hero]`, merges both files, adds lowercased name as alias. Works (commit 416c6dd).
- Learned: dict vs list for lookup by id, `json.load`, dict comprehensions, list + str TypeError,
  `"w"` mode truncates files, conda env must be `dota2` (ModuleNotFoundError otherwise).
- Open question: should the loader raise on an unknown id in hero_meta.json instead of skipping silently?
- **Next:** tests for `load_heroes()` in `tests/test_data.py`, then Task 3 (scoring).

### 2026-11-09
- Found the project as an empty scaffold (all files 0 bytes, no commits yet).
- Created CLAUDE.md; added the project brief and mentoring rules.
- Defined the MVP; user refined it to 2 enemies + allies (synergy).
- Task 1 DONE: pyproject.toml (with dev extra), editable install, smoke test passes, .gitignore
  (__pycache__/, *.egg-info/), first commit. Git identity configured.
- Learned: reading long error output, `=` vs `==`, warnings matter, tools generate files.
- Open question to revisit: version is duplicated in pyproject.toml and __init__.py.
- Task 2 started. Design decisions made together:
  - Heroes identified internally by **OpenDota numeric id** (never invent ids). Users type short
    **aliases** (lowercase; input is lowercased with .lower()). If an alias is ambiguous
    (e.g. "es" = Earthshaker / Earth Spirit / Ember Spirit) the CLI asks "1) 2) 3)?" and then stores the id.
  - Position is used only for **filtering** candidates in the MVP. `positions` is a list (e.g. Windranger [1,2,4]).
    Counters are hero-vs-hero, ignoring lanes (lane matchups belong to Phase 3).
  - Two data files: `data/opendota_heroes.json` (downloaded, never hand-edited: id, localized_name, ...)
    + `data/hero_meta.json` (hand-written: aliases, positions, keyed by id). The loader merges them by id.
- Wrote `scripts/fetch_heroes.py` (uses `requests`; urllib got HTTP 403 from the default User-Agent).
  Downloaded 127 heroes. Committed (dd4ad37) and pushed.
- TODO (small, user agreed but not done yet):
  - add `response.raise_for_status()` to fetch_heroes.py
  - add "requests" to the dev extra in pyproject.toml
  - `data/heroes.json` is empty and will be replaced by `hero_meta.json`; delete or rename it
  - the script path only works when run from the project root (pathlib.Path(__file__)), later
- **Next session:** finish the TODOs, then create `data/hero_meta.json` for ~10–15 mid heroes
  (aliases + positions), then write models.py (Hero dataclass) + loader that merges both files + tests.

### 2026-11-08
- Created the folder structure and git repo.
