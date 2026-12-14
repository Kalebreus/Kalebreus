"""Animated SVG choreography; no scripts, invented contributions or audio."""
import datetime as dt
import re
from pathlib import Path


def timeline(days):
    """Give real contributions enough reading time; share one clock for all FX."""
    clock = 0.0
    events = []
    for day in days:
        hold = 1.8 if day['count'] > 0 else .04
        events.append((clock, clock+hold, day))
        clock += hold
    scan_end = clock
    sit_end = scan_end+4.8
    return events, scan_end, sit_end, sit_end+6.9


def visible_between(start, end, duration):
    points = []
    if start > 0:
        points.append('0% {opacity:0}')
    points += [f'{start/duration*100:.7f}% {{opacity:1}}',
               f'{end/duration*100:.7f}% {{opacity:0}}', '100% {opacity:0}']
    return ''.join(points)


def decorate(panel, days, root):
    sheet = (root/'assets/miku-sprites.svg').read_text()
    sprite_defs = sheet[sheet.index('<defs>')+6:sheet.index('</defs>')]
    events, scan_end, sit_end, duration = timeline(days)
    scan_percent = scan_end/duration*100
    sit_percent = sit_end/duration*100
    walk_percent = min(3.6, scan_end)/duration*100
    frames = []
    glow_frames = []
    stroke_frames = []
    report_css = []
    reports = []
    sunday = dt.date.fromisoformat(days[0]['date'])
    sunday -= dt.timedelta(days=(sunday.weekday()+1)%7)
    for i, (start, end, day) in enumerate(events):
        date = dt.date.fromisoformat(day['date'])
        x = 91+((date-sunday).days//7)*21
        y = 260+((date.weekday()+1)%7)*19
        percentage = start/duration*100
        frames.append(f'{percentage:.7f}% {{transform:translate({x}px,{y}px)}}')
        active = day['count'] > 0
        color = '#f9a8d4' if day['count'] >= 10 else '#fcd34d'
        glow_frames.append(f'{percentage:.7f}% {{opacity:{1 if active else 0};fill:{color}}}')
        stroke_frames.append(f'{percentage:.7f}% {{stroke:{color if active else "#a5fff1"}}}')
        report_css.append(f'@keyframes miku-report-{i} {{'+visible_between(start,end,duration)+'}')
        date_label = date.strftime('%d/%m/%Y')
        noun = 'contribuição' if day['count'] == 1 else 'contribuições'
        message = (f'Em {date_label} você fez {day["count"]} {noun}!'
                   if active else f'Em {date_label}: nenhuma contribuição registrada.')
        detail = ('Olha esse brilho! Esse dia tem atividade de verdade.'
                  if active else 'Vamos ao próximo quadradinho do calendário!')
        reports.append(
            f'<g class="miku-day-report" data-date="{day["date"]}" data-count="{day["count"]}" '
            f'style="animation-name:miku-report-{i}">'
            f'<text x="303" y="578" fill="{color if active else "#c4d9e5"}" font-size="23">{message}</text>'
            f'<text x="303" y="610" fill="#a6c4d7" font-size="15">{detail}</text>'
            f'<text x="1165" y="599" text-anchor="end" fill="{color if active else "#8295ac"}" font-size="40" font-weight="700">{day["count"]}</text>'
            '</g>')
    route = '\n'.join(frames)
    # The square cursor and character share the very same data-derived route.
    style = '''
    .miku-live { animation: live-start .6s 3.7s both; }
    .miku-traveller { opacity:0; animation: miku-route 30s steps(1,end) 4s infinite, miku-on-grid 30s steps(1,end) 4s infinite; }
    .miku-click { animation: miku-hit-color 30s steps(1,end) 4s infinite; }
    .miku-active-glow { opacity:0; animation: miku-active-days 30s steps(1,end) 4s infinite; }
    .miku-day-report { opacity:0; animation-duration:30s;animation-timing-function:steps(1,end);animation-delay:4s;animation-iteration-count:infinite; }
    .miku-stage { animation: miku-stage-walk 30s linear 4s infinite; }
    .miku-pose-walk { opacity:1; animation:miku-walk-phase 30s steps(1,end) 4s infinite; }
    .miku-speech-walk { opacity:1; animation:miku-idle-speech 30s steps(1,end) 4s infinite; }
    .miku-pose-touch { opacity:0; animation:miku-touch-phase 30s steps(1,end) 4s infinite; }
    .miku-pose-sit,.miku-speech-sit { opacity:0; animation:miku-sit-phase 30s steps(1,end) 4s infinite; }
    .miku-pose-sing,.miku-speech-sing { opacity:0; animation:miku-sing-phase 30s steps(1,end) 4s infinite; }
    .miku-speech-scan { opacity:0; animation:miku-scan-phase 30s steps(1,end) 4s infinite; }
    .miku-bop { transform-origin:125px 670px; animation:miku-bop .55s ease-in-out 4s infinite alternate; }
    .miku-note-float { animation:miku-note-float 1s ease-in-out infinite alternate; }
    .miku-eq { transform-box:fill-box;transform-origin:center bottom;animation:miku-eq .45s ease-in-out infinite alternate; }
    @keyframes live-start {from {opacity:0}to {opacity:1}}
    @keyframes miku-on-grid {0% {opacity:1} 61%,100% {opacity:0}}
    @keyframes miku-idle-speech {0%,100% {opacity:0}}
    @keyframes miku-stage-walk {0% {transform:translateX(0)}6% {transform:translateX(28px)}12% {transform:translateX(0)}100% {transform:translateX(0)}}
    @keyframes miku-walk-phase {0% {opacity:1}12%,100% {opacity:0}}
    @keyframes miku-touch-phase {0% {opacity:0}12% {opacity:1}61%,100% {opacity:0}}
    @keyframes miku-scan-phase {0% {opacity:0}12% {opacity:1}61%,100% {opacity:0}}
    @keyframes miku-sit-phase {0% {opacity:0}61% {opacity:1}77%,100% {opacity:0}}
    @keyframes miku-sing-phase {0% {opacity:0}77% {opacity:1}100% {opacity:1}}
    @keyframes miku-bop {from {transform:translateY(0)}to {transform:translateY(-3px)}}
    @keyframes miku-note-float {from {transform:translateY(4px)}to {transform:translateY(-9px)}}
    @keyframes miku-eq {from {transform:scaleY(.2)}to {transform:scaleY(1)}}
    @media (prefers-reduced-motion: reduce) {
      .miku-live,.miku-traveller,.miku-click,.miku-stage,.miku-pose-walk,.miku-pose-touch,.miku-pose-sit,.miku-pose-sing,.miku-speech-walk,.miku-speech-scan,.miku-speech-sit,.miku-speech-sing,.miku-bop,.miku-note-float,.miku-eq {animation:none}
      .miku-traveller,.miku-day-report {display:none;animation:none}
      .miku-live,.miku-pose-walk,.miku-speech-walk {opacity:1}
      .miku-pose-touch,.miku-pose-sit,.miku-pose-sing,.miku-speech-scan,.miku-speech-sit,.miku-speech-sing {opacity:0}
    }
    '''
    # All positions, glow states, counters, poses and bubbles use this one clock.
    phase = {'61':scan_percent, '77':sit_percent, '12':walk_percent, '6':walk_percent/2}
    style = re.sub(r'(?<![\d.])(61|77|12|6)%',
                   lambda m:f'{phase[m[1]]:.7f}%',
                   style.replace('30s',f'{duration:.6f}s'))
    style += '@keyframes miku-route {'+route+f'\n{scan_percent:.7f}%,100% {{transform:translate(1190px,365px)}}'+'}'
    style += '@keyframes miku-active-days {'+''.join(glow_frames)+f'{scan_percent:.7f}%,100% {{opacity:0}}'+'}'
    style += '@keyframes miku-hit-color {'+''.join(stroke_frames)+'}'
    style += ''.join(report_css)
    glow_filter = ('<filter id="miku-day-glow" x="-100%" y="-100%" width="300%" height="300%">'
                   '<feGaussianBlur in="SourceGraphic" stdDeviation="2.5" result="halo"/>'
                   '<feMerge><feMergeNode in="halo"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    frame_clips = ('<clipPath id="miku-top-frame" clipPathUnits="userSpaceOnUse"><rect width="256" height="236"/></clipPath>'
                   '<clipPath id="miku-bottom-frame" clipPathUnits="userSpaceOnUse"><rect width="256" height="272"/></clipPath>')
    defs = '<defs>'+sprite_defs+glow_filter+frame_clips+'<style>'+style+'</style></defs>'

    def sprite(pose, x, y, size, klass=''):
        vx, vy = {'walk':(0,0),'touch':(256,0),'sit':(0,240),'sing':(256,240)}[pose]
        lower = pose in ['sit','sing']
        clip = 'miku-bottom-frame' if lower else 'miku-top-frame'
        scale = size/(272 if lower else 256)
        return (f'<g class="{klass}" transform="translate({x} {y})">'
                f'<g transform="scale({scale})"><g clip-path="url(#{clip})">'
                f'<use href="#miku-action-sheet" x="{-vx}" y="{-vy}"/></g></g></g>')

    live = [defs, '<g class="miku-live" aria-label="Miku percorre os dias, toca nos quadrados, senta e canta visualmente; sem áudio.">',
            '<rect x="1" y="478" width="1278" height="237" rx="24" fill="#111b30" stroke="#28485b"/>',
            '<path d="M35 677H1245" stroke="#35c9c8" stroke-opacity=".35"/>',
            '<g class="miku-pose-sit"><rect x="78" y="591" width="120" height="9" rx="3" fill="#4b8c96"/><path d="M92 600V660M184 600V660" stroke="#315366" stroke-width="5"/></g>',
            '<g class="miku-stage"><g class="miku-bop">']
    for pose in ['walk','touch','sit','sing']:
        live.append(sprite(pose,35,485,195,'miku-pose-'+pose))
    live += ['</g></g>',
             '<g font-family="Arial, Helvetica, sans-serif">',
             '<text x="285" y="516" fill="#67e8f9" font-size="12" letter-spacing="3">MIKU LIVE / COMPANHEIRA DE CÓDIGO</text>',
             '<rect x="274" y="537" width="951" height="99" rx="18" fill="#1b2c44" stroke="#36707a"/>',
             '<path d="M275 568L255 582 275 592" fill="#1b2c44" stroke="#36707a"/>',
             '<g class="miku-speech-walk"><text x="303" y="578" fill="#f3fbff" font-size="24">Oi! Vamos passear pelo seu calendário?</text><text x="303" y="610" fill="#a6c4d7" font-size="15">Cada quadradinho é um dia da sua jornada.</text></g>',
             *reports,
             '<g class="miku-speech-sit"><text x="303" y="578" fill="#f3fbff" font-size="24">Uma pausa na beiradinha... você já fez muita coisa!</text><text x="303" y="610" fill="#a6c4d7" font-size="15">Seu progresso está nos pequenos passos de cada projeto.</text></g>',
             '<g class="miku-speech-sing"><text x="303" y="578" fill="#f3fbff" font-size="24">♪ Mais um dia, mais uma ideia para criar! ♪</text><text x="303" y="610" fill="#a6c4d7" font-size="15">♫ Código e imaginação, vamos juntos programar! ♫</text></g>',
             '<text x="285" y="670" fill="#799ab3" font-size="12">Contagem real por dia · Atualização diária pelo GitHub · Balões sem áudio</text>',
             '<text x="1245" y="700" text-anchor="end" fill="#648297" font-size="10">HATSUNE MIKU / PIXEL FAN ART NÃO OFICIAL</text>',
             '</g>', '<g class="miku-pose-sing">',
             '<g class="miku-note-float" fill="#67e8f9" font-family="Arial" font-size="24"><text x="55" y="533">♪</text><text x="209" y="549" fill="#f9a8d4">♫</text></g>']
    for i in range(8):
        live.append(f'<rect class="miku-eq" x="{1080+i*15}" y="650" width="8" height="22" rx="2" fill="{["#67e8f9","#c4b5fd","#f9a8d4"][i%3]}" style="animation-delay:{i*.09}s"/>')
    live += ['</g>', '<g class="miku-traveller" aria-hidden="true">',
             '<rect class="miku-active-glow" x="0" y="0" width="16" height="15" rx="3" fill="#fcd34d" fill-opacity=".55" filter="url(#miku-day-glow)"/>',
             '<rect class="miku-click" x="-2" y="-2" width="20" height="19" rx="4" fill="none" stroke="#a5fff1" stroke-width="2"/>',
             sprite('touch',-50,-23,64), '</g></g>']
    panel = panel.replace('height="470" viewBox="0 0 1280 470"',
                          'height="720" viewBox="0 0 1280 720"',1)
    return panel.removesuffix('</svg>\n')+''.join(live)+'</svg>\n'

