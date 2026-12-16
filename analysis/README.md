# Pre-playoff Wrapped research

Nika mühl fans · 2026 · Weeks 1–14 · all 12 teams

These are descriptive awards for managers/teams. Every ranked row and underlying acquisition is in `results.json`; executable SQL lives in `queries/`. Rebuild with `python3 scripts/analyze_wrapped.py`.

## Answers ready for stories

- **Luckiest schedule: On jah** — 10 H2H wins versus 7.82 expected against random weekly opponents (**+2.18 wins**).
- **Unluckiest schedule: clankerdraft** — 3 H2H wins versus 5.82 expected (**-2.82 wins**).
- **Without median games:** faith hurts sometimes enters the six-team playoff field; chickenburrito1 exits. Same scores, opponents and lineup decisions; this is a standings recalculation, not a behavioral simulation.
- **Best paid-waiver efficiency: Jeantynal Addict** — 291.58 conservatively attributed starter points for 576 FAAB, or **50.62 points per 100 FAAB**.
- **Most paid-waiver lineup production: Jeantynal Addict** — 291.58 points. Efficiency and volume are separate awards; neither proves bids were economically optimal.
- **Tightest finish:** Week 7, clankerdraft versus Ganjas City Kiefs, margin **0.18** points.
- **Largest player contribution to one team's lineup:** Jahmyr Gibbs for On jah, **352.90 points** across 12 starts.
- **Most active manager: Jeantynal Addict**, 47 completed transactions.
- **Most injuries: clankerdraft** — 319.63 estimated core points lost (gross), 27 core starter-weeks out. Most starter-weeks out: Ganjas City Kiefs (32).
- **Healthiest team: LukeOfLegends** — 46.56 estimated core points lost, 4 core starter-weeks out.
- **Most bench points left: Puka n Buka** — 270.64 versus a hindsight-optimal lineup (86.2% efficiency). Most losses a single bench swap would have flipped: clankerdraft (5).
- **Most points above replacement from FAAB: Jeantynal Addict** — 104.80. Best single claim: Jonah Coleman for chickenburrito1 ($205, +64.78).
- **Best draft value: Chuba Hubbard** for Chuba Hut (round 7, 303.50 starter points, +205.13 vs round average).
- **Trade winner: chickenburrito1** — +45.00 net starter points (Ollie Gordon II for Travis Etienne Jr.).
- **Commissioner score adjustments:** 2 weeks with official score ≠ starter sum; none changed a H2H or median result.

## Schedule luck leaderboard

| Team | H2H wins | Expected wins | Luck (wins) |
|---|---:|---:|---:|
| On jah | 10 | 7.82 | +2.18 |
| faith hurts sometimes | 8 | 5.91 | +2.09 |
| Miami FEETBALLERS | 11 | 9.18 | +1.82 |
| Jeantynal Addict | 12 | 10.55 | +1.45 |
| Ganjas City Kiefs | 6 | 5.55 | +0.45 |
| Puka n Buka | 7 | 6.73 | +0.27 |
| Jettas is Bettas | 5 | 5.55 | -0.55 |
| McChuds | 7 | 8.00 | -1.00 |
| Chuba Hut | 5 | 6.09 | -1.09 |
| chickenburrito1 | 6 | 7.36 | -1.36 |
| LukeOfLegends | 4 | 5.45 | -1.45 |
| clankerdraft | 3 | 5.82 | -2.82 |

## Playoffs without median

| Rank | Team | H2H | Points for | With median rank |
|---:|---|---|---:|---:|
| 1 | Jeantynal Addict | 12-2 | 2111.08 | 1 |
| 2 | Miami FEETBALLERS | 11-3 | 1950.20 | 3 |
| 3 | On jah | 10-4 | 1964.84 | 2 |
| 4 | faith hurts sometimes | 8-6 | 1707.90 | 7 |
| 5 | McChuds | 7-7 | 1863.42 | 4 |
| 6 | Puka n Buka | 7-7 | 1689.02 | 6 |
| 7 | chickenburrito1 | 6-8 | 1727.58 | 5 |
| 8 | Ganjas City Kiefs | 6-8 | 1602.86 | 8 |
| 9 | Jettas is Bettas | 5-9 | 1695.44 | 10 |
| 10 | Chuba Hut | 5-9 | 1690.46 | 9 |
| 11 | LukeOfLegends | 4-10 | 1625.48 | 11 |
| 12 | clankerdraft | 3-11 | 1686.28 | 12 |

## FAAB market leaderboard

| Team | Paid FAAB | Conservative points | Acquisition-week-inclusive points | Points / 100 FAAB | Free pickup points |
|---|---:|---:|---:|---:|---:|
| Jeantynal Addict | 576 | 291.58 | 291.58 | 50.62 | 104.20 |
| On jah | 488 | 201.36 | 201.36 | 41.26 | 73.80 |
| chickenburrito1 | 1000 | 270.10 | 270.10 | 27.01 | 195.42 |
| Chuba Hut | 751 | 184.52 | 184.52 | 24.57 | 157.40 |
| Jettas is Bettas | 1000 | 228.82 | 232.22 | 22.88 | 317.50 |
| clankerdraft | 320 | 70.50 | 70.50 | 22.03 | 134.20 |
| McChuds | 700 | 128.50 | 126.50 | 18.36 | 6.00 |
| LukeOfLegends | 310 | 41.18 | 45.88 | 13.28 | 173.56 |
| Miami FEETBALLERS | 703 | 63.38 | 63.38 | 9.02 | 60.70 |
| Ganjas City Kiefs | 400 | 26.12 | 26.12 | 6.53 | 135.94 |
| Puka n Buka | 268 | 13.10 | 13.10 | 4.89 | 244.50 |
| faith hurts sometimes | 0 | 0.00 | 0.00 | N/A | 178.40 |

## Methodology and limits

- Schedule luck = actual H2H wins + half ties minus sum of weekly all-play win shares (all-play wins + half ties divided by 11). This measures realized opponent draw, not injury luck or statistical proof of skill. Expected wins sum to 84; luck sums to zero.
- Playoff standings use win percentage then points for. Six slots are confirmed in settings. No unresolved points-for ties exist; the with-median qualifier set matches the saved winners bracket. This validates the field, not commissioner seeding. No median keeps the actual 14-week schedule and points fixed.
- FAAB counts only completed pre-playoff waiver adds, including wasted paid claims with no subsequent starts. Each roster-player interval ends at its next completed add/drop event, including trades. Events are ordered by completion timestamp, then transaction ID. Only starts strictly after the acquisition leg and before the next event leg count in the conservative award. This deliberately omits both boundary weeks because NFL kickoff/lock timestamps are absent. The inclusive sensitivity adds acquisition-week starts but still omits removal-week starts; it is not a precise or maximal upper bound.
- Free-agent acquisitions and $0 waivers are reported separately; their return ratio is undefined, not infinite. Trade acquisitions are excluded from FAAB return because their consideration is not reducible to a waiver price. All observed waiver transactions add one player, so no cost allocation is necessary. Denominator is successful bids, not net budget after transfers.
- Starter production is realized contribution, not incremental value over a replacement player, bid optimality, or profit. Early additions have more opportunity than late additions. Failed claims are not a complete record of competing demand; no second-price/overbid award is claimed. The efficiency result should be presented alongside total contribution and both boundary conventions.
- Player contribution is roster-specific and uses actual started points. Bench points do not establish that a legal substitution existed. Draft pick and round are context only: the query does not establish causal draft value or retention, and redrafted/reacquired players can contribute after reacquisition. Avoid labeling these totals as draft-only value.
- Injury awards (`injuries`, `injury_players`) use `est_points_lost_core` from `team_week_injuries`: for each injury-absence week of a core player while on the roster, that player's average in weeks he played. It is a GROSS estimate (not net of the replacement who started) and is preferred over counts because IR stashes inflate `core_starter_absences`. IR = NFL RES R01/R48 and PUP = R04 is an interpretation; dropped injured players stop counting against their old team; values resting on 1–2 healthy weeks are noisy; `started_while_out` counts starts of players who did not play because of injury. Source: nflverse reports, weekly rosters and snap counts (see root README).
- SQL is scoped to this single-league, single-season database. Some joins use roster_id/player_id alone; add league_id and season before combining exports.
- Team names and ownership identities are current snapshots. IDs preserve joins. Transaction scope follows Sleeper leg 0–14; games follow completed Weeks 1–14. These results describe the saved export, not a fresh API capture.

## Story-layer metrics (definitions and limits)

- `luck_ledger`: per team, schedule luck (as above) plus a sensitivity `schedule_luck_wins_lineup_only` that replaces the two commissioner custom scores with starter sums (faith hurts sometimes +2.45 would then lead On jah +2.18); points against and rank; `opponent_heat` = Σ(opponent score − that opponent's season mean), i.e. how hot opponents ran against you; close losses/wins (≤5 points); median near misses/squeakers (≤5 points from median); above-median losses and below-median wins with week lists; losses with a top-4 score; times facing the week's high score. These are outside a manager's control after lock; none is evidence of skill.
- `lineup_decisions` / `decision_ledger`: hindsight-optimal lineup per roster-week from all players on the Sleeper matchup roster (QB, 2 RB, 2 WR, TE, 2 FLEX RB/WR/TE, K, DEF; greedy fill is optimal for this slot structure; the one DB/WR player is treated as WR). `bench_points_left` = optimal − actual starter sum (commissioner adjustments excluded). Flips hold the opponent and league median fixed (a changed score could move the median slightly). The best single swap names the largest legal bench-for-starter gain. Limits: uses hindsight, not projections; no kickoff/lock timing; fantasy IR slots are not historical, so an IR-stashed player who scored could be counted as available.
- `waiver_market` / `waiver_market_losses`: failed waiver claims whose Sleeper note says "claimed by another owner" are matched to the winning claim with the same player and the same processing timestamp. Overbid = winning bid − highest losing bid (0 when won by waiver priority at a tie). Withdrawn bids and claims never submitted are invisible, so this is a floor on competition. Roster-size failures are excluded.
- `faab_claims` / `faab_market_managers` / `replacement_levels`: points above replacement = conservative starter points − conservative starts × replacement level, where replacement = points per start of zero-cost pickups ($0 waivers and free agents) at that position over the season. Late-season claims have little runway; boundary weeks are excluded as in the FAAB award. This is realized value, not bid optimality.
- `trades`: received players' starter points from the week after the trade to their next add/drop (through Week 14) minus the same for players sent. No playoff value or counterfactual lineup.
- `draft_value`: starter points for the drafting roster only, until that roster first adds/drops/trades the player (event week excluded); compared with the mean of all picks in the same round. Descriptive, not projection-based expected value.
- `median_impact`: standings with and without median games, median rescues (H2H loss + median win) and taxes (H2H win + median loss), games behind 6th, closest H2H loss and closest median miss per team.
- `score_overrides`: weeks where `team_weeks.points` (commissioner `custom_points`) differs from the sum of starters; recomputes result, median and all-play with the starter sum. The data records that a score was changed, not why.

## Further query-backed story candidates

- `weekly_stories`: five-point nailbiters, above-median losses, below-median wins, largest blowouts and weekly scoring highs. Each matchup appears once per team; deduplicate on week and unordered roster pair when counting league games.
- `player_contributions`: team MVPs, biggest bench performances, points from late-round draft selections (descriptive only).
- `acquisitions`: biggest paid pickup, free pickup heroes, paid claims with zero conservatively attributed starts. Inspect the boundary-week sensitivity before presenting a flop.
- `activity`: busiest managers, trade counts, FAAB savers and remaining balances.

## Validation

Passed: league cutoff, zero-sum luck, bracket qualifier reconciliation, no unresolved standings ties, all waiver costs reconciled, no duplicate attributed starts.
