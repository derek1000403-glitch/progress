# 2026-12-03 週四早上 重排（replan5）：影片和題目拆開。先看完二期影片＋做完一二期推導 PDF（講義），再寫一二期習題；一二期結束時間（2/15）不變。改自 replan4.py
# 2026-11-30 週一晚上 重排（replan4）：學校推導、圖書館影片、通勤建模；灰二十延到初選後；改自 replan3.py
#  - 每課一份「推導＋習題 PDF」(15xxx)，在學校推到熟練；圖書館一天一部影片專心建觀念
#  - 習題、推導排在「學校」時段；影片看完當天的推導 PDF 隔天優先
#  - 一到四期上完後到初選前：熟練（16xxx：錯題重寫、推導默寫）取代灰二十
# 2026-11-29 週日檢查：選 A 整段順延（11/29 起重排；先重看 910 911 913–915，再接 916 和習題 #1 起）。改自 replan2.py
# 2026-11-22 依老師建議重排（11/23 起整段重排；11/22 以前不動）
#  - 先留兩天消化天體（LEC31 推導），再看完第二期影片
#  - 第二期影片看完就每週六寫一份初選歷屆卷、週日檢討
#  - 第三期上完開始複選歷屆卷；第四期放慢（一部影片配它的題目，平日一天只做一樣）
#  - 決選不排
import json, datetime as dt, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark
D = dt.date
START = D(2026, 12, 3); EXAM = D(2027, 11, 7)   # 12/1 凌晨補進 LEC08、09、13–16 的推導 PDF（原本 11/30）
DIGEST = [D(2026, 11, 23), D(2026, 11, 24)]
d = mark.load()
WK = "日一二三四五六"
wk = lambda x: WK[(x.weekday() + 1) % 7]
iso = lambda x: x.isoformat()

keep = [x for x in d['days'] if x['date'] < iso(START)]
later = [x for x in d['days'] if x['date'] >= iso(START)]
bydate = {x['date']: x for x in keep}
pend = []
for day in keep:                       # 11/22 以前沒看完的影片也拿出來重排
    for it in list(day['items']):
        if (it['id'] < 2000 or 15000 < it['id'] < 16000) and (not it.get('done') or it.get('redo')):
            day['items'].remove(it); pend.append(it)
for day in later:
    for it in day['items']:
        if it.get('done') and not it.get('redo'):
            bydate.get(it.get('doneAt') or '', keep[-1])['items'].append(it); continue
        pend.append(it)
vid2 = sorted([i for i in pend if 900 < i['id'] < 1000], key=lambda i: i['id'])
q1 = sorted([i for i in pend if i['id'] < 900], key=lambda i: i['id'])
q2 = sorted([i for i in pend if 1000 < i['id'] < 2000], key=lambda i: 1025.5 if i['id'] == 1100 else i['id'])

# ---------- 行事曆 ----------
WINTER = (D(2027, 1, 21), D(2027, 2, 14)); SUMMER = (D(2027, 7, 1), D(2027, 8, 29))
REST = {D(2027, 2, 5), D(2027, 2, 6)}
FINAL = {D(2027, 1, 18), D(2027, 1, 19), D(2027, 1, 20)}
HOL = {D(2026, 12, 25), D(2027, 1, 1), D(2027, 3, 1), D(2027, 4, 5), D(2027, 6, 9), D(2027, 9, 15), D(2027, 9, 28), D(2027, 10, 11), D(2027, 10, 25)}
MOCK = {D(2027, 10, 23): 1, D(2027, 10, 27): 2, D(2027, 10, 30): 3, D(2027, 11, 3): 4}
MOCKR = {D(2027, 10, 24): 1, D(2027, 10, 28): 2, D(2027, 10, 31): 3, D(2027, 11, 4): 4}
invac = lambda x: WINTER[0] <= x <= WINTER[1] or SUMMER[0] <= x <= SUMMER[1]
def kind(x):
    if x == EXAM: return 'exam'
    if x in REST: return 'rest'
    if x in FINAL: return 'final'
    if invac(x): return 'vac'
    if x.weekday() == 5: return 'sat'
    if x.weekday() == 6: return 'sun'
    if x in HOL: return 'hol'
    return 'school'
buffer_day = lambda x: x.weekday() == 6 and x.day <= 7 and x not in REST and x < D(2027, 10, 1)

days = []
x = START
while x <= EXAM:
    days.append({'date': iso(x), 'weekday': wk(x), 'items': [], 'plan': {}, '_k': kind(x), '_d': x}); x += dt.timedelta(1)

def mk(id_, lesson, topic, q, note=None):
    it = {'id': id_, 'lesson': lesson, 'topic': topic, 'q': q, 'diff': '', 'done': False, 'doneAt': None, 'slot': '圖書館'}
    if note: it['note'] = note
    return it
CN = "零一二三四五六七八九十"
def cnum(n):
    if n <= 10: return CN[n]
    if n < 20: return '十' + CN[n - 10]
    return CN[n // 10] + '十' + (CN[n % 10] if n % 10 else '')
def term(t, vid0, prob0):
    T = {3: '三', 4: '四'}[t]
    vids, sch = [], []; n = 0
    for k in range(1, 25):
        v = mk(vid0 + k, f'{T}期影片', f'第{T}期第{cnum(k)}部', f'{T}期第{k}部'); vids.append(v)
        dv = mk(15000 + t * 100 + k, f'{T}期第{k}部', '推導＋習題 PDF', f'推導 {T}期第{k}部', '把影片裡的推導自己推到熟（不看講義推得出來才算）')
        dv['_after'] = v['id']; sch.append(dv)
        for _ in range(5 if k <= 4 else 4):   # 100 題（暫定，拿到講義再改）
            n += 1; p = mk(prob0 + n, f'{T}期第{k}部', f'第{T}期第{cnum(n)}題', f'{T}期習題 #{n}'); p['_after'] = v['id']; sch.append(p)
    return vids, sch
(vid3, sch3) = term(3, 6000, 7000); (vid4, sch4) = term(4, 8000, 9000)
isvid = lambda i: 900 < i['id'] < 1000 or 6000 < i['id'] < 7000 or 8000 < i['id'] < 9000

VIDLEC = {901 + i: 24 + i for i in range(11)}            # 901=LEC24 … 911=LEC34
VIDLEC.update({912: 35, 913: 35, 914: 36, 915: 37}); VIDLEC.update({916 + i: 38 + i for i in range(9)})   # 916=LEC38 … 924=LEC46
pendvid = {i['id'] for i in vid2}
def deriv(n, after=None, two=False):
    one = not two
    it = mk(15000 + n if one else 15100 + n, f'L{n:02d}' if one else f'二期LEC{n}', '推導＋習題 PDF', f'推導 L{n:02d}' if one else f'推導 LEC{n}',
            '把影片裡的推導自己推到熟（不看講義推得出來才算）')
    if after: it['_after'] = after
    return it
def lecno(it):
    import re
    return int(re.search(r'(\d+)', it['lesson']).group(1))
probs12 = []
last = None
SKIP1 = {8, 9, 13, 14, 15, 16}                  # 一期沒剩習題、但推導 PDF 也要做的課
for p in q1:                                   # 一期：每課第一題前放該課推導 PDF
    n = lecno(p)
    if n != last:
        for m in sorted(SKIP1):
            if (last or 0) < m < n: probs12.append(deriv(m))
        probs12.append(deriv(n)); last = n
    probs12.append(p)
last = 22
for p in q2:                                   # 二期：LEC23→，沒有習題的課（28–33）也補推導 PDF
    n = lecno(p)
    if n != last:
        for m in range(last + 1, n + 1):
            v = [vi for vi, L in VIDLEC.items() if L == m and vi in pendvid]
            probs12.append(deriv(m, v[-1] if v else None, True))
        last = n
    if n == 38: p['_after'] = 916
    probs12.append(p)
# LEC39–46：看完影片後插隊
LATE = {916 + i: deriv(38 + i, 916 + i, True) for i in range(1, 9)}
# 影片和題目拆開：推導 PDF 一條隊伍、習題一條隊伍
derivs12 = [i for i in probs12 if 15000 < i['id'] < 16000]
qs12 = [i for i in probs12 if not 15000 < i['id'] < 16000]
for i in qs12: i.pop('_after', None)

# ---------- 歷屆卷 ----------
cnt = {'c': 0, 'c2': 0, 'f': 0, 'adv': 0}
C_MAX, F_MAX = 16, 12   # 初選 2026→2011、複選 2026→2015（老師：古題一律從近年往前寫、每次都計時）
def paper_c():
    if cnt['c'] < C_MAX:
        cnt['c'] += 1; return mk(10000 + cnt['c'], '初選歷屆', f'初選 {2027 - cnt["c"]}', '計時作答', '從近年往前寫；照考試時間計時、不看講義')
    cnt['c2'] += 1; return mk(10200 + cnt['c2'], '初選歷屆', f'初選卷二刷 #{cnt["c2"]}', '重寫錯題', '把之前錯過的題重寫一次，不看解答')
def paper_f():
    cnt['f'] += 1; return mk(11000 + cnt['f'], '複選歷屆', f'複選 {2027 - cnt["f"]}', '計時作答', '從近年往前寫；照複選時間計時，不會的先標起來，檢討時再查')
def review(it):
    off = 50 if 10200 < it['id'] < 10300 else 100
    return mk(it['id'] + off, it['lesson'], it['topic'] + ' 檢討', '檢討', '每題寫錯因，回寫到講義那一招')
# 灰二十：延到初選後（不排）。一到四期上完後到初選前改排「熟練」
def adv():
    cnt['adv'] += 1
    return mk(16000 + cnt['adv'], '熟練', '錯題重寫＋推導默寫', f'#{cnt["adv"]}', '挑之前寫錯的題重寫、挑一份推導 PDF 不看講義默寫一次')

# ---------- 排程 ----------
stage = 'v2'
papers_on = False; f_on = False; f_toggle = False
pending = []
endinfo = {}
watched = {}                     # 影片 id → 排到的日期
for i in [i for x in keep for i in x['items'] if i['id'] < 1000 and i['id'] > 900 and i.get('done') and not i.get('redo')]: watched[i['id']] = START - dt.timedelta(1)
# 今天（11/30）已經在看 LEC38：916 排今天
vid2.sort(key=lambda i: i['id'])
front = []                       # 看完影片隔天優先做的推導 PDF
def ok(it, x): return '_after' not in it or (it['_after'] in watched and watched[it['_after']] < x)
def take(q, x, budget, out):
    used = 0
    while used < budget:
        src = front if front and ok(front[0], x) else q
        if not src: break
        j = next((j for j, it in enumerate(src[:6]) if ok(it, x)), None)
        if j is None:
            if src is front and q: src = q; j = next((j for j, it in enumerate(q[:6]) if ok(it, x)), None)
            if j is None: break
        c = 2 if 15000 < src[j]['id'] < 16000 else 1
        if used and used + c > budget: break
        out.append(src.pop(j)); used += c
    return used
def watch(v, x, out):
    out.append(v); watched[v['id']] = x
    if v['id'] in LATE: front.append(LATE[v['id']])
for day in days:
    x = day['_d']; k = day['_k']; it = day['items']; wd = x.weekday()
    school = k == 'school'
    if k == 'exam':
        it.append(mk(3002, '初選', '2027 物奧初選', '考試日', '提早到考場；帶身分證、准考證、文具、計算機')); continue
    if k == 'rest': continue
    if x in MOCK:
        n = MOCK[x]; it.append(mk(12000 + n, '模擬考', f'全卷模擬：重寫初選 {2027 - n}', '計時作答', '最近四年的卷子第二次完整重寫，照考試時間與規則')); continue
    if x in MOCKR:
        n = MOCKR[x]; it.append(mk(12100 + n, '模擬考', f'全卷模擬：初選 {2027 - n} 檢討', '檢討', '每題寫錯因，回寫到講義那一招')); continue
    if x >= D(2027, 11, 5):
        day['plan']['圖書館'] = '只看錯題本與講義速覽，不做新題' + ('；今晚早睡' if x == D(2027, 11, 6) else ''); continue
    if x >= D(2027, 10, 23):
        it.append(adv()); continue
    if buffer_day(x) and stage in ('v2', 'p12', 't3'):
        day['plan']['圖書館'] = '緩衝日：補前面落後的項目；沒落後就休息'; continue
    if papers_on and wd == 5 and cnt['c2'] < C_MAX:
        p = paper_c(); it.append(p); pending.append(p); continue
    rev_today = []
    if pending and (wd == 6 or k == 'vac' or stage in ('t4', 'free')):
        while pending: rev_today.append(review(pending.pop(0)))
        it += rev_today
    if f_on and cnt['f'] < F_MAX and not rev_today:
        if SUMMER[0] <= x <= SUMMER[1]:
            if wd in (0, 3): p = paper_f(); it.append(p); pending.append(p); continue
        elif wd == 2:
            f_toggle = not f_toggle
            if f_toggle: p = paper_f(); it.append(p); pending.append(p); continue
    vac = k in ('vac', 'hol')
    # 學校時段的額度（推導 PDF 算 2）；週末、假日在家做
    sb = 2 if k == 'final' else 3 if school else (3 if rev_today else 6 if vac else 4)
    if stage == 'v2':
        nv = 3 if wd == 5 else 2 if wd == 6 else 1   # 週六 3 部、週日 2 部（容量假設），追回 12/1、12/2
        for _ in range(nv):
            if vid2: watch(vid2.pop(0), x, it)
        take(derivs12, x, sb, it)
        if not vid2: stage = 'd12'; endinfo['二期影片'] = iso(x)
        continue
    if stage == 'd12':
        take(derivs12, x, sb + (0 if k == 'final' else 3 if school else 2), it)
        if not derivs12 and not front: stage = 'p12'; papers_on = True; endinfo['推導 PDF'] = iso(x)
        continue
    if stage == 'p12':
        # 影片看完：圖書館也拿來寫題（觀念題、卡住的題）
        take(qs12, x, sb + (0 if rev_today or k == 'final' else 3 if school else 0), it)
        if not qs12: stage = 't3'; endinfo['一二期習題'] = iso(x)
        continue
    if stage in ('t3', 't4'):
        vq, sq = (vid3, sch3) if stage == 't3' else (vid4, sch4)
        if k == 'final': continue
        behind = sum(1 for s_ in sq if s_.get('_after') in watched)
        if vq and behind < (10 if stage == 't3' else 7) and not rev_today:
            for _ in range(2 if vac else 1):
                if vq: watch(vq.pop(0), x, it)
        extra = 0 if (it and 6000 < it[-1]['id'] < 9000) else (3 if school else 0)
        take(sq, x, (sb if stage == 't3' else max(2, sb - 1)) + extra, it)
        if not vq and not sq:
            endinfo['第三期' if stage == 't3' else '第四期'] = iso(x)
            if stage == 't3': stage = 't4'; f_on = True
            else: stage = 'free'
        continue
    it.append(adv())
    if (SUMMER[0] <= x <= SUMMER[1] or k == 'hol') and not rev_today: it.append(adv())
for nm, e in endinfo.items(): print(nm, '結束', e)
print('counts', cnt, '剩', len(vid2), len(derivs12), len(qs12), len(vid3), len(sch3), len(vid4), len(sch4), len(front))
assert not vid2 and not derivs12 and not qs12 and not vid3 and not sch3 and not vid4 and not sch4 and not front

# ---------- 每日計畫文字與時段 ----------
isd = lambda i: 15000 < i['id'] < 16000
for day in days:
    x = day['_d']; k = day['_k']; its = day['items']; P = {}
    for i in its: i.pop('_after', None)
    if k == 'rest': day['plan'] = {'圖書館': '春節：休息一天，不排進度'}; continue
    if k == 'exam': day['plan'] = {'圖書館': '2027 物奧初選，加油！'}; continue
    school = k == 'school'
    vids = [i for i in its if isvid(i)]
    work = [i for i in its if isd(i) or 16000 < i['id'] < 17000 or i['id'] < 900 or 1000 < i['id'] < 2000 or 7000 < i['id'] < 8000 or 9000 < i['id'] < 10000]
    past = [i for i in its if 10000 < i['id'] < 13000]
    adv_ = [i for i in its if 16000 < i['id'] < 17000]
    # 平日：推導、題目放學校，影片放圖書館；學校放不下的（影片看完後的加量）放圖書館
    nsch = 3
    used = 0
    for i in its:
        i['slot'] = '圖書館'
    if school:
        for i in work:
            c = 2 if isd(i) else 1
            if used + c <= nsch: i['slot'] = '學校'; used += c
    d_ = [i for i in work if isd(i)]; pr = [i for i in work if not isd(i)]
    def desc(lst):
        a = []
        dd = [i for i in lst if isd(i)]; pp = [i for i in lst if not isd(i)]
        if dd: a.append('推導 PDF：' + '、'.join(i['q'].replace('推導 ', '') for i in dd))
        ff = [i for i in pp if 16000 < i['id'] < 17000]; pp = [i for i in pp if i not in ff]
        if pp: a.append(f'{len(pp)} 題')
        if ff: a.append('熟練：錯題重寫＋推導默寫' + (f' ×{len(ff)}' if len(ff) > 1 else ''))
        return '＋'.join(a)
    if k == 'final': P['學校'] = '期末考週（日期為假設，請以學校行事曆為準）：先顧考試'
    elif school:
        sw = [i for i in work if i['slot'] == '學校']
        P['學校'] = (desc(sw) + '（推到熟、寫到順）') if sw else '學校課業'
    else:
        P['學校'] = ('寒假' if WINTER[0] <= x <= WINTER[1] else '暑假' if SUMMER[0] <= x <= SUMMER[1] else '週末／假日') + '：推導和題目併進圖書館'
    parts = []
    if vids: parts.append('看 ' + '、'.join(i['q'] for i in vids) + '（專心建觀念：卡住先講自己理解到哪，再問）')
    lw = [i for i in work if i['slot'] == '圖書館']
    if lw: parts.append(desc(lw))
    for p in past:
        parts.append(('計時作答：' + p['topic']) if p['q'] in ('計時作答', '重寫錯題') else ('檢討' + p['topic'].replace(' 檢討', '')))
    if parts: P['圖書館'] = '＋'.join(parts)
    elif day['plan'].get('圖書館'): P['圖書館'] = day['plan']['圖書館']
    if vids or day['plan'].get('圖書館', '').startswith('緩衝') is False:
        P['早通勤'] = '建模：看動畫（完整版），在腦中把圖像轉一圈'
    P['晚通勤'] = '建模：閉眼重建今天的物理圖像；講不出來的記下來明天問'
    if x >= D(2027, 11, 5): P.pop('早通勤', None)
    day['plan'] = P
for day in days:
    for kk in [k for k in day if k.startswith('_')]: day.pop(kk)
    if not day['plan']: day.pop('plan')
for x_ in keep:
    if x_['date'] == '2026-11-29': x_.setdefault('plan', {})['圖書館'] = '（這天的進度已順延到 11/30 起的新排程）'
d['days'] = keep + [x for x in days if x['items'] or x.get('plan')]
d['updated'] = dt.date.today().isoformat()
allit = [i for x in d['days'] for i in x['items']]
ids_ = [i['id'] for i in allit]
assert len(ids_) == len(set(ids_)), [i for i in ids_ if ids_.count(i) > 1][:10]
if '--dry' not in sys.argv: mark.save(d)
print('items', len(allit), 'days', len(d['days']))
