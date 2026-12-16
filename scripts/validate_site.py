"""Validate the static site content and its connection to research results.

Every evidence row of every ready story must match a value recomputed here from analysis/results.json,
so story numbers cannot silently drift from the research. Narrative prose is reviewed by hand.
"""
import json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((ROOT/p).read_text())
s=read('docs/data/stories.json'); league=read('docs/data/league.json'); R=read('analysis/results.json')

def one(table,**kw):
    rows=[r for r in R[table] if all(r.get(k)==v for k,v in kw.items())]
    assert len(rows)==1,(table,kw,len(rows)); return rows[0]
f2=lambda x:f'{x:.2f}'
sgn=lambda x:(f'+{x:.2f}' if x>=0 else f'−{abs(x):.2f}')
money=lambda x:f'${x:,}'

def expected():
    luck={r['team_name']:r for r in R['luck_ledger']}; dec={r['team_name']:r for r in R['decision_ledger']}
    inj={r['team_name']:r for r in R['injuries']}; med={r['team_name']:r for r in R['median_impact']}
    fm={r['team_name']:r for r in R['faab_market_managers']}; ov={r['week']:r for r in R['score_overrides']}
    lg_inj=sum(r['est_points_lost_core'] for r in R['injuries'])/12
    def ld(week,team): return one('lineup_decisions',week=week,team_name=team)
    def claim(team,player): return one('faab_claims',team_name=team,full_name=player)
    worst=lambda t:luck[t]
    # ---- luck
    u=worst('clankerdraft'); l=luck['On jah']
    assert u['schedule_luck_wins']==min(x['schedule_luck_wins'] for x in luck.values())
    assert l['schedule_luck_wins']==max(x['schedule_luck_wins'] for x in luck.values())
    assert u['close_losses']==max(x['close_losses'] for x in luck.values())
    assert l['points_against']==min(x['points_against'] for x in luck.values())
    lineup_lucky=max(luck.values(),key=lambda x:x['schedule_luck_wins_lineup_only'])
    assert lineup_lucky['team_name']=='faith hurts sometimes'
    E={}
    E['unlucky']={'H2H wins vs expected':f"{u['h2h_W']} vs {f2(u['expected_h2h_wins'])}",
     'Points against per week':f"{f2(u['points_against_per_week'])} (league avg {f2(u['league_avg_points_per_week'])})",
     'Opponent heat':sgn(u['opponent_heat']),'Losses by 5 or less':str(u['close_losses']),
     'Injury points lost (core, gross)':f2(inj['clankerdraft']['est_points_lost_core']),
     'Losses one bench swap would have flipped':str(dec['clankerdraft']['h2h_losses_flipped_by_one_swap'])}
    E['lucky']={'H2H wins vs expected':f"{l['h2h_W']} vs {f2(l['expected_h2h_wins'])}",'Points against':f"{f2(l['points_against'])} (fewest)",
     'Opponent heat':sgn(l['opponent_heat']),'Losses by 5 or less':str(l['close_losses']),
     'Luck without commissioner +100s':f"{sgn(l['schedule_luck_wins_lineup_only'])} (faith hurts sometimes: {sgn(lineup_lucky['schedule_luck_wins_lineup_only'])})"}
    # ---- median
    fh,cb=med['faith hurts sometimes'],med['chickenburrito1']
    assert fh['qualified_without_median'] and not fh['qualified_with_median'] and cb['qualified_with_median'] and not cb['qualified_without_median']
    E['median']={'faith hurts sometimes':f"{fh['h2h_W']}-{fh['h2h_L']} H2H ({fh['h2h_rank']}th) · {fh['wins']}-{fh['losses']} official ({fh['median_rank']}th)",
     'chickenburrito1':f"{cb['h2h_W']}-{cb['h2h_L']} H2H ({cb['h2h_rank']}th) · {cb['wins']}-{cb['losses']} official ({cb['median_rank']}th)",
     'chickenburrito1 median rescues':'Weeks '+cb['rescue_weeks'].replace(',',', '),
     "faith's Week 13 median miss":f2(fh['closest_median_miss']) if fh['closest_median_miss_week']==13 else None,
     "chickenburrito1's Week 1 loss":f2(cb['closest_h2h_loss_margin']) if cb['closest_h2h_loss_week']==1 else None}
    # ---- market
    j=fm['Jeantynal Addict']; best=R['faab_claims'][0]; jf=one('faab_managers',team_name='Jeantynal Addict')
    assert j==R['faab_market_managers'][0] and R['faab_managers'][0]['team_name']=='Jeantynal Addict'
    E['faab']={'Paid FAAB':str(j['successful_bid_spend']),'Attributed starter points':f2(jf['paid_waiver_points']),
     'Points above replacement':f2(j['points_above_replacement']),
     'Paid claims that never started':f"{j['zero_start_claims']} of {j['paid_claims']} (${j['zero_start_spend']})",
     'Best single claim (league)':f"{best['full_name']}, ${best['faab_bid']}, {sgn(best['points_above_replacement'])}"}
    sad=claim('Ganjas City Kiefs','Kenyon Sadiq'); big_overbid=max((c for c in R['faab_claims'] if c['overbid_vs_next'] is not None),key=lambda c:c['overbid_vs_next'])
    assert sad['faab_bid']==max(c['faab_bid'] for c in R['faab_claims'])
    loser=one('waiver_market_losses',full_name='Kenyon Sadiq')
    E['overpay']={'Winning bid':f"${sad['faab_bid']} (Week {sad['acquisition_week']})",'Next-highest bid':f"{loser['team_name']}, ${loser['faab_bid']}",
     'Starts / points':f"{sad['conservative_starts']} / {f2(sad['conservative_starter_points'])}",'Points above replacement':sgn(sad['points_above_replacement']),
     'Biggest overbid vs next bid':f"${big_overbid['overbid_vs_next']} ({big_overbid['team_name']}, {big_overbid['full_name']})"}
    oj=fm['On jah']; assert oj['bidding_wars_lost']==max(x['bidding_wars_lost'] for x in fm.values())
    assert oj['losing_bid_total']==max(x['losing_bid_total'] for x in fm.values())
    E['bidding-wars']={'Bidding wars lost':str(oj['bidding_wars_lost']),'Total of losing bids':money(oj['losing_bid_total']),
     'Winners paid for those players':money(sum(x['winning_bid'] for x in R['waiver_market_losses'] if x['team_name']=='On jah')),
     'McChuds (also 8 lost)':f"{money(fm['McChuds']['losing_bid_total'])} in losing bids" if fm['McChuds']['bidding_wars_lost']==8 else None}
    # ---- decisions and matchups
    pk=dec['Puka n Buka']; assert pk==R['decision_ledger'][0]
    tot=lambda k:sum(d[k] for d in dec.values())
    flip=max(dec.values(),key=lambda d:d['h2h_losses_flipped_by_one_swap'])
    E['bench']={'Bench points left':f2(pk['bench_points_left']),'Lineup efficiency':f"{pk['lineup_efficiency_pct']}% (league {round(100*tot('lineup_points')/tot('optimal_points'),1)}%)",
     'League average left':f2(tot('bench_points_left')/12),'Losses one swap would have flipped':str(pk['h2h_losses_flipped_by_one_swap']),
     'Most flipped losses':f"{flip['team_name']}, {flip['h2h_losses_flipped_by_one_swap']}"}
    closest=sorted(R['weekly_stories'],key=lambda r:(abs(r['margin']),r['week']))
    c=next(r for r in closest if r['h2h_result']=='L'); nxt=next(r for r in closest if r['h2h_result']=='L' and abs(r['margin'])>abs(c['margin']))
    m7=ld(c['week'],c['team_name'])
    E['margin']={'Final':f"{f2(c['points'])} – {f2(c['opponent_points'])}",'clankerdraft teams outscored that week':f"{c['all_play_wins']} of 11",
     'Bench swap that would have won':f"+{f2(m7['best_single_swap_gain'])} (Hockenson for Mayer)" if m7['swap_benched']=='T.J. Hockenson' and m7['single_swap_flips_h2h_loss'] else None,
     'Next-closest game':f"{f2(abs(nxt['margin']))} (Week {nxt['week']}, {nxt['opponent']} over {nxt['team_name']})"}
    lp={(r['week'],r['roster_id']):r['lineup_points'] for r in R['lineup_decisions']}
    blow=max(R['lineup_decisions'],key=lambda r:r['lineup_points']-lp[(r['week'],r['opponent_roster_id'])])
    assert (blow['week'],blow['team_name'],blow['opponent'])==(2,'On jah','Chuba Hut')
    w13=ov[13]
    E['blowout']={'Week 2 final':f"{f2(blow['lineup_points'])} – {f2(lp[(2,blow['opponent_roster_id'])])}",'On jah bench points left that week':f2(blow['bench_points_left']),
     'Week 13 official margin':f"{f2(w13['official_points']-w13['opponent_points'])} ({f2(w13['lineup_points']-w13['opponent_points'])} without the +100)"}
    assert len(ov)==2 and all(o['override_points']==100 for o in ov.values())
    E['commish']={'faith hurts sometimes, Week 2':f"{f2(ov[2]['lineup_points'])} → {f2(ov[2]['official_points'])}",'On jah, Week 13':f"{f2(w13['lineup_points'])} → {f2(w13['official_points'])}",
     'Results changed':str(sum((o['h2h_result']!=o['h2h_result_without_override'])+(o['median_result']!=o['median_result_without_override']) for o in ov.values())),
     'Luckiest without the adjustments':f"{lineup_lucky['team_name']}, {sgn(lineup_lucky['schedule_luck_wins_lineup_only'])}"}
    # ---- players and trades
    dv=R['draft_value'][0]; ajb=one('draft_value',full_name='A.J. Brown'); assert dv['full_name']=='Chuba Hubbard' and ajb==R['draft_value'][-1]
    E['draft']={'Pick':f"Round {dv['round']}, No. {dv['pick_no']}",'Starts / points':f"{dv['starts']} / {f2(dv['starter_points'])}",
     f"Round {dv['round']} average":f2(dv['round_avg_points']),'Value vs round average':sgn(dv['value_vs_round_avg']),'Worst value (same team)':f"A.J. Brown, {sgn(ajb['value_vs_round_avg'])}"}
    tr=max(R['trades'],key=lambda t:t['net_starter_points']); partner=one('trades',transaction_id=tr['transaction_id'],roster_id=3)
    chase=one('trades',team_name='faith hurts sometimes')
    E['trade']={'Received / sent':f"{tr['received']} / {tr['sent']}",'Gordon for chickenburrito1':f"{f2(tr['received_starter_points'])} in {tr['received_starts']} starts",
     'Etienne for Jettas is Bettas':f"{f2(partner['received_starter_points'])} in {partner['received_starts']} starts",'faith hurts sometimes in the Chase trade':sgn(chase['net_starter_points'])}
    mvp=R['player_contributions'][0]; gibbs_pick=one('draft_value',full_name=mvp['full_name'])
    E['mvp']={'Draft pick':'No. 1 overall' if gibbs_pick['pick_no']==1 else None,'Starter points':f2(mvp['starter_points']),
     "Share of On jah's lineup points":f"{round(100*mvp['starter_points']/dec['On jah']['lineup_points'],1)}%"}
    act=R['activity'][0]; least=R['activity'][-1]; rec=one('median_impact',team_name=act['team_name'])
    E['activity']={'Waiver / free agent / trade':f"{act['waiver_transactions']} / {act['free_agent_transactions']} / {act['trade_transactions']}",
     'Official record':f"{rec['wins']}-{rec['losses']}",'Fewest moves':f"{least['team_name']}, {least['completed_transactions']}"}
    # ---- injuries
    ci=inj['clankerdraft']; hi=inj['LukeOfLegends']; lam=one('injury_players',full_name='Lamar Jackson',team_name='clankerdraft')
    most_abs=max(inj.values(),key=lambda r:r['core_starter_absences'])
    assert ci==R['injuries'][0] and hi==R['injuries'][-1]
    E['injury-most']={'Core points lost (gross est.)':f"{f2(ci['est_points_lost_core'])} (league avg {f2(lg_inj)})",'Core starter absences':str(ci['core_starter_absences']),
     'Lamar Jackson':f"{lam['injury_weeks']} weeks, {f2(lam['est_points_lost_core'])}",
     'Most starter-weeks lost':f"{most_abs['team_name']}, {most_abs['core_starter_absences']} ({f2(most_abs['est_points_lost_core'])} points)",
     'Times a team started an injured inactive':str(sum(r['started_while_out'] for r in R['injuries']))}
    E['injury-healthy']={'Core points lost (gross est.)':f"{f2(hi['est_points_lost_core'])} (league avg {f2(lg_inj)})",'Core starter absences':str(hi['core_starter_absences']),
     'All injury absences':str(hi['injury_absences']),'Next healthiest':f"{R['injuries'][-2]['team_name']}, {f2(R['injuries'][-2]['est_points_lost_core'])}"}
    return E

assert len({x['id'] for x in s})==len(s), 'Duplicate story IDs'
for story in s:
    for key in ['id','category','title','team','value','unit','color','stamp','summary','method','source','status']:
        assert isinstance(story[key],str) and story[key].strip(), (story['id'],key)
    assert story['color'] in ['green','purple','pink','orange','yellow','blue','paper']
    assert story['status'] in ['ready','pending']
    for query in story['source'].split(' · '): assert query in R, (story['id'],query)
    if story['status']=='ready':
        assert isinstance(story.get('narrative'),list) and 3<=len(story['narrative'])<=6 or story['id'] in ('mvp','activity'),(story['id'],'narrative')
        assert all(isinstance(p,str) and p.strip() for p in story.get('narrative',[]))
        assert isinstance(story.get('evidence'),list) and story['evidence'],(story['id'],'evidence')
    for e in story.get('evidence',[]): assert set(e)=={'label','value'} and all(isinstance(v,str) and v.strip() for v in e.values()),(story['id'],e)
    if 'runner_up' in story: assert isinstance(story['runner_up'],str) and story['runner_up'].strip()
    blob=json.dumps(story,ensure_ascii=False)
    assert not re.search(r'<[a-zA-Z/]',blob),(story['id'],'HTML not allowed')
assert league['scope']==R['scope'], 'Re-run export_site.py'
assert len(league['teams'])==12
for team in league['teams']:
    for key,value in team.items():
        matching=[row for table in R.values() if isinstance(table,list) for row in table if isinstance(row,dict) and row.get('roster_id')==team['roster_id'] and key in row]
        assert any(row[key]==value for row in matching),(team['team_name'],key,'outdated aggregate')

# Headline values
lucky=R['schedule_luck'][0]; unlucky=R['schedule_luck'][-1]; faab=R['faab_managers'][0]
byid={a['id']:a for a in s}
assert byid['lucky']['team']==lucky['team_name'] and byid['lucky']['value']==f"+{lucky['schedule_luck_wins']:.2f}"
assert byid['unlucky']['team']==unlucky['team_name'] and byid['unlucky']['value']==f"{unlucky['schedule_luck_wins']:.2f}".replace('-','−')
assert byid['faab']['team']==faab['team_name'] and byid['faab']['value']==f"{faab['paid_points_per_100_faab']:.2f}"
assert {t['team_name'] for t in league['teams'] if t['qualified_without_median'] and not t['qualified_with_median']}=={byid['median']['team']}
closest=min(R['weekly_stories'],key=lambda r:abs(r['margin']))
assert byid['margin']['value']==f"{abs(closest['margin']):.2f}"
mvp=max(R['player_contributions'],key=lambda r:r['starter_points'])
assert byid['mvp']['value']==f"{mvp['starter_points']:.2f}"
assert byid['activity']['value']==str(max(r['completed_transactions'] for r in R['activity']))
assert byid['overpay']['value']==f2(one('faab_claims',full_name='Kenyon Sadiq')['conservative_starter_points'])
assert byid['bidding-wars']['value']==str(one('faab_market_managers',team_name='On jah')['bidding_wars_lost'])
assert byid['bench']['team']==R['decision_ledger'][0]['team_name'] and byid['bench']['value']==f2(R['decision_ledger'][0]['bench_points_left'])
lp={(r['week'],r['roster_id']):r['lineup_points'] for r in R['lineup_decisions']}
assert byid['blowout']['value']==f2(max(r['lineup_points']-lp[(r['week'],r['opponent_roster_id'])] for r in R['lineup_decisions']))
assert byid['draft']['value']==f2(R['draft_value'][0]['starter_points'])
assert byid['trade']['team']==max(R['trades'],key=lambda t:t['net_starter_points'])['team_name'] and byid['trade']['value']==sgn(max(t['net_starter_points'] for t in R['trades']))
assert byid['injury-most']['team']==R['injuries'][0]['team_name'] and byid['injury-most']['value']==f2(R['injuries'][0]['est_points_lost_core'])
assert byid['injury-healthy']['team']==R['injuries'][-1]['team_name'] and byid['injury-healthy']['value']==f2(R['injuries'][-1]['est_points_lost_core'])
assert R['injury_awards']['status']=='available'

# Evidence: every row of every ready story must be covered and equal to the recomputed value.
E=expected(); checked=0
for story in s:
    if story['status']!='ready': continue
    exp=E.get(story['id']); assert exp is not None,(story['id'],'no evidence check defined')
    labels=[e['label'] for e in story['evidence']]
    assert set(labels)==set(exp),(story['id'],'evidence labels differ',set(labels)^set(exp))
    for e in story['evidence']:
        assert exp[e['label']] is not None and e['value']==exp[e['label']],(story['id'],e['label'],e['value'],exp[e['label']]); checked+=1

# Site files exist and the site no longer depends on raster images.
for name in ['index.html','style.css','app.js']:
    assert (ROOT/'docs'/name).is_file(),name
for name in ['index.html','style.css','app.js','data/stories.json']:
    assert not re.search(r'\.(png|jpe?g)\b',(ROOT/'docs'/name).read_text(),re.I),(name,'references a raster image')
print(f'Passed: {len(s)} stories, {checked} evidence values recomputed from results.json, 12 research-linked teams, headline values, source queries and site files.')
