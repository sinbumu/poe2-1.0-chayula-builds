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
    if group['icon'] in ('boots', 'bow', 'gloves', 'gem', 'quiver', 'gear'):
        return f'<span class="gear-mark" aria-hidden="true">{icon(group["icon"])}</span>'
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
          <span>{icon("star")}전직 {c["ascendancy"]}/{c["available"]}점 배정</span>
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
    secondary = [('mana', '마나'), ('spirit', '정신력 표시'), ('str', '힘'), ('dex', '민첩'), ('int', '지능')]
    cards = ''.join(f'<div><span>{icon(key)}{label}</span><b>{c[key]:,}</b></div>'
                    for key, label in primary)
    attr = ''.join(f'<span>{label} <b>{c[key]}</b></span>' for key, label in secondary)
    bars = ''
    for (key, label), raw in zip(RESISTS, c['uncapped'], strict=True):
        cap = c['chaosCap'] if key == 'chaos' else c['cap']
        value = min(raw, cap)
        width = max(0, value / cap * 100)
        bars += f'''<div class="res {key}"><span>{icon(key)}{label}</span>
          <div class="track"><i style="width:{width:.2f}%"></i></div><b>{value}%</b></div>'''
    body = f'''<div class="primary">{cards}</div><div class="attr">{attr}</div>
        <div class="res-title"><h3>저항</h3><small>원소 {c["cap"]}% · 카오스 {c["chaosCap"]}%</small></div>
        {bars}<p>냉기 실측 75% · 닌자 {c["ninjaCold"]}% + 베이라 10%p + 4막 타투 5%p</p>
        {more('trade.html#estimate','냉기 계산 근거와 교체 계산기')}'''
    return panel('chart', '골렘 화살 장착 후 능력치', body, more('history.html#delta', '이전 수치 비교'))


def shopping():
    body = ''
    for key in c['priorities']:
        group = GROUPS[key]
        searches = list(s.searches(group))
        title = group['item']
        hint = ('현재 생명력 159 · 물리 평균 8 · 냉기 18% · 번개 33%' if key == 'gloves'
                else '현재 보호막 136 · 생명력 102 · 지능 11 · 번개 룬 18%')
        links = ''
        for label, url, detail in searches[:3]:
            links += f'''<a href="{e(url)}" target="_blank" rel="noopener noreferrer">
                <span><strong>{e(label)}</strong> {e(detail)}</span>{icon("out")}</a>'''
        body += f'''<div class="quick {key}">
            <div class="head"><h3>{icon(group['icon'])} {title}</h3>
            {more('trade.html#'+key, f'전체 {len(searches)}개')}</div>
            <p>{hint}</p>{links}</div>'''
    body += '<div class="jumps"><a href="trade.html#estimate">저항 계산</a><a href="trade.html#archive">구매 완료 · 보류 항목</a></div>'
    return panel('gem', '거래소 바로가기', body, more('trade.html', '전체 검색'), anchor='shop', style='shopping')


def next_points():
    body = '''<div class="pathway">
    <article><small>05 — 06　생존</small><h3>카오스 저항 → 차율라의 선물</h3>
    <p>장화 34% + 일반 패시브 5% + 전직 소형 7% = 46%. 두 배 적용 후 92%로 상한 85%를 채웠습니다. 물리 피해의 20%를 카오스로 받습니다.</p></article>
    <article><small>07 — 08　회복</small><h3>흡수 → 악몽의 진액</h3>
    <p>새 활의 명중 시 생명력 5 회복은 흡수와 별개입니다. 독 폭발 화살의 닌자 PoB 흡수량은 생명력·마나 모두 0입니다. 진액은 기존 흡수에 카오스 명중 피해도 반영합니다.</p></article>
    </div>'''
    body += note('백일몽과 자각몽의 힘의 선택 유지. 아콘 오브 차율라는 균열 아틀라스 퀘스트를 끝내고 해금한 뒤 비교합니다. 바람의 무희에 연결한 생명력 흡수 III는 독 폭발 화살에 적용되지 않습니다.')
    return panel('star', '전직 8점 · 배정 완료', body, more('builds.html#next', '성장 순서'), 'ascendancy')


def upgrades():
    sample = ('https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula'
              '&weaponmode=Bow+%2F+Quiver&skills=Poisonburst+Arrow&items=Rare+Bow'
              '&itembasetypes-Weapon=Chieftain+Bow&min-level=85')
    body = note('골렘 화살 장착 완료. 현 투구를 유지하고 물리 추가와 마나 흡수가 붙은 희귀 장갑부터 비교합니다.')
    body += table([
        ['부위', '선택', '이유'],
        ['장갑', '희귀 · 물리 평균 15와 마나 흡수 6%부터', '현재 물리 평균은 8입니다. 생명력 90이면 69 손실, 없으면 159 손실입니다. 가격이 비슷하면 생명력을 챙기세요.'],
        ['투구', '공속 장갑과 함께 비교', '기존 보호막 136과 생명력 102, 지능 11을 기준으로 봅니다. 투구가 냉기 저항을 맡으면 장갑에 공속을 붙일 수 있습니다.'],
        ['역병손가락 · 원죄', '보류', '골렘 화살에 화염 17~27이 추가됐습니다. 역병손가락을 쓰면 희귀 장갑의 흡수와 저항을 다른 부위에서 구해야 합니다.'],
        ['목걸이', '민첩 26 유지', '안개 같은 걸음을 유지하고 활 세트에서 민첩 163 이상인지 확인합니다.']])
    body += '<div class="jumps"><a href="trade.html#pair">장갑과 투구 조합표</a><a href="trade.html#rune">룬 검색</a></div>'
    body += '<h3>같은 활을 쓰는 빌더</h3><p>12월 14일 ' + external(sample, '85레벨 이상 차율라 독 폭발 화살 · 희귀 부족장 활 44명') + ' 중 역병손가락 24명(55%), 희귀 장갑 43%, 원죄 23%였습니다. 희귀 화살통과 희귀 목걸이는 각각 100%였습니다. ' + external(sample.replace('Rare+Bow', 'Rare+Bow%2CPlaguefinger'), '역병손가락 착용자 24명') + '의 무기 옵션에는 번개 피해 추가가 54%로 표시됐습니다. 사용률은 교체 시 피해 증가율을 뜻하지 않습니다.</p>'
    body += '<div class="jumps">' + ''.join(external('https://poe2db.tw/kr/'+slug,name+' ↗') for slug,name in [('Plaguefinger','역병손가락'),('Original_Sin','원죄'),('Sap_of_Nightmares','악몽의 진액')]) + '</div>'
    return panel('gear', '고유와 희귀 장비 비교', body, more('#next','다음 패시브'), 'upgrade')


def progression():
    steps = [
        ['시점', '할 일', '판단 기준'],
        ['84 · 107점', '안개 같은 걸음 선배정', '열린 사고의 마음가짐 확보 후 탈출 속도 쪽 2점을 회수해 민첩과 지능을 보완했습니다.'],
        ['85~86 · 108~109점', '탈출 속도 쪽 2점 복구', '안개 같은 걸음은 유지합니다. 86레벨부터 기존 PoB 경로와 대조하세요.'],
        ['87 · 110점', '동혈수호자', '저주 효과 50% 감소, 비피해 상태 이상 효과 35% 감소. 선행 두 노드는 이미 배정했습니다.'],
        ['88~89 · 111~112점', '중독 피해 가속 5% 두 번', '축적되는 독소 방향으로 공용 중독 강도 10% 소형에서 출발합니다. 독이 빨리 끝나니 보스전 중첩 유지 여부를 확인하세요.'],
        ['90 · 113점', '격렬한 투약 옆 소형 → 세 번째 홈', '상태 이상 확률·지속시간 소형에서 1점. 세 번째 주얼이 없으면 보류합니다.'],
        ['주력 젬', '독 폭발 화살·맹독성 종양 20 / 20%', '기본 17 + 활 2 + 화살통 1. 닌자에서 두 스킬 모두 20레벨을 확인했습니다.'],
    ]
    body = note('화살통 교체로 84~85레벨 순서가 바뀌었습니다. 이 구간은 아래 표를 우선하세요.')
    body += '''<div class="jumps"><a href="Chayula-80-90.txt">PoB 코드 열기</a><a download href="Chayula-80-90.xml">PoB XML 다운로드</a></div>
    <p>패시브 전용 파일입니다. Tree에서 현재 상태와 단계별 경로를 선택하세요. No jewels는 주얼 없이 진행하는 경로입니다.</p>''' + table(steps)
    body += '<h3>에메랄드 2개 장착 완료</h3><p>연 날리기와 중첩되는 독소 옆에 각각 1카오스 주얼을 장착했습니다. 중독 강도 21%와 투사체 피해 23% 증가를 확보했습니다. 다음 홈은 90레벨에 피해 상태 이상 가속까지 붙은 주얼을 구한 뒤 엽니다.</p>'
    body += '<div class="jumps"><a href="trade.html#helmet">희귀 투구 검색</a><a href="trade.html#gloves">희귀 장갑 검색</a></div>'
    body += '<h3>보스전과 마나 관리</h3><p>Ⅱ 절망 → 저주 아이콘 확인 → Ⅰ 가스 화살 → 구름에 맹독성 종양 1~2회 → 독 폭발 화살 순으로 운용합니다. 집중된 저주 때문에 자주 빗나가면 범위 확대 II를 시험하세요.</p>'
    body += '<p>현재는 악몽의 진액을 사용합니다. 균열 아틀라스 퀘스트 완료 후 아콘이 열리면 마나 유지에 문제가 없을 때만 흡수 쪽 두 점을 바꿔 보스 시간을 비교하세요.</p>'
    body += '<p>추천 키　좌클릭 독 폭발 · 우클릭 절망 · Q 가스 · E 종양 · 휠 덩굴 · R 예비. 독성 운반자를 켜면 방출은 F에 둡니다.</p>'
    sources = [('Acolyte_of_Chayula','전직'),('Sap_of_Nightmares','악몽의 진액'),('Despair','절망'),('Escape_Velocity','탈출 속도'),('Fast_Acting_Toxins','작용이 빠른 독소'),('Chieftain_Bow','부족장 활')]
    body += '<div class="jumps">' + ''.join(external('https://poe2db.tw/kr/'+slug, title+' ↗') for slug,title in sources) + '</div>'
    return panel('target', '독활 성장 순서', body, more('index.html#ascendancy','전직 8점'), 'next')


def home():
    dashboard = f'<div class="grid">{vitals()}{shopping()}</div>'
    gear = table([['부위', '장착 옵션', '다음 판단'], *c['equipment']])
    body = f'''<p>{e(c["plan"])}</p>{note(c["tip"])}{gear}'''
    gems = panel('gem', '장착 젬과 운용', table([['스킬', '기록 당시 연결', '사용법'], *c['gems']]),
                 more('builds.html#next','보스 운용'), 'gems')
    return layout('index', panel('target', '84레벨 · 마나 흡수 장갑과 투구', '<p>화살통 교체 완료 · 안개 같은 걸음 확보 · 다음 2점은 탈출 속도 쪽 복구</p><div class="jumps"><a href="trade.html#pair">저항 조합표</a><a href="trade.html#gloves">장갑 9종</a><a href="trade.html#helmet">투구 3종</a><a href="trade.html#rune">룬 3종</a><a href="builds.html#upgrade">고유 vs 희귀 비교</a></div>') + dashboard + '<a class="cta" href="builds.html#next">84~90레벨 패시브 순서 · 주얼 · PoB ↗</a>' + next_points() + panel('gear', '장착 장비', body,
                  more('trade.html','교체 검색'), 'equipment') + gems)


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
    <label>게임 내 냉기 저항 (상한 전, %)<input id="cold-base" type="number" value="{c['uncapped'][1]}" step="1"></label>
    <div class="fields">{"".join(f'<label>{name} 변화 (%p)<input type="number" name="{key}" value="0" step="1"></label>' for key, name in RESISTS[:3])}</div>
    <div class="calc-bottom"><output aria-live="polite">{labels}</output><button type="reset">초기화</button></div>
    </form>'''
    before = ' / '.join(map(str, c['uncapped'][:3]))
    msg = f'상한 적용 전 화염 / 냉기 / 번개는 {before}%로 추정합니다. ' + c['resistNote']
    return panel('compare', '교체 후 저항 계산', note(msg) + f"""<p>장갑 룬 18 + 장화 14 + 반지 33 + 허리띠 29 + 갑옷 21 = 115%. 텅 빈 자의 첫 번째 원칙 +5%와 닌자 계산의 −60%를 적용하면 60%입니다. 게임에서는 1막 베이라 +10%p, 4막 타투 +5%p가 추가되어 정확히 75%입니다.</p>""" + calc + f'''
    <details open><summary>현재 기준으로 한 부위씩 해제 · 화염 / 냉기 / 번개</summary>
    {table([['부위', '교체 전 제거 시', '새 장비에 필요한 최소 저항'],
            ['장화', '91 / 61 / 55', '냉기 14% · 번개 20%'],
            ['루비 반지', '30 / 42 / 80', '화염 45% · 냉기 33%'],
            ['장갑과 투구', '70 / 57 / 8', '화염 5% · 냉기 18% · 번개 67%'],
            ['장갑', '91 / 57 / 47', '냉기 18% · 번개 28%']])}</details>''', anchor='estimate')


def bow_craft():
    rows = [
        ['12월 14일 매물', '비용 · 물리 DPS', '확인할 옵션'],
        ['Mind Barrage · 희귀', '4딥 + 마감 · 약 359', '물리 174%, 20~31 추가, 마나 흡수 8.39%. 접두어 3개, 접미어 2개. 아래 제작 예시입니다.'],
        ['Bramble Stinger', '7딥 · 366.42', '피해 상태 이상 강도 33%, 화살 +1, 공속 16%. 활에서 생명력·마나 흡수가 모두 사라집니다.'],
        ['Cruel … of Acclaim · 마법', '9딥 + 마감 · 약 368~418', '물리 147%, 공속 17%. 상위 마모의 에센스 중간값 기준 약 393입니다.'],
        ['Damnation Twine', '14딥 · 361.67', '평균 물리 314.5, 화살통 보너스 35% 증가, 마나 흡수 6.54%. 생명력은 처치 시 회복입니다.'],
        ['야수의 노래', '100딥 · 421.6', '평균 물리 310, 공속 18%, 생명력 흡수 9.53%. 마나 흡수 없음. 반려수 조건부 피해 제외.'],
    ]
    body = note('현재 3딥 부족장 활은 평균 물리 약 276, 초당 약 1.31회입니다. 공격 스킬 +2를 포함해 비교하세요. 아래는 구매 전 조사한 제작 예시입니다. 표는 정복자 리그 즉시 구입 호가입니다.') + table(rows)
    body += '''<h3>① 희귀 반제품 마감 · 추천</h3>
    <p>물리 증가와 물리 추가가 모두 붙은 활을 삽니다. Alt로 접두어 3개, 접미어 2개와 훼손 속성이 없는지 확인합니다. 물리 증가와 정확도가 함께 붙은 복합 옵션도 접두어 한 칸입니다.</p>
    <p>대장장이의 숫돌로 퀄리티 20% → 숙련공의 오브로 빈 홈 총 2개 확보 → 상위 철 룬 2개. 이 단계에서 멈춰도 됩니다. Mind Barrage 기준 예상 물리 피해 216~409입니다.</p>
    <p>접미어만 한 칸 비었다면 보존된 턱뼈로 훼손 후 심연의 샘에서 공개합니다. 공격 속도 12~18%와 반려수 공속이 함께 붙는 옵션을 노립니다. 플레이어 공속만 계산합니다. 4딥 예시에서 이 옵션이 뜨면 약 403~424 물리 DPS, 턱뼈까지 총 약 4.43딥입니다. 실패 시 비싼 재시도는 보류하세요.</p>
    <h3>② 마법 활 · 물리 증가와 공격 속도 확보</h3>
    <p>접두어가 순수 물리 증가이고 접미어가 공속인 마법 활에 상위 마모의 에센스 1개를 사용합니다. 희귀로 바뀌며 물리 16~24에서 28~42까지 추가됩니다. 수치가 낮아도 같은 에센스를 다시 쓸 수 없습니다. 위와 같이 마감합니다. 완벽한 마모는 효과가 다르고 기본 제작 속성 한도는 1개입니다.</p>
    <h3>③ 일반 활 · 소액 시험</h3>
    <p>일반 베이스 최저 1카오스. 아이템 레벨 75 이상에서 물리 증가 155~169%, 82 이상에서 170~179%가 가능합니다. 완벽한 진화의 오브로 마법으로 만든 뒤 물리 증가가 좋으면 완벽한 확장의 오브로 접미어를 시도합니다. 공속이 먼저 붙었다면 물리 증가를 노립니다. 원하는 옵션이 나오지 않은 활에 같은 오브를 반복 사용할 수 없습니다. 1카오스 베이스에 두 오브를 모두 쓰면 약 0.23딥입니다. 5개만 시험하고 결과가 나쁘면 중단을 권합니다.</p>
    <h3>제작 비용과 물리 DPS 계산</h3>
    <p>기본값은 4딥 반제품입니다. 룬을 제외한 물리 증가와 추가 피해를 입력하세요. 퀄리티 20%, 상위 철 룬 2개 적용을 가정합니다. 물리 DPS는 게임 반올림과 소폭 다를 수 있으며 중독 DPS는 별도입니다.</p>
    <form id="bow-calc" hidden><div class="fields">'''
    for key, label, val in [('price','베이스 가격 (딥)',4), ('finish','추가 비용 (딥)',0.3944), ('target','비교 매물 (딥)',100),
                            ('phys','물리 증가 (%)',174), ('low','추가 물리 최솟값',20), ('high','추가 물리 최댓값',31), ('speed','공격 속도 증가 (%)',0)]:
        body += f'<label>{label}<input type="number" name="{key}" value="{val}" min="0" step="any" required></label>'
    body += '''</div><div class="calc-bottom"><output aria-live="polite"></output><button type="reset">초기화</button></div></form>
    <p>숫돌 20개, 숙련공의 오브 2개, 상위 철 룬 2개로 마감비를 넉넉히 잡았습니다. 보존된 턱뼈는 약 0.032딥, 상위 마모는 약 0.029딥 별도입니다. 보유 재료와 기존 홈만큼 비용을 줄이세요.</p>'''
    league = 'https://poe.ninja/poe2/economy/conquerorsofwraeclast/'
    body += '<div class="jumps">' + ''.join(external(url, title) for url,title in [
        ('https://pathofmuffins.com/items/chieftain-bow','부족장 활 등급'),
        ('https://poe2db.tw/kr/Greater_Essence_of_Abrasion','상위 마모'),
        ('https://poe2db.tw/kr/Preserved_Jawbone','보존된 턱뼈'),
        (league+'currency','화폐'), (league+'essences','에센스'), (league+'runes','룬')]) + '</div>'
    return panel('gear', '부족장 활 제작과 매물 비교', body, more('#bow','거래 검색'), 'craft')


def combinations():
    body = note('우선 A로 검색하세요. B는 장갑과 투구, 룬을 합친 가격이 비슷하거나 공속과 보호막을 함께 올릴 때 추천합니다.')
    body += '<p>두 부위를 빼면 화염 70% · 냉기 57% · 번개 8%입니다. 장갑에는 모두 마난 룬을 씁니다. 표의 저항은 룬을 더한 뒤 상한 적용 전 수치입니다.</p>'
    body += table([
        ['조합', '장갑 자체 저항', '투구와 룬', '화염 / 냉기 / 번개'],
        ['A · 유지', '냉기 18 · 번개 28', '현재 투구와 번개 18 룬 유지', '91 / 75 / 75'],
        ['A2 · 룬 교체', '냉기 18 · 번개 24', '현재 투구에 완벽한 폭풍 룬 22', '91 / 75 / 75'],
        ['B · 두 부위 교체', '번개 30 · 공속 선택', '냉기 18 · 번개 37 + 상위 사막 룬 18', '88 / 75 / 75'],
        ['C · 예시형', '화염 5 이상', '냉기 18 · 번개 45 + 완벽한 폭풍 룬 22', '75 / 75 / 75 이상']])
    body += '''<p>기존 투구에 냉기 18 룬을 넣으면 장갑에 번개 46%가 필요합니다. 일반 단일 접미 최대 45%로는 1%p 부족합니다. A2는 장갑값 차이가 룬값보다 클 때만 선택하세요.</p>
    <p>새 투구는 지능 옵션 없이 보호막 200 이상, 생명력 100 이상부터 봅니다. 장갑과 투구 모두 요구 지능 87 이하로 검색합니다.</p>
    <p>활 세트 지능 98 − 투구 11 = 87. <a href="https://poe2db.tw/us/Withering_Presence">고사시키는 존재</a>는 기본 12 + 카오스 숙련 1로 지능 82가 필요합니다. 기본 13으로 올리면 지능 92가 필요해 5 부족합니다. 지팡이 세트는 전용 지능 노드 11개로 55를 더해 지팡이 없이 142, 착용 후 168로 계산됩니다. <a href="https://poe2db.tw/us/Despair">절망</a> 기본 17의 요구 지능은 126입니다.</p>
    <p> 거래소 표시 저항에 기존 룬이 포함돼 있다면 교체할 룬 수치를 먼저 뺍니다.</p>
    <h3>Corruption Hold에서 가져올 옵션</h3>
    <p>물리 15~25와 마나 흡수 7.24%는 좋은 목표입니다. 예시 그대로 장갑만 바꾸면 냉기 57%, 번개 47%입니다. 카오스는 이미 상한이므로 C보다 A나 B가 맞습니다. A는 마나 흡수·냉기·번개가 접미 3칸을 차지합니다.</p>
    <p>악몽의 진액은 흡수에 카오스 명중 피해도 반영합니다. 중독 지속 피해는 제외됩니다. 주얼의 흡수량 8% 증가는 흡수 수단이 있어야 작동합니다. 6%부터 검색하고 보스전에서 플라스크 사용 횟수를 비교하세요.</p>
    <p>매춘부 마난의 잔혹의 룬은 피해 상태 이상 강도 20% 증가입니다. 최종 피해가 20% 오르는 것은 아닙니다. 현재 결속 효과가 없어 지속시간 15%는 제외합니다. 교체한 룬은 회수할 수 없습니다.</p>
    <p>12월 15일 닌자 환산 기준 마난 약 10엑잘 · 완벽한 폭풍 약 100엑잘 · 상위 사막 약 1.6엑잘. 장비 호가는 미확인입니다.</p>
    <div class="jumps"><a href="https://pathofmuffins.com/items/furtive-wraps">장갑 옵션표 ↗</a><a href="https://poe2db.tw/kr/Courtesan_Mannans_Rune_of_Cruelty">마난 룬 ↗</a><a href="https://poe.ninja/poe2/economy/conquerorsofwraeclast/runes">룬 시세 ↗</a></div>'''
    return panel('gear', '장갑과 투구 조합표', body, anchor='pair')


def trade():
    body = '''<div class="jumps"><a href="#gloves">희귀 장갑</a><a href="#helmet">희귀 투구</a><a href="#rune">룬</a><a href="#estimate">저항 계산</a><a href="#archive">구매 완료 · 보류</a></div>'''
    active = [*c['priorities'], 'rune']
    body += combinations() + ''.join(trade_panel(GROUPS[k]) for k in active)
    body += estimator()
    body += '<details id="archive"><summary>구매 완료 · 보류 항목과 활 제작 기록</summary>'
    body += ''.join(trade_panel(g) for g in s.trades if g['id'] not in active)
    body += bow_craft() + '</details>'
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
    body = upgrades() + progression()
    body += panel('book', '시즌 초 세 빌드', note('2026년 12월 13일 초기 조사입니다. 능력치와 시세는 당시 기준입니다.') +
                  f'<p>{inline(s.builds.splitlines()[2])}</p>' + table(s.comparisons) + options)
    return layout('builds', body, '현재 독활의 다음 투자와 시즌 초 빌드 비교를 함께 봅니다.')


def history():
    timeline = ''
    for date, stage, change, reason in reversed(s.changes[1:]):
        when = '2026.12.13' if date == '12/13' else date
        timeline += f'''<li><small>{e(when)} KST</small><div><h3>{e(stage)}</h3>
            <p>{e(change)}</p><p>{e(reason)}</p></div></li>'''
    body = panel('date', '시즌 변경 내역', f'<ol class="timeline">{timeline}</ol>')
    now = [f'{c[k]:,}' for k in ('life', 'es', 'evasion')]
    now += [' / '.join(str(min(c['chaosCap'] if i == 3 else c['cap'], n)) for i, n in enumerate(c['uncapped'])) + '%',
            f"{c['str']} / {c['dex']} / {c['int']}", f"{c['mana']} / {c['spirit']}"]
    body += panel('compare', '덫에서 독활까지', table([['항목', 'Lv. 60', 'Lv. 61', f"Lv. {c['level']}"],
                  *[row + [value] for row, value in zip(s.stats[1:], now, strict=True)]]), anchor='delta')
    body += panel('book', 'Lv. 61 당시 교체 예상치', '<details><summary>과거 방어구 조합</summary>' + table(s.forecasts) + '</details>')
    body += panel('gear', 'Lv. 60 장비와 젬',
                  note('교체 전 최초 기록입니다. 당시 PoB에는 주 무기와 일부 젬이 누락되어 닌자 화면으로 보완했습니다.') +
                  f'<h3>젬 연결</h3>{table(s.old_gems)}<h3>장착 장비</h3>{table(s.old_items)}' +
                  f'<details><summary>당시 능력치와 패시브</summary>{table(s.old_stats)}</details>', anchor='gear')
    body += panel('book', 'Lv. 60 과거 거래 검색',
                  note('방어구 교체 전 조건입니다. 방어구 가격은 엑잘 기준이며 당시 한도입니다.') +
                  f'<h3>반지</h3>{table(s.old_rings)}<h3>방어구</h3>{table(s.old_armour)}',
                  more('trade.html', '최신 검색'), 'old-trade')
    return layout('history', body, '최신 변경부터 기록합니다. 장비와 젬, 거래 조건은 당시 상태로 보관합니다.')
