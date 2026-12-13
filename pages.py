"""Korean static views. All paths stay relative to the Pages project."""
import re
from html import escape as e

import season as s
from icons import icon
from season import character as c, external, inline

NAV = {'index': '캐릭터', 'trade': '거래소', 'builds': '빌드 비교',
       'farm': '파밍 일지', 'history': '변경 기록'}
RESISTS = [('fire', '화염'), ('ice', '냉기'), ('bolt', '번개'), ('chaos', '카오스')]
GROUPS = {g['id']: g for g in s.trades}


def table(rows):
    heads, *data = rows
    titles = ''.join(f'<th scope="col">{e(h)}</th>' for h in heads)
    items = []
    for row in data:
        cells = ''.join(f'<td data-label="{e(h)}">{inline(cell)}</td>'
                        for h, cell in zip(heads, row, strict=True))
        items.append(f'<tr>{cells}</tr>')
    return f'<table><thead><tr>{titles}</tr></thead><tbody>{"".join(items)}</tbody></table>'


def more(url, label):
    return f'<a class="more" href="{url}">{label}{icon("next")}</a>'


def panel(symbol, title, body, action='', anchor='', style=''):
    attr = f' id="{anchor}"' if anchor else ''
    return f'''<section class="panel {style}"{attr}>
    <div class="head"><h2>{icon(symbol)}{title}</h2>{action}</div>{body}</section>'''


def note(text):
    return f'<div class="note">{icon("info")}<span>{e(text)}</span></div>'


def loot(group):
    return f'<span aria-hidden="true" class="loot {e(group["icon"])}"></span>'


def layout(slug, content, subtitle=''):
    name = e(c['name'])
    title = NAV[slug]
    menu = []
    for page, label in NAV.items():
        active = ' aria-current="page"' if page == slug else ''
        menu.append(f'<a href="{page}.html"{active}>{label}</a>')
    if slug == 'index':
        hero = f'''<div class="hero"><div class="wrap">
          <div class="eyebrow">Conquerors of Wraeclast</div>
          <h1>{name} <span class="level">Lv. {c["level"]}</span></h1>
          <div class="classline"><b>{e(c["build"])}</b><span>◆</span>{e(c["class"])}</div>
          <div class="meta"><span>{icon("map")}{e(c["act"])}</span>
          <span>{icon("star")}전직 {c["ascendancy"]}포인트</span>
          <span>{icon("date")}{e(c["date"].replace("-", "."))} 기준</span></div>
        </div></div>'''
    else:
        hero = f'''<div class="subhero"><div class="wrap">
          <div class="eyebrow">{name} · Lv. {c["level"]}</div>
          <h1>{title}</h1><p>{subtitle}</p></div></div>'''
    return f'''<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0e0d13">
<meta name="description" content="{name}의 PoE 2 시즌 노트 · {e(c['build'])} 빌드, 장비 검색과 파밍 일지">
<title>{title} · {name} | PoE 2 시즌 노트</title>
<link rel="icon" href="mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css"><script src="app.js" defer></script>
</head><body>
<a class="skip" href="#main">본문 바로가기</a>
<header><div class="wrap topline">
<a class="brand" href="index.html"><img src="mark.svg" alt="" width="36" height="36"><strong>PoE 2</strong> 시즌 노트</a>
<nav aria-label="시즌 메뉴">{"".join(menu)}</nav>
<a class="profile" href="{e(s.references['캐릭터'])}" rel="noopener noreferrer" target="_blank">poe.ninja {icon("out")}</a>
</div></header>
{hero}
<main class="wrap" id="main">{content}</main>
<footer class="wrap"><span>PoE 2 · 1.0.0 &nbsp; / &nbsp; 정복자 일반 거래 리그</span>
<div>{external(s.GITHUB + '/blob/main/notes/season.md','시즌 노트 원문 ↗')}
{external(s.GITHUB,'GitHub ↗')}</div></footer>
</body></html>
'''


def vitals():
    primary = [('life', '생명력'), ('es', '에너지 보호막'), ('evasion', '회피')]
    secondary = [('mana', '마나'), ('spirit', '정신력'), ('str', '힘'), ('dex', '민첩'), ('int', '지능')]
    cards = ''.join(f'<div><span>{icon(key)}{label}</span><b>{c[key]:,}</b></div>'
                    for key, label in primary)
    attr = ''.join(f'<span>{label} <b>{c[key]}</b></span>' for key, label in secondary)
    bars = ''
    cap = c['cap']
    for (key, label), raw in zip(RESISTS, c['uncapped'], strict=True):
        value = min(raw, cap)
        width = max(0, value / cap * 100)
        bars += f'''<div class="res {key}"><span>{icon(key)}{label}</span>
          <div class="track"><i style="width:{width:.2f}%"></i></div><b>{value}%</b></div>'''
    body = f'''<div class="primary">{cards}</div><div class="attr">{attr}</div>
        <div class="res-title"><h3>저항</h3><small>{e(c['source'])} 기준 · 상한 {cap}%</small></div>
        {bars}'''
    return panel('chart', '캐릭터 능력치', body, more('history.html#delta', '이전 수치 비교'))


def shopping():
    lines = ''
    for key in c['priorities']:
        group = GROUPS[key]
        _, url, detail = next(s.searches(group))
        lines += f'''<a class="pick" href="{e(url)}" target="_blank" rel="noopener noreferrer">
          {loot(group)}<div><h3>{e(group["item"])} <small>{e(group["tag"])}</small></h3>
          <p>{e(detail)}</p></div><span class="go">{icon("out")}</span></a>'''
    body = f'''<div class="focus">{icon("fire")}{e(c['focus'])}</div>{lines}
    <a class="cta" href="trade.html#estimate">교체 후 저항 계산 {icon("arrow")}</a>'''
    return panel('gem', '장비 교체 순서', body, more('trade.html', '전체 검색'), style='shopping')


def home():
    dashboard = f'<div class="grid">{vitals()}{shopping()}</div>'
    gear = table([['부위', '장착 옵션', '다음 판단'], *c['equipment']])
    body = f'''<p>{e(c["plan"])}</p>{note(c["tip"])}{gear}'''
    return layout('index', dashboard + panel('gear', '장착 장비', body,
                  more('history.html#gear', 'Lv. 60 장비와 젬'), 'equipment'))


def trade_panel(group):
    rows = ''
    for label, url, detail in s.searches(group):
        rows += f'''<a href="{e(url)}" class="query" target="_blank" rel="noopener noreferrer">
         <strong>{e(label)}</strong><span>{e(detail)}</span>{icon("out")}</a>'''
    return f'''<section class="panel" id="{e(group["id"])}"><div class="itemhead">
        {loot(group)}<div><h2>{e(group["item"])} <small>{e(group["tag"])}</small></h2>
        <p>{e(group["why"])}</p></div></div>{rows}</section>'''


def estimator():
    raw = ','.join(map(str, c['uncapped'][:3]))
    labels = ''.join(f'<span class="{key}">{name} <b></b></span>' for key, name in RESISTS[:3])
    calc = f'''<form id="calculator" data-base="{raw}" data-cap="{c["cap"]}" hidden>
    <p>각 원소에 교체로 얻는 저항에서 잃는 저항을 뺀 값을 입력하세요. 상한 적용 전 수치에 합산합니다.</p>
    <div class="fields">{"".join(f'<label>{name} 변화 (%p)<input type="number" name="{key}" value="0" step="1"></label>' for key, name in RESISTS[:3])}</div>
    <div class="calc-bottom"><output aria-live="polite">{labels}</output><button type="reset">초기화</button></div>
    </form>'''
    before = ' / '.join(map(str, c['uncapped'][:3]))
    msg = f'상한 적용 전 화염 / 냉기 / 번개는 {before}%로 추정합니다. ' + c['resistNote']
    return panel('compare', '교체 후 저항 계산', note(msg) + calc + f'''
    <details open><summary>Lv. 61 조합별 예상치 · 화염 / 냉기 / 번개</summary>
    <p>조합은 각각 독립적으로 계산했습니다. 룬과 반지 교체를 동시에 적용하지 마세요.</p>
    {table(s.forecasts)}</details>''', anchor='estimate')


def trade():
    jumps = ''.join(f'<a href="#{e(g["id"])}">{e(g["item"])}</a>' for g in s.trades)
    body = f'''<div class="jumps">{jumps}<a href="#estimate">저항 계산</a></div>
    <div class="guide"><b>{e(c["focus"])}</b> · {e(c["budget"])}
    <p>장비와 플라스크는 요구 레벨 {s.trade_level()} 이하, 룬은 레벨 제한이 없습니다. 가격과 통화는 자유입니다.
    실제 매물과 환율은 미확인입니다. 결과가 없으면 총합과 고정 옵션을 구분하고 한 조건씩 풀어 보세요.</p></div>'''
    body += ''.join(trade_panel(group) for group in s.trades)
    body += estimator()
    body += f'<div class="guide">{more("history.html#old-trade","Lv. 60 과거 거래 검색")}</div>'
    return layout('trade', body, '카카오 거래소 · 정복자 일반 리그 · 즉시 구입 · 낮은 가격순')


def build_comparison():
    parts = s.builds.split('### ')[1:]
    options = ''
    for block in parts:
        heading, text = block.strip().split('\n', 1)
        content = ''.join(f'<p>{inline(line.removeprefix("- "))}</p>'
                          for line in text.splitlines() if line)
        options += f'<details><summary>{e(heading)}</summary>{content}</details>'
    body = panel('target', '운영 방향', f'<p>{e(c["plan"])}</p>' + table(next(s.tables(s.plan))) +
                 f'<p>{inline(s.plan.strip().splitlines()[-1])}</p>')
    body += panel('book', '시즌 초 세 빌드', note('2026년 12월 13일 초기 조사입니다. 능력치와 시세는 당시 기준입니다.') +
                  f'<p>{inline(s.builds.splitlines()[2])}</p>' + table(s.comparisons) + options)
    return layout('builds', body, '같은 예산에서 조작 부담, 맵핑, 희귀 몬스터와 보스 처리 시간을 비교합니다.')


def history():
    timeline = ''
    for date, stage, change, reason in reversed(s.changes[1:]):
        when = '2026.12.13' if date == '12/13' else date
        timeline += f'''<li><small>{e(when)} KST</small><div><h3>{e(stage)}</h3>
            <p>{e(change)}</p><p>{e(reason)}</p></div></li>'''
    body = panel('date', '시즌 변경 내역', f'<ol class="timeline">{timeline}</ol>')
    body += panel('compare', '방어구 교체 전후', table([['항목', 'Lv. 60 교체 전', 'Lv. 61 교체 후'], *s.stats[1:]]), anchor='delta')
    body += panel('gear', 'Lv. 60 장비와 젬',
                  note('교체 전 최초 기록입니다. 당시 PoB에는 주 무기와 일부 젬이 누락되어 닌자 화면으로 보완했습니다.') +
                  f'<h3>젬 연결</h3>{table(s.old_gems)}<h3>장착 장비</h3>{table(s.old_items)}' +
                  f'<details><summary>당시 능력치와 패시브</summary>{table(s.old_stats)}</details>', anchor='gear')
    body += panel('book', 'Lv. 60 과거 거래 검색',
                  note('방어구 교체 전 조건입니다. 방어구 가격은 엑잘 기준이며 당시 한도입니다.') +
                  f'<h3>반지</h3>{table(s.old_rings)}<h3>방어구</h3>{table(s.old_armour)}',
                  more('trade.html', '최신 검색'), 'old-trade')
    return layout('history', body, '최신 변경부터 기록합니다. 장비와 젬, 거래 조건은 당시 상태로 보관합니다.')
