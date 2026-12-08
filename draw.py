# Draws every card of the profile README into src/: the hand-made ones (hero, links, terminal, Warden) and the ones from live
# GitHub data (stats, heatmap, months). Follower counts are typed in below (FOLLOWERS). Run: GH_TOKEN=... python draw.py && python build.py (build.py embeds the fonts).
# A GitHub Action runs both every night, so the numbers stay current.
import datetime as dt, json, os, re, subprocess, urllib.request
from collections import defaultdict
HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''
DOTS = '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#1c2038"/></pattern></defs>'
def card(w, h):
    return f'<rect width="{w}" height="{h}" rx="22" fill="#0f1220"/><rect width="{w}" height="{h}" rx="22" fill="url(#g)"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="#2a2f4d"/>'
CREST = '''<path d="M100 14 L174 57 V143 L100 186 L26 143 V57 Z" fill="none" stroke="#eceefb" stroke-width="9" stroke-linejoin="round"/>
<text x="100" y="116" class="s" font-size="76" font-weight="800" letter-spacing="-3" fill="#eceefb" text-anchor="middle">DS</text>
<rect x="64" y="136" width="72" height="8" rx="4" fill="#ff8a3d"/>'''

def w(name, s): open(f'src/{name}.svg', 'w').write(s)

# hero
chips = [('indie developer', 1), ('building Warden', 0), ('PR audits', 0)]
x, cs = 208, []
for i, (t, hot) in enumerate(chips):
    cw = len(t) * 8.4 + 30
    cs.append(f'<g class="up" style="animation-delay:{.45 + i*.08:.2f}s"><rect x="{x}" y="214" width="{cw:.0f}" height="36" rx="18" fill="#171a2e" stroke="{"#ff8a3d" if hot else "#343a5e"}"/><text x="{x + 15}" y="237" class="m" font-size="14" fill="#eceefb">{t}</text></g>')
    x += cw + 12
w('hero', HEAD.format(w=1200, h=300, a="Hi, I'm Divyanshu. Indie developer building Warden: line-level PR audits for your whole repo.",
  css='.st{transform-box:fill-box;transform-origin:center;animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}') + DOTS + card(1200, 300) + f'''
<g class="up" transform="translate(40,52) scale(.72)">{CREST}</g>
<text x="206" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="#eceefb" style="animation-delay:.1s">Hi, I'm</text>
<rect x="410" y="60" width="372" height="76" rx="12" fill="#ff8a3d" class="up" style="animation-delay:.2s"/>
<text x="422" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="#0f1220" style="animation-delay:.2s">Divyanshu</text>
<text x="208" y="176" class="s up" font-size="23" fill="#b4b9da" style="animation-delay:.3s">Indie developer building Warden: line-level PR audits for your whole repo.</text>
{''.join(cs)}
<g class="st"><g transform="rotate(-4 1064 70)"><rect x="1000" y="44" width="128" height="50" rx="10" fill="#ff8a3d"/><text x="1064" y="76" class="m" font-size="19" font-weight="700" fill="#0f1220" text-anchor="middle">Warden</text></g></g>
</svg>''')

# link buttons
for name, label, sub, hot in [('btn-site', 'Warden', '', 1), ('btn-linkedin', 'LinkedIn', '', 0), ('btn-x', 'X', '@divyanshusindhu', 0), ('btn-instagram', 'Instagram', '@divyanshu_sindhu', 0)]:
    bw = int(len(label) * 10.2 + (len(sub) * 8.4 + 14 if sub else 0) + 44)
    fg, bg, bd = ('#0f1220', '#ff8a3d', '#ff8a3d') if hot else ('#eceefb', '#171a2e', '#343a5e')
    w(name, HEAD.format(w=bw, h=46, a=label, css='') + f'''<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>
<text x="22" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{label}{f'<tspan font-weight="400" fill="#9aa0c3" font-size="14" dx="14">{sub}</tspan>' if sub else ''}</text>
</svg>''')

# terminal
lines = [('$', 'whoami', 'p'), ('', 'divyanshu sindhu  ·  indie developer', 'b'), ('', 'Working on my own things.', 'o'),
         ('$', 'cat now.txt', 'p'), ('→', 'building Warden: line-level PR audits with full repo indexing', 'n'),
         ('→', 'syntax-highlighted diffs and copy-ready patch fixes', 'n'), ('→', 'live at warden.divyanshusindhu.live', 'n')]
y, out = 112, []
for i, (p, t, k) in enumerate(lines):
    if k == 'p' and i: y += 12
    d = .4 + i * .35
    pc = '#ff8a3d' if p == '$' else '#7a80a8'
    tc = {'p': '#eceefb', 'b': '#eceefb', 'o': '#b4b9da', 'n': '#d6d9f0'}[k]
    fw = '700' if k in 'pb' else '400'
    tx = 64 if p else 64
    out.append(f'<g class="ty" style="animation-delay:{d:.2f}s">' + (f'<text x="64" y="{y}" class="m" font-size="18" font-weight="700" fill="{pc}">{p}</text>' if p else '') +
               f'<text x="{90 if p else 64}" y="{y}" class="m" font-size="18" font-weight="{fw}" fill="{tc}">{t}</text></g>')
    y += 34
H = y + 52
out.append(f'<g class="ty" style="animation-delay:{.4 + len(lines)*.35:.2f}s"><text x="64" y="{y + 12}" class="m" font-size="18" font-weight="700" fill="#ff8a3d">$</text><rect x="90" y="{y - 3}" width="11" height="20" fill="#ff8a3d" class="bl"/></g>')
w('terminal', HEAD.format(w=1200, h=H + 20, a='whoami: Divyanshu Sindhu, indie developer. Now: building Warden, line-level PR audits with full repo indexing, syntax-highlighted diffs and copy-ready patch fixes, live at warden.divyanshusindhu.live.',
  css='.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}') + DOTS + card(1200, H + 20) + f'''
<rect x="24" y="24" width="1152" height="{H - 28}" rx="14" fill="#131629" stroke="#2a2f4d"/>
<circle cx="50" cy="52" r="6" fill="#ff6b6b"/><circle cx="70" cy="52" r="6" fill="#3e4468"/><circle cx="90" cy="52" r="6" fill="#ff8a3d"/>
<text x="600" y="57" class="m" font-size="14" fill="#7a80a8" text-anchor="middle">divyanshu@dev: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="#2a2f4d"/>
{''.join(out)}
</svg>''')

# ---- live GitHub numbers ----
LOGIN = 'DivyanshuSindhu09'
def load_calendar():
    try:
        token = os.environ.get('GH_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        token = ''
    if token:  # GraphQL, used by the nightly Action
        q = '{ user(login:"%s"){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }' % LOGIN
        req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(), {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'})
        c = json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']
        return c['totalContributions'], [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in w_['contributionDays']] for w_ in c['weeks']]
    # no token: read the public calendar page (same numbers)
    page = urllib.request.urlopen(urllib.request.Request(f'https://github.com/users/{LOGIN}/contributions', headers={'User-Agent': 'profile-readme'})).read().decode()
    cells = re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="(contribution-day-component-\d+-\d+)"', page)
    tips = dict(re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>\s*([^<]*)', page))
    cnt = lambda t: int(t.split()[0]) if t.strip()[:1].isdigit() else 0
    ds = sorted((dt.date.fromisoformat(d), cnt(tips.get(i, ''))) for d, i in cells)
    sun = ds[0][0] - dt.timedelta(days=(ds[0][0].weekday() + 1) % 7)
    ws = defaultdict(list)
    for d, n in ds: ws[(d - sun).days // 7].append((d, n))
    return sum(n for _, n in ds), [ws[k] for k in sorted(ws)]
_total, weeks = load_calendar()
cal = {'totalContributions': _total}
days = [d for w in weeks for d in w]
today = days[-1][0]
fmt = lambda n: f'{n:,}'
mon = lambda d: d.strftime('%b')

months = defaultdict(int)
for d, n in days: months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)}
bk = max(full, key=full.get)
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'

# stats: 3 tiles, each filled by its number and 2 short lines
yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: x[1])
tiles = [(fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
         (fmt(full[bk]), ['my most productive month,', dt.date(bk[0], bk[1], 1).strftime("%B %Y")], 0),
         (fmt(bd_n), ['my record for a single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], 0)]
ts = []
for i, (big, small, hot) in enumerate(tiles):
    x = 48 + i * 376
    fg, sub, bg = ('#0f1220', '#5a2d10', '#ff8a3d') if hot else ('#eceefb', '#9aa0c3', '#171a2e')
    ts.append(f'''<g class="up" style="animation-delay:{.15 + i*.1:.2f}s"><rect x="{x}" y="108" width="352" height="168" rx="16" fill="{bg}" stroke="{'#ff8a3d' if hot else '#2a2f4d'}"/>
<text x="{x+22}" y="182" class="s" font-size="66" font-weight="800" letter-spacing="-2.4" fill="{fg}">{big}</text>
<text x="{x+22}" y="220" class="m" font-size="14" fill="{sub}">{small[0]}</text><text x="{x+22}" y="242" class="m" font-size="14" fill="{sub}">{small[1]}</text></g>''')
w('stats', HEAD.format(w=1200, h=316, a=f"On GitHub: {tiles[0][0]} contributions in the last year, {tiles[1][0]} in my most productive month, {tiles[2][0]} as my record for a single day.", css='') + DOTS + card(1200, 316) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#eceefb">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="#7a80a8" text-anchor="end">{stamp}</text>
{''.join(ts)}
</svg>''')

# heatmap: the last 26 weeks, one cell per day with its count
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]
def shade(n):
    if not n: return '#181b30', '#3e4468'
    lv = sum(n > c for c in cut)
    return [('#4a2f3c', '#f2c7aa'), ('#8f4a2b', '#eceefb'), ('#d96a26', '#0f1220'), ('#ff8a3d', '#0f1220')][lv]
cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    x = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or ci == 0):
            seen.add(d.month); labels.append(f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="#9aa0c3">{mon(d)}</text>')
        y = 128 + ((d.weekday() + 1) % 7) * 42.4
        bg, fg = shade(n)
        cells.append(f'<g class="pop" style="animation-delay:{ci*.025:.3f}s"><rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="{bg}"/>' + (f'<text x="{x+19:.1f}" y="{y+24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="{fg}" text-anchor="middle">{n}</text>' if n else '') + '</g>')
six = sum(n for w_ in last for _, n in w_)
legend = ''.join(f'<rect x="{1000 + k*22}" y="453" width="16" height="16" rx="4" fill="{c}"/>' for k, c in enumerate(['#181b30', '#4a2f3c', '#8f4a2b', '#d96a26', '#ff8a3d']))
w('heatmap', HEAD.format(w=1200, h=490, a=f'{fmt(six)} contributions in the last 6 months, shown per day.', css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}') + DOTS + card(1200, 490) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#ff8a3d">{fmt(six)}<tspan fill="#eceefb" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="#7a80a8">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="#7a80a8" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="#7a80a8">more</text>
</svg>''')

# months: the last 12 months as bars, the current month marked "so far"
keys = sorted(months)[-12:]
top = max(months[k] for k in keys) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]; h = max(3, 190 * n / top); x = 48 + i * 92.5; y = 300 - h
    hot = k == bk
    bars.append(f'''<rect x="{x+12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{'#ff8a3d' if hot else '#323859'}" class="bar" style="animation-delay:{.1 + i*.06:.2f}s"/>
<text x="{x+45:.1f}" y="{y-10:.1f}" class="m up" font-size="14" font-weight="600" fill="{'#ff8a3d' if hot else '#d6d9f0'}" text-anchor="middle" style="animation-delay:{.5 + i*.06:.2f}s">{fmt(n)}</text>
<text x="{x+45:.1f}" y="326" class="m" font-size="14" fill="#9aa0c3" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>''' + (f'<text x="{x+45:.1f}" y="346" class="m" font-size="12" fill="#7a80a8" text-anchor="middle">so far</text>' if k == (today.year, today.month) else ''))
first = next(months[k] for k in keys if months[k])
w('months', HEAD.format(w=1200, h=370, a=f'Contributions per month over the last 12 months, from {first} to {fmt(full[bk])}.', css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}') + DOTS + card(1200, 370) + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#eceefb">From {first} to <tspan fill="#ff8a3d">{fmt(full[bk])}</tspan> a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="#2a2f4d"/>
{''.join(bars)}
</svg>''')
# followers: typed in by hand (LinkedIn and X can't be read without their APIs). Edit and push to update.
FOLLOWERS = [('li', 'LinkedIn', '4.5k', 'linkedin.com/in/divyanshusindhu09'), ('x', 'X  @divyanshusindhu', '70', 'x.com/divyanshusindhu')]
for key, name, n, url in FOLLOWERS:
    w(f'follow-{key}', HEAD.format(w=580, h=210, a=f'{n} followers on {name.strip()}. Follow.', css='') + DOTS + card(580, 210) + f'''
<text x="48" y="60" class="m up" font-size="14" font-weight="600" fill="#9aa0c3" letter-spacing=".5">{name.upper()}</text>
<text x="46" y="128" class="s up" font-size="64" font-weight="800" letter-spacing="-2.4" fill="#eceefb" style="animation-delay:.1s">{n}<tspan class="m" font-size="18" font-weight="400" letter-spacing="0" fill="#9aa0c3" dx="14">followers</tspan></text>
<rect x="48" y="152" width="484" height="2" rx="1" fill="#2a2f4d"/><rect x="48" y="151" width="56" height="4" rx="2" fill="#ff8a3d"/>
<text x="48" y="186" class="m" font-size="14" fill="#7a80a8">{url}</text>
<g class="up" style="animation-delay:.5s"><rect x="420" y="40" width="112" height="36" rx="10" fill="#ff8a3d"/><text x="476" y="64" class="m" font-size="15" font-weight="700" fill="#0f1220" text-anchor="middle">follow →</text></g>
</svg>''')

# Warden: what I'm building now. The four steps are a real sequence, so they are numbered.
steps = [('Index', 'the whole repo'), ('Audit', 'line by line'), ('Read', 'highlighted diffs'), ('Fix', 'copy the patch')]
cs = []
for i, (t, sub) in enumerate(steps):
    x = 48 + i * 282
    cs.append(f'''<g class="up" style="animation-delay:{.6 + i*.08:.2f}s"><rect x="{x}" y="292" width="258" height="78" rx="12" fill="#171a2e" stroke="#2a2f4d"/>
<rect x="{x}" y="292" width="258" height="78" rx="12" fill="none" stroke="#ff8a3d" stroke-width="2" class="hl" style="animation-delay:{1.4 + i:.1f}s"/>
<text x="{x+16}" y="323" class="m" font-size="12" fill="#7a80a8">0{i+1}</text>
<text x="{x+44}" y="323" class="m" font-size="16" font-weight="700" fill="#eceefb">{t}</text>
<text x="{x+16}" y="352" class="m" font-size="12" fill="#9aa0c3">{sub}</text></g>''')
w('warden', HEAD.format(w=1200, h=440, a='Now building Warden: line-level PR audits backed by full repo indexing, syntax-highlighted diffs and copy-ready patch fixes. Live at warden.divyanshusindhu.live.',
  css='.hl{opacity:0;animation:hl 4s linear infinite both}@keyframes hl{0%{opacity:0}4%,22%{opacity:1}27%,100%{opacity:0}}@media (prefers-reduced-motion:reduce){.hl{opacity:0}}') + DOTS + card(1200, 440) + f'''
<text x="48" y="68" class="m up" font-size="15" font-weight="600" fill="#ff8a3d" letter-spacing=".5">now building Warden</text>
<text x="46" y="132" class="s up" font-size="50" font-weight="800" letter-spacing="-1.5" fill="#eceefb" style="animation-delay:.1s">Line-level audits for every PR</text>
<g class="s up" font-size="20" fill="#9aa0c3" style="animation-delay:.2s">
<text x="48" y="182">Warden checks every pull request against a full index of your repo, not just the diff.</text>
<text x="48" y="212">Diffs are syntax-highlighted, and each finding comes with a patch you can copy and apply.</text>
</g>
<text x="48" y="268" class="m up" font-size="14" fill="#7a80a8" style="animation-delay:.5s">one pass, from pull request to patch</text>
{''.join(cs)}
<text x="1152" y="410" class="m up" font-size="15" font-weight="600" fill="#ff8a3d" text-anchor="end" style="animation-delay:1s">warden.divyanshusindhu.live →</text>
</svg>''')
print('drawn', today, '| last year:', cal['totalContributions'], '| top month:', full[bk])
