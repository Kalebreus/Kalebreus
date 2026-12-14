"""Build the profile activity panel from real GitHub contributions (stdlib only)."""
import argparse
import datetime as dt
import html
import json
import os
from pathlib import Path
import re
import urllib.request
from miku_scene import decorate

ROOT = Path(__file__).resolve().parents[1]
COLORS = ['#202741', '#244f76', '#287fa3', '#37bcca', '#a5f3fc']


def fetch_days():
    query = '''query($login:String!) { user(login:$login) {
      contributionsCollection { contributionCalendar {
        weeks { contributionDays { date contributionCount contributionLevel } }
      } }
    } }'''
    request = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': query, 'variables': {'login': 'Kalebreus'}}).encode(),
        headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                 'User-Agent': 'Kalebreus-profile', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get('errors'):
        raise RuntimeError(str(payload['errors']))
    levels = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
    weeks = payload['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return [{'date': d['date'], 'count': d['contributionCount'],
             'level': levels.index(d['contributionLevel'])}
            for week in weeks for d in week['contributionDays']]


def render(days):
    days = sorted(days, key=lambda d: d['date'])
    if not days:
        raise ValueError('Empty contribution calendar; keeping the previous panel.')
    for d in days:
        dt.date.fromisoformat(d['date'])
        if not isinstance(d['count'], int) or d['count'] < 0 or d['level'] not in range(5):
            raise ValueError('Invalid contribution data')
    end = dt.date.fromisoformat(days[-1]['date'])
    start = end - dt.timedelta(days=364)
    days = [d for d in days if start.isoformat() <= d['date'] <= end.isoformat()]
    total = sum(d['count'] for d in days)
    last30 = sum(d['count'] for d in days if d['date'] >= (end-dt.timedelta(days=29)).isoformat())
    active = sum(d['count'] > 0 for d in days)
    best = max(d['count'] for d in days)
    updated = end.strftime('%d/%m/%Y')
    stats = [('CONTRIBUIÇÕES / 365 DIAS', total), ('CONTRIBUIÇÕES / 30 DIAS', last30),
             ('DIAS COM ATIVIDADE / 365 DIAS', active), ('MELHOR DIA / 365 DIAS', best)]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="470" viewBox="0 0 1280 470" role="img" aria-labelledby="title desc">',
           '<title id="title">Atividade de Kalebreus no GitHub</title>',
           f'<desc id="desc">{total} contribuições nos últimos 365 dias e {last30} nos últimos 30 dias. Dados até {updated}.</desc>',
           '<rect x="1" y="1" width="1278" height="468" rx="24" fill="#101426" stroke="#303855"/>',
           '<g font-family="Arial, Helvetica, sans-serif">',
           '<text x="42" y="46" fill="#67e8f9" font-size="14" letter-spacing="3">GITHUB / ACTIVITY DASHBOARD</text>',
           '<text x="42" y="84" fill="#f5f3ff" font-size="27" font-weight="700">Cada contribuição, um passo adiante.</text>']
    accents = ['#67e8f9', '#c4b5fd', '#f9a8d4', '#fcd34d']
    for i, (label, value) in enumerate(stats):
        x = 42+i*304
        out += [f'<rect x="{x}" y="110" width="286" height="100" rx="14" fill="#171d34"/>',
                f'<text x="{x+18}" y="139" fill="#aebbd3" font-size="11" letter-spacing=".6">{label}</text>',
                f'<text x="{x+18}" y="187" fill="{accents[i]}" font-size="39" font-weight="700">{value}</text>']
    first = dt.date.fromisoformat(days[0]['date'])
    sunday = first-dt.timedelta(days=(first.weekday()+1)%7)
    previous_month = None
    for d in days:
        date = dt.date.fromisoformat(d['date'])
        week = (date-sunday).days//7
        row = (date.weekday()+1)%7
        x, y = 91+week*21, 260+row*19
        if date.month != previous_month and week <= 51:
            month = ['JAN','FEV','MAR','ABR','MAI','JUN','JUL','AGO','SET','OUT','NOV','DEZ'][date.month-1]
            out.append(f'<text x="{x}" y="247" fill="#8e9db9" font-size="10">{month}</text>')
            previous_month = date.month
        out.append(f'<rect x="{x}" y="{y}" width="16" height="15" rx="3" fill="{COLORS[d["level"]]}"><title>{d["date"]}: {d["count"]} contribuições</title></rect>')
    for y, label in [(291,'SEG'), (329,'QUA'), (367,'SEX')]:
        out.append(f'<text x="42" y="{y}" fill="#8e9db9" font-size="10">{label}</text>')
    out += [f'<text x="42" y="435" fill="#8e9db9" font-size="12">DADOS ATÉ {updated} · Contribuições registradas pelo GitHub</text>',
            '<text x="1010" y="435" fill="#8e9db9" font-size="11">MENOS</text>']
    for i, color in enumerate(COLORS):
        out.append(f'<rect x="{1062+i*21}" y="423" width="16" height="15" rx="3" fill="{color}"/>')
    out += ['<text x="1176" y="435" fill="#8e9db9" font-size="11">MAIS</text>', '</g></svg>']
    # CSS/SVG only: GitHub README images cannot execute JavaScript.
    # The final calendar stays visible after the one-shot intro. If animation
    # is disabled or unsupported, the default is the complete calendar.
    panel = '\n'.join(out)
    panel = panel.replace('<g font-family="Arial, Helvetica, sans-serif">',
                          '<g class="activity-data" font-family="Arial, Helvetica, sans-serif">', 1)
    intro = (ROOT/'assets/miku-intro.svg').read_text()
    panel = panel.removesuffix('</svg>') + intro + '</svg>\n'
    (ROOT/'assets').mkdir(exist_ok=True)
    panel = decorate(panel, days, ROOT)
    (ROOT/'assets/activity-dashboard.svg').write_text(panel)
    readme = ROOT/'README.md'
    if readme.exists():
        table = f'''<!-- ACTIVITY:START -->
| Indicador | Total |
| :--- | ---: |
| Contribuições nos últimos 365 dias | **{total}** |
| Contribuições nos últimos 30 dias | **{last30}** |
| Dias com atividade nos últimos 365 dias | **{active}** |
| Maior número de contribuições em um dia nesse período | **{best}** |

<sub>Dados até {updated}. Fonte: calendário de contribuições do GitHub. Atualização diária via GitHub Actions.</sub>
<!-- ACTIVITY:END -->'''
        text = readme.read_text()
        if '<!-- ACTIVITY:START -->' not in text or '<!-- ACTIVITY:END -->' not in text:
            raise ValueError('README activity markers missing')
        readme.write_text(re.sub(r'<!-- ACTIVITY:START -->.*?<!-- ACTIVITY:END -->', lambda _: table, text, flags=re.S))
    print(json.dumps(dict(total365=total, total30=last30, active_days=active, best_day=best, through=str(end))))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, help='Bootstrap from a public contribution-calendar JSON snapshot')
    args = parser.parse_args()
    render(json.loads(args.input.read_text())['contributions'] if args.input else fetch_days())


