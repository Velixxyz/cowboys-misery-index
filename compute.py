import csv, json
from collections import defaultdict

rows = []
with open('games.csv', newline='') as f:
    r = csv.DictReader(f)
    for row in r:
        if 2000 <= int(row['season']) <= 2025 and row['away_score'] != '' and row['home_score'] != '':
            rows.append(row)

DAL = 'DAL'
def is_dal(g): return g['away_team']==DAL or g['home_team']==DAL
def dal_won(g):
    if g['away_team']==DAL: return int(g['away_score'])>int(g['home_score'])
    return int(g['home_score'])>int(g['away_score'])
def dal_tied(g): return int(g['away_score'])==int(g['home_score'])
def dal_score(g): return int(g['away_score']) if g['away_team']==DAL else int(g['home_score'])
def opp_score(g): return int(g['home_score']) if g['away_team']==DAL else int(g['away_score'])
def opp(g): return g['home_team'] if g['away_team']==DAL else g['away_team']

reg = [g for g in rows if is_dal(g) and g['game_type']=='REG']
po  = [g for g in rows if is_dal(g) and g['game_type'] in ('WC','DIV','CON','SB')]
reg.sort(key=lambda g: g['gameday']); po.sort(key=lambda g: g['gameday'])

# per-season reg record
seasons = defaultdict(lambda: {'w':0,'l':0,'t':0})
for g in reg:
    s = seasons[int(g['season'])]
    if dal_tied(g): s['t']+=1
    elif dal_won(g): s['w']+=1
    else: s['l']+=1
season_list = [{'season':s,'w':v['w'],'l':v['l'],'t':v['t']} for s,v in sorted(seasons.items())]

reg_w = sum(s['w'] for s in season_list); reg_l = sum(s['l'] for s in season_list); reg_t = sum(s['t'] for s in season_list)
po_w = sum(1 for g in po if dal_won(g)); po_l = sum(1 for g in po if not dal_won(g) and not dal_tied(g))
playoff_apps = sorted(set(int(g['season']) for g in po))
last_po_win = max([g['gameday'] for g in po if dal_won(g)], default=None)
po_games = [{'date':g['gameday'],'round':g['game_type'],'opp':opp(g),'dal':dal_score(g),'opp_score':opp_score(g),'won':dal_won(g),'home':g['home_team']==DAL} for g in po]
po_one_score_losses = [g for g in po_games if not g['won'] and abs(g['dal']-g['opp_score'])<=8]
po_home_losses = [g for g in po_games if not g['won'] and g['home']]
# Thanksgiving: week with gameday in late Nov Thursday — use weekday Thursday + month 11 + day 22-28 approx; better: known Thanksgiving games are week 12 Thursday. Use weekday=='Thursday' and game in Nov.
tg = [g for g in reg if g['weekday']=='Thursday' and g['gameday'][5:7]=='11' and 22 <= int(g['gameday'][8:10]) <= 28]
tg_w = sum(1 for g in tg if dal_won(g)); tg_l = len(tg)-tg_w
# December + January regular season (fade)
dec = [g for g in reg if g['gameday'][5:7] in ('12','01')]
dec_w = sum(1 for g in dec if dal_won(g)); dec_l = len(dec)-dec_w
pre_dec = [g for g in reg if g['gameday'][5:7] not in ('12','01')]
pre_w = sum(1 for g in pre_dec if dal_won(g)); pre_l = len(pre_dec)-pre_w
# one-score games reg
os_reg = [g for g in reg if abs(dal_score(g)-opp_score(g))<=8]
os_w = sum(1 for g in os_reg if dal_won(g)); os_l = len(os_reg)-os_w
# seasons starting 5-2 or better (first 7 games) ending without playoff win
strong_starts = []
for s in sorted(seasons):
    gs = [g for g in reg if int(g['season'])==s][:7]
    w7 = sum(1 for g in gs if dal_won(g))
    po_win_season = any(int(g['season'])==s and dal_won(g) for g in po)
    if w7>=5:
        strong_starts.append({'season':s,'start':f"{w7}-{7-w7}",'playoff_win':po_win_season,'reg':f"{seasons[s]['w']}-{seasons[s]['l']}"})
# longest stretch without playoff win (seasons)
no_po_win_seasons = [s for s in sorted(seasons) if not any(int(g['season'])==s and dal_won(g) for g in po)]
# all teams: playoff wins + conf title game apps since 2000
FRAN = {'OAK':'LV','SD':'LAC','STL':'LA'}
def fr(t): return FRAN.get(t, t)
teams = set()
for g in rows: teams.add(fr(g['away_team'])); teams.add(fr(g['home_team']))
def team_won(g,t):
    if g['away_team']==t: return int(g['away_score'])>int(g['home_score'])
    return int(g['home_score'])>int(g['away_score'])
po_all = [g for g in rows if g['game_type'] in ('WC','DIV','CON','SB')]
conf_all = [g for g in rows if g['game_type']=='CON']
po_wins = {}
conf_apps = {}
for t in teams:
    po_wins[t] = sum(1 for g in po_all if (fr(g['away_team'])==t or fr(g['home_team'])==t) and team_won(g, g['away_team'] if fr(g['away_team'])==t else g['home_team']))
    conf_apps[t] = sum(1 for g in conf_all if fr(g['away_team'])==t or fr(g['home_team'])==t)
sb_apps = {}
for t in teams:
    sb_apps[t] = sum(1 for g in rows if g['game_type']=='SB' and (fr(g['away_team'])==t or fr(g['home_team'])==t))
# teams with zero conf title game since 2000
zero_conf = sorted([t for t in teams if conf_apps[t]==0])
# years since last NFC championship game appearance (1995 season) and last SB win (Jan 28 1996)
# Dec record by month for fade chart
out = {
 'seasons': season_list,
 'reg_record': {'w':reg_w,'l':reg_l,'t':reg_t},
 'playoff_record': {'w':po_w,'l':po_l},
 'playoff_appearances': playoff_apps,
 'last_playoff_win': last_po_win,
 'playoff_games': po_games,
 'playoff_one_score_losses': len(po_one_score_losses),
 'playoff_home_losses': len(po_home_losses),
 'thanksgiving': {'w':tg_w,'l':tg_l,'games':len(tg)},
 'dec_jan': {'w':dec_w,'l':dec_l},
 'pre_dec': {'w':pre_w,'l':pre_l},
 'one_score_reg': {'w':os_w,'l':os_l,'games':len(os_reg)},
 'strong_starts_no_po_win': [s for s in strong_starts if not s['playoff_win']],
 'strong_starts_all': strong_starts,
 'seasons_without_playoff_win': no_po_win_seasons,
 'playoff_wins_by_team': dict(sorted(po_wins.items(), key=lambda x:-x[1])),
 'conf_apps_by_team': dict(sorted(conf_apps.items(), key=lambda x:-x[1])),
 'sb_apps_by_team': dict(sorted(sb_apps.items(), key=lambda x:-x[1])),
 'teams_zero_conf_title_game_since_2000': zero_conf,
 'last_season_in_data': max(int(g['season']) for g in rows),
 'games_total': len(rows),
}
json.dump(out, open('stats.json','w'), indent=1)
print('REG', reg_w, reg_l, reg_t)
print('PO', po_w, po_l, 'apps', playoff_apps)
print('last PO win', last_po_win)
print('TG', tg_w, tg_l, 'DEC/JAN', dec_w, dec_l, 'preDec', pre_w, pre_l)
print('1-score reg', os_w, os_l, 'PO 1-score L', len(po_one_score_losses), 'PO home L', len(po_home_losses))
print('strong starts no PO win:', [s for s in strong_starts if not s['playoff_win']])
print('zero conf teams:', zero_conf)
print('DAL po wins rank:', sorted(po_wins.values(), reverse=True).index(po_wins['DAL'])+1, 'of', len(po_wins))
print('DAL conf apps:', conf_apps['DAL'], 'SB apps:', sb_apps['DAL'])
print('last season in data:', out['last_season_in_data'])
