# Nika mühl fans — pre-playoff data

Sleeper league `1389330685424074752`, season **2026**, 12 teams, regular season **Weeks 1–14**. Playoffs start Week 15. This ID identifies a league, not a user account.

## Files

- `data/1389330685424074752/fantasy.duckdb`: native DuckDB database for local SQL queries.
- `data/1389330685424074752/fantasy.sqlite`: original export used by the existing research scripts.
- `data/1389330685424074752/tables/`: one CSV per populated table.
- `data/1389330685424074752/raw/`: original API payloads, plus request URL and retrieval timestamps in `.meta.json` sidecars.
- `data/1389330685424074752/manifest.json`: scope, row counts, column inventory, and record reconciliation findings.

## Refresh and reproduce

Python 3, no third-party dependencies:

```sh
python3 scripts/collect.py
python3 scripts/collect.py --offline
python3 scripts/validate.py
```

A refresh replaces the current export and raw snapshots. Copy the data directory first if preserving multiple capture dates. Offline mode rebuilds using saved payloads without network calls. Player metadata is fetched once per online run; avoid frequent refreshes. The validation script intentionally checks this league's completed 14-week, 12-team season.


## Query locally with DuckDB

DuckDB and its SQL shell are installed in the isolated `.venv-duckdb` environment. From the repository root, open the database:

```sh
.venv-duckdb/bin/duckdb -readonly data/1389330685424074752/fantasy.duckdb
```

Then run SQL (end each query with a semicolon):

```sql
SHOW TABLES;
DESCRIBE team_weeks;

SELECT trim(s.team_name) AS team, r.wins, r.losses,
       r.h2h_W AS head_to_head_wins, r.median_W AS median_wins,
       round(r.points_for, 2) AS points_for
FROM regular_season_records r
JOIN rosters_snapshot s USING (league_id, season, roster_id)
ORDER BY r.wins DESC, r.points_for DESC;
```

Use `.quit` to exit. `-readonly` keeps exploratory sessions from changing the dataset. The file can also be opened by a DuckDB-capable SQL editor, or Python:

```sh
.venv-duckdb/bin/python -c "import duckdb; duckdb.connect('data/1389330685424074752/fantasy.duckdb', read_only=True).sql('SELECT count(*) FROM transactions').show()"
```

After refreshing the Sleeper/SQLite export, refresh DuckDB explicitly:

```sh
.venv-duckdb/bin/python scripts/build_duckdb.py
```

The importer preserves names, NULLs and source types (`TEXT` → `VARCHAR`, `INTEGER` → `BIGINT`, `REAL` → `DOUBLE`), verifies every row against a consistent SQLite snapshot, and updates source-named tables transactionally. Existing research scripts still use SQLite. Their SQL is written for SQLite; DuckDB has stricter grouping rules, so do not assume every existing query is portable unchanged. No DuckDB extension or runtime network access is needed for conversion or querying. Close open database sessions before rebuilding. Custom tables with other names are preserved.

To reproduce the environment on another machine:

```sh
python3 -m venv .venv-duckdb
.venv-duckdb/bin/python -m pip install -r requirements-duckdb.txt
.venv-duckdb/bin/python scripts/build_duckdb.py
```

The Python package and CLI are independently versioned here; this combination was verified against the generated file. Keep the shell read-only to avoid writing a newer storage format than the Python importer supports. See [DuckDB's Python documentation](https://duckdb.org/docs/stable/clients/python/overview).

## Dataset grains and joins

All tables carry `league_id` and `season`. Treat Sleeper IDs as strings when importing CSVs to avoid spreadsheet precision loss. Join team data on `league_id, roster_id`, player data on `league_id, player_id`, transaction data on `league_id, transaction_id`, and draft data on `league_id, draft_id`. Week is an NFL regular-season week.

| Table | One row per / contents |
|---|---|
| leagues | League; cutoff, scoring, roster slots, settings |
| managers | Manager; user ID, display name, team name |
| rosters_snapshot | Current roster; owner, official record, budget used |
| roster_players_snapshot | Current roster/player; starter, reserve, taxi flags |
| team_weeks | Roster/week; score, opponent, margin, head-to-head and median result, all-play wins/ties |
| regular_season_records | Roster; reconstructed pre-playoff records and points |
| player_weeks | Roster/week/player; starter flag and fantasy points |
| lineup_slots | Roster/week/slot; ordered lineup and starter score |
| transactions | Transaction; type, status, week, timestamps, bid, scope flag |
| transaction_rosters | Transaction/participating roster |
| transaction_players | Transaction/player/action; adds and drops |
| transaction_draft_picks | Transaction/pick movement, if present |
| faab_transfers | Transaction/budget transfer, if present |
| faab_summary | Roster; successful bids, budget transfers, inferred balance, move counts |
| drafts, draft_picks | Draft metadata; individual selections |
| draft_traded_picks, traded_picks | Pick ownership snapshots, if present |
| winners_bracket, losers_bracket | Bracket entries, if available |
| players | Referenced player; name, current NFL team and position |

The manifest is the exact column dictionary. Nested source objects use JSON columns; raw payloads preserve fields not flattened. Empty optional datasets are omitted from SQLite/CSV, with their source response retained in raw JSON. Win/loss/tie categories explicitly include zeros.

## Definitions and limits

- League median games count toward official wins/losses. `wins` includes head-to-head plus median wins; `h2h_W` and `median_W` keep them separate. Ties are explicit. All-play compares each team with every other team that week.
- Scores use commissioner `custom_points` when supplied, otherwise reported `points`. Only weeks through `last_scored_leg` count toward derived records. Team totals need not equal player-point sums if a commissioner overrides scores.
- Transactions are fetched for Weeks 0–18 and deduplicated by ID. For the recap, filter `is_pre_playoffs=1` and `status='complete'`. Week 0 includes offseason activity. Scope is based on Sleeper's transaction `leg`, not an exact timestamp cutoff. Creation/update timestamps are Unix milliseconds in UTC.
- FAAB spending includes completed waiver bids only. Inferred balance = configured initial budget + completed incoming transfers − outgoing transfers − successful bids. Commissioner adjustments and incomplete API history can prevent exact reconciliation. Current `snapshot_budget_used` is separate from historical inferred spending.
- Current owners, team names, NFL team/position, rosters, and brackets are capture-time snapshots, not historical identities. Weekly lineups are historical. Historical reserve/taxi status, private pending or losing bids, chat messages, and projections are not guaranteed by the documented API and are not reconstructed.
- This export covers the supplied league's 2026 season. Previous league IDs remain in raw metadata; earlier seasons are not included.

## Wrapped building blocks

The datasets support season scoring leaders, close wins and blowouts, toughest schedules (points against), all-play versus head-to-head luck, weekly starter MVPs, bench explosions, biggest FAAB bids, most active managers, trades, and draft value. These are inputs for a future recap; no website or final story has been created yet.

Source: [Sleeper's documented read-only API](https://docs.sleeper.com/).

## Wrapped research and query results

[`analysis/README.md`](analysis/README.md) contains the first researched awards, standings counterfactual, FAAB return leaderboard, methodology and missing-data requirements. [`analysis/results.json`](analysis/results.json) preserves all result rows, with reusable SQL in [`analysis/queries/`](analysis/queries/).

Reproduce and verify:

```sh
python3 scripts/analyze_wrapped.py
python3 -m unittest discover -s tests -p 'test_wrapped.py'
```

Injury/healthiest-team awards can now use the historical injury timeline below (`team_week_injuries`, `player_week_availability`, `injury_reports`).

## 2026 injury timeline (external nflverse data)

Sleeper only exposes *current* injury status, so week-by-week history comes from public [nflverse data releases](https://github.com/nflverse/nflverse-data/releases) (CC-BY 4.0), downloaded as gzip CSV into `data/1389330685424074752/raw/injuries/` with `.meta.json` sidecars (URL, `fetched_at_utc`, `sha256`, bytes):

| Release asset | Used for |
|---|---|
| `injuries/injuries_2026.csv.gz` | Official weekly NFL injury report: game status (Out/Doubtful/Questionable), practice participation, body part |
| `weekly_rosters/roster_weekly_2026.csv.gz` | NFL roster status per week (`ACT`/`RES`/`INA`/`CUT`...; `R01`/`R48` = injured reserve, `R04` = PUP) and the `sleeper_id` ↔ `gsis_id` ↔ `pfr_id` crosswalk |
| `snap_counts/snap_counts_2026.csv.gz` | Whether a player actually played (any offense/defense/special-teams snap) |
| `schedules/games.csv.gz` | NFL games per week, for bye detection |

Rebuild order (the injury step must be re-run after `collect.py`, which recreates `fantasy.sqlite` and `manifest.json`):

```sh
python3 scripts/collect.py --offline
python3 -I scripts/collect_injuries.py --offline   # omit --offline to re-download from nflverse
.venv-duckdb/bin/python scripts/build_duckdb.py
python3 -I scripts/validate_injuries.py
```

`collect_injuries.py` is stdlib-only. It writes three CSVs to `tables/`, adds the same three tables to `fantasy.sqlite` (so `build_duckdb.py` imports them unchanged), and records sources, coverage, ID match rates and method in `manifest.json` under `injuries` (column lists under `tables`). `--offline` verifies each raw file's sha256 before parsing.

| Table | Grain | Key columns |
|---|---|---|
| `injury_reports` | NFL player/week (every 2026 report row, all 32 teams, Weeks 1–14) | `player_id` (Sleeper, NULL if unmapped), `gsis_id`, `is_league_player`, `nfl_team`, `report_status`, `report_primary_injury`, `practice_status` |
| `player_week_availability` | League player/week: every non-DEF player in `players` × Weeks 1–14, rostered or not | `nfl_team`, `nfl_bye`, `nfl_roster_status(_code)`, `report_status`, `played`, snaps, `availability`, `injury_absence`, `roster_id`/`is_starter`/`fantasy_points` (from `player_weeks`; NULL = not on a fantasy roster), `player_value_ppg`, `is_core_for_roster`, `est_points_lost`, `league_zero_points_nonbye` |
| `team_week_injuries` | Fantasy roster/week (168 rows) | `injury_absences`, `injured_reserve_absences`, `designated_players`, `questionable_played`, `core_starter_absences`, `started_while_out`, `est_points_lost_core`, `est_points_lost_all`, `core_out_players`, `started_while_out_players` |

Join on `league_id, player_id, week` or `league_id, roster_id, week`. Team-week counts exclude DEF.

Method:
- **Played** = at least one snap in nflverse/PFR snap counts. Every Week 1–14 game has snap data, and no not-played week has non-zero fantasy points.
- **`availability`** classifies each week in order: `no_nfl_team` (not on any 2026 NFL roster), `bye`, `played`, `injured_reserve` (RES `R01`/`R48`), `pup` (RES `R04`), `designated_out` / `_doubtful` / `_questionable` (did not play with that game status), `continuing_injury` (did not play and has not played since an earlier injury absence), `not_on_active_roster` (cut/practice squad), `exempt`, `reserve_other`, `did_not_play_other` (healthy scratch or undisclosed). **`injury_absence`** = `injured_reserve`, `pup`, `designated_*` or `continuing_injury`. Teams on bye have no weekly roster rows; the player's team is carried forward from the previous week.
- **`player_value_ppg`** = mean league fantasy points over weeks the player played while on any fantasy roster.
- **`is_core_for_roster`**: the player started for that roster in ≥50% of the weeks he played while on it (needs ≥2 such weeks); otherwise `player_value_ppg` ≥ the median started score at his position (benchmarks are in the manifest).
- **`est_points_lost`** = `player_value_ppg` for each injury-absence week on a fantasy roster. `est_points_lost_core` sums core players only and is the suggested "points lost to injury" measure; `est_points_lost_all` also includes bench depth. These are gross estimates, not net of the replacement who started instead.
- **League-only fallback:** `league_zero_points_nonbye` flags a rostered player with 0 points whose NFL team played. This flag uses Sleeper scoring plus the schedule. It over-counts, because a player can take snaps and still score 0.

Caveats: an injured player who was dropped stops counting against his old team. A starter stashed on IR counts in `core_starter_absences` every week he is held, so `est_points_lost_core` is a better comparison than raw counts. Value estimates for players with only one or two healthy weeks are noisy. Questionable players who played are not absences. Snap counts cannot tell an injury exit partway through a game from a full game. The NFL `RES` codes other than `R01`/`R48`/`R04` are not documented by nflverse. They count only as a continuing injury. Fantasy roster ownership is weekly (from matchups); the team names you join from `rosters_snapshot` are as of capture time.
