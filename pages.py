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
    cards = ''.join(f'<div><span>{icon(key)}{label}</span><b>{c["evasionChance"] if key=="evasion" else format(c[key], ",")}{"%" if key=="evasion" else ""}</b></div>'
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
        {bars}<p>상한 전 85 / 91 / 92 / 92% · 장갑 해제 실측에 번개 30% 반영</p>
        {more('trade.html#estimate','장비 저항 계산기')}'''
    return panel('chart', '장갑 교체 후 · 닌자 기준', body, more('history.html#delta', '이전 수치 비교'))


def shopping():
    body = ''
    for key in c['priorities']:
        group = GROUPS[key]
        searches = list(s.searches(group))
        title = group['item']
        hint = {'jewel':'중독 강도와 투사체 피해 · 세 번째 홈', 'amulet':'민첩 22 · 지능 6 이상, 힘 21 보존 권장', 'ring':'루비 반지 교체 시 화염 51 · 냉기 17 이상'}[key]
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
    <p>장갑의 물리 공격 마나 흡수 5.8%와 주얼의 흡수량 증가 8%를 활용합니다. 진액은 카오스 명중도 흡수에 반영합니다. 중독 지속 피해는 제외됩니다.</p></article>
    </div>'''
    body += note('백일몽과 자각몽의 힘의 선택 유지. 아콘 오브 차율라는 균열 아틀라스 퀘스트를 끝내고 해금한 뒤 비교합니다. 바람의 무희에 연결한 생명력 흡수 III는 독 폭발 화살에 적용되지 않습니다.')
    return panel('star', '전직 8점 · 배정 완료', body, more('builds.html#next', '성장 순서'), 'ascendancy')


def gem_plan():
    body = note('두 젬 모두 기본 17 + 활 2 + 화살통 1 = 표시 20, 퀄리티 20%, 보조 4개입니다. 84레벨 민첩 167이면 기본 19로 바로 올릴 수 있습니다. 기존 젬을 선택해 레벨을 올리세요.')
    body += '<h3>독 폭발 화살 · 표시 20 → 22 → 23</h3>'
    body += table([
        ['기본 → 표시', '캐릭터 / 민첩', '공격 배율 · 기본 마나', '현재 4보조 추정', '고통 격화 II 추가 추정'],
        ['17 → 20', '72 / 126', '274% · 38', '13.3만', '17.3만'],
        ['18 → 21', '78 / 137', '288% · 41', '14.0만', '18.2만'],
        ['19 → 22', '84 / 147', '303% · 44', '14.7만', '19.1만'],
        ['20 → 23', '90 / 157', '318% · 48', '15.4만', '20.1만']])
    body += '''<p>현재 닌자의 독 폭발 화살 지속 피해 13.3만에 공격 배율의 비율을 곱했습니다. 마지막 열은 중독 중첩을 유지할 때 강도 1.30배를 추가한 추정치입니다. 전체 보스 DPS와 실제 게임 측정치는 별도로 봅니다. 마나는 보조와 비용 보정 전입니다.</p>
    <p>고통 격화 II는 피해 상태 이상 강도 30% 증폭, 지속시간 10% 감폭입니다. 독 하나가 끝까지 들어가면 총 피해는 1.30 × 0.90 = 1.17배입니다. 닌자 지속시간 4.4초는 약 3.96초가 됩니다. 비상태 이상 지속 피해 증폭은 중독에 중복 적용하지 않습니다.</p>
    <h3>맹독성 종양 · 같은 충전 상태에서 비교</h3>'''
    body += table([
        ['기본 → 표시', '착탄 / 폭발 배율', '최대 보너스에 필요한 중독 피해', '기본 마나'],
        ['17 → 20', '62% / 93%', '2,071', '64'],
        ['18 → 21', '65% / 97%', '2,279', '70'],
        ['19 → 22', '69% / 101%', '2,486', '75'],
        ['20 → 23', '72% / 105%', '2,694', '81']])
    body += '''<p>기본 17 → 20에서 폭발 배율은 12.9% 오르지만 최대 보너스에 필요한 중독 피해도 30.1% 늘어납니다. 가스 화살로 농포를 충분히 키우지 못하면 폭발이 늦어질 수 있습니다. 표시 22에서 23으로 올리는 폭발 배율 이득은 4.0%입니다.</p>
    <h3>다섯 번째 보조 홈과 비용</h3>'''
    body += table([
        ['순서', '지출 기준', '실전 연결'],
        ['84 · 미가공 스킬 젬 19', '개당 약 2.9카 · 두 개 5.8카', '독 폭발 화살 우선. 기존 20% 퀄리티와 보조 4홈을 유지합니다.'],
        ['4홈 보스 시험', '보유 보조젬 활용', '부하 없는 보스에서 터져 나오는 역병을 고통 격화 II로 교체합니다. 지도에 복귀할 때 원래 연결로 돌립니다.'],
        ['독 폭발 화살 5홈', '완벽한 쥬얼러 오브 약 1.18딥', '치명적인 중독 II · 격화되는 중독 · 갈래 · 터져 나오는 역병 · 고통 격화 II. 보스 전용이면 갈래 대신 신중을 시험하되 이동 페널티에 유의합니다.'],
        ['맹독성 종양 5홈', '두 홈 확장 합계 약 2.36딥', '범위 집중 · 치명적인 중독 II · 격화되는 중독 · 긴 퓨즈 II · 고통 격화 II. 종양 폭발이 주력일 때 우선순위를 올립니다.'],
        ['90 · 미가공 스킬 젬 20', '개당 약 1.5딥 · 두 개 3딥', '기본 19 대비 화살 배율 +5.0%, 종양 폭발 배율 +4.0%. 직접 주운 첫 젬은 화살부터.']])
    body += '''<p>12월 15일 정복자 일반 리그 환산값입니다. 다섯 번째 보조로 넣는 고통 격화 II는 스킬마다 하나씩 필요합니다. 5홈 자체의 피해 보너스는 없고, 기존 4홈에서 이미 고통 격화를 쓰면 같은 증폭을 한 번 더 얻지 않습니다.</p>
    <p>실제 5홈 사례인 fabfabulous는 두 스킬에 고통 격화 II를 사용하고 화살에는 신중도 사용합니다. 원죄와 원소 활을 쓰는 사례이므로 현재 물리 활에서는 기존 중독 중첩을 유지하는 조합부터 비교합니다.</p>
    <div class="jumps"><a href="https://poe2db.tw/us/Poisonburst_Arrow">화살 배율 ↗</a><a href="https://poe2db.tw/us/Toxic_Growth">종양 배율 ↗</a><a href="https://poe2db.tw/us/Swift_Affliction_II">고통 격화 II ↗</a><a href="https://poe.ninja/poe2/economy/conquerorsofwraeclast/uncut-gems">젬 시세 ↗</a><a href="https://poe.ninja/poe2/economy/conquerorsofwraeclast/currency/perfect-jewellers-orb">오브 시세 ↗</a></div>'''
    return panel('gem', '주력 젬 레벨과 다섯 번째 보조', body, more('#next','패시브 순서'), 'gem-plan')


def upgrades():
    sample = ('https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula'
              '&weaponmode=Bow+%2F+Quiver&skills=Poisonburst+Arrow&items=Rare+Bow'
              '&itembasetypes-Weapon=Chieftain+Bow&min-level=90')
    body = note('현재 장비로 파밍합니다. 독 폭발 화살 닌자 지속 피해 11.7만 → 13.3만. 전체 보스 DPS와 구분하고 비슷한 지도 5장의 보스 시간과 마나 소모를 기록하세요.')
    body += table([
        ['순서', '후보', '교체 기준'],
        ['1 · 저비용', '세 번째 에메랄드', '중독 강도 9%와 투사체 피해 10%부터 검색합니다. 장착할 주얼이 생긴 뒤 1점을 씁니다.'],
        ['2 · 지금', '주력 젬 두 개 기본 17 → 19', '84레벨에 바로 사용 가능. 약 5.8카오스로 독 폭발 화살부터 올립니다. 마나가 유지되면 맹독성 종양도 올립니다.'],
        ['3 · 지도 생존', '회피·보호막 갑옷과 혼의 춤', '피격 사망이 잦으면 목걸이보다 먼저 봅니다. 현재 회피 392·보호막 122에서 둘 다 올리고 정신력 31, 화염 19%, 냉기 5% 이상을 유지합니다. 생명력 153 손실과 실제 점유를 확인하세요.'],
        ['4 · 화력 투자', '독 폭발 화살 다섯 번째 보조 홈', '고통 격화 II를 시험한 뒤 지도에서도 갈래와 터져 나오는 역병을 함께 쓰고 싶다면 홈을 엽니다. 기본 20은 90레벨부터 비교합니다.'],
        ['5 · 장기', '물리 부족장 활 유지 또는 원소 전환', '현 활은 공격 +2와 동시 중독 +1을 보유합니다. 물리 DPS만 보고 바꾸지 마세요. 역병손가락 교체 시 생명력 133, 공속 10%, 흡수 5.8%, 번개 30% 등을 잃습니다.']])
    body += '<h3>같은 활을 쓰는 90레벨 이상 23명</h3><p>12월 15일 ' + external(sample, '차율라 · 독 폭발 화살 · 희귀 부족장 활') + ' 표본에서 희귀 목걸이·화살통은 각각 100%, 혼의 춤 87%, 아콘 78%, 고통 격화 II 연결 74%, 역병손가락 52%였습니다. 사용률로 피해 상승폭을 추정할 수는 없습니다.</p>'
    body += '<p>' + external('https://poe.ninja/poe2/builds/conquerorsofwraeclast/character/kprodric-1023/희뉴_빌드망해서다시키움', '94레벨 물리 활 사례') + '는 투사체 +2 목걸이, 상태 이상 가속과 화살통 보너스가 붙은 주얼을 사용합니다. ' + external('https://poe.ninja/poe2/builds/conquerorsofwraeclast/character/fabuuu-4369/fabfabulous','93레벨 fabfabulous') + '는 원죄와 3원소 활, 투사체 +3 목걸이, 마난 희귀 장갑을 함께 사용합니다. 원죄는 근접한 적의 카오스 저항을 0으로 고정하므로 절망의 저항 감소를 중복 계산하지 마세요.</p>'
    body += '<div class="jumps"><a href="#gem-plan">젬 레벨과 5홈 비교</a><a href="trade.html#pair">교체 조건과 검색</a><a href="farm.html">파밍 일지</a><a href="https://poe.ninja/poe2/economy/conquerorsofwraeclast/currency">화폐 시세 ↗</a></div>'
    return panel('gear', '파밍 이후 투자 순서', body, more('#next','다음 패시브'), 'upgrade')


def progression():
    steps = [
        ['시점', '할 일', '판단 기준'],
        ['84 · 107점', '안개 같은 걸음 유지', '민첩 167 · 지능 87. 이 노드를 빼면 민첩 162로 활 요구치 163이 부족합니다.'],
        ['85 · 108점', '격렬한 투약 옆 세 번째 주얼 홈', '상태 이상 확률·지속시간 소형에서 1점. 준비한 주얼이 없다면 아래 Wait 순서를 따릅니다.'],
        ['86 · 109점', '동혈수호자', '저주 효과 50% 감소와 비피해 상태 이상 효과 35% 감소.'],
        ['87~88 · 110~111점', '회피 15% → 탈출 속도', '회피 증가 합계 45%, 이동 속도 3%를 복구합니다.'],
        ['89~90 · 112~113점', '중독 피해 가속 5% 두 번', '공용 중독 강도 10% 소형에서 시작합니다. 보스에게 독이 끊기면 다음 방어 경로를 먼저 찍습니다.'],
        ['91~92 · 114~115점', '회피·보호막 12% → 일렁임', '보호막이 있을 때 이동 속도 3%, 보호막 재충전 시작 가속 10%, 최근 피격되지 않았으면 회피 20% 증가.']]
    body = note('실제 84레벨 트리와 주얼 두 개로 시작합니다. 모든 추가 점수는 공용이며 활과 절망 세트는 각 24점 그대로입니다.')
    body += '''<div class="jumps"><a href="Chayula-84-92.txt">PoB 코드 열기</a><a download href="Chayula-84-92.xml">PoB XML 다운로드</a></div>
    <p>패시브와 기존 주얼 2개 전용입니다. Tree에서 레벨을 고르고 캐릭터 레벨도 맞추세요. 장비와 젬이 필요한 피해 비교에는 닌자의 전체 캐릭터를 사용하세요.</p>''' + table(steps)
    body += '<h3>세 번째 주얼이 없으면 Wait</h3><p>85레벨 동혈수호자부터 이후 순서를 한 레벨씩 앞당깁니다. 주얼을 확보한 뒤 다음 1점으로 홈을 열면 기본 경로와 합류합니다. 기존 주얼 2개는 두 경로 모두 유지합니다.</p>'
    body += '<div class="jumps"><a href="trade.html#jewel">주얼 검색</a><a href="trade.html#amulet">목걸이 검색</a></div>'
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
                 more('builds.html#gem-plan','젬 투자 순서'), 'gems')
    return layout('index', panel('target', '84레벨 · 장갑 교체 완료', '<p>장갑 5카오스 + 마난 5카오스 · 현 세팅으로 파밍 · 다음 1점은 세 번째 주얼 홈 또는 동혈수호자</p><div class="jumps"><a href="builds.html#gem-plan">19·20젬과 5홈</a><a href="builds.html#next">84~92 패시브</a><a href="Chayula-84-92.txt">PoB 코드</a><a href="builds.html#upgrade">다음 투자</a><a href="farm.html">파밍 일지</a></div>') + dashboard + '<a class="cta" href="builds.html#next">84~92레벨 패시브 순서 · 주얼 · PoB ↗</a>' + next_points() + panel('gear', '장착 장비', body,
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
    <p>새 장비에서 얻는 저항과 잃는 저항의 차이를 입력하세요. 예를 들어 번개 30% 장갑을 빼면 −30입니다.</p>
    <div class="fields">{"".join(f'<label>{name} 변화 (%p)<input type="number" name="{key}" value="0" step="1"></label>' for key, name in RESISTS[:3])}</div>
    <div class="calc-bottom"><output aria-live="polite">{labels}</output><button type="reset">초기화</button></div>
    </form>'''
    before = ' / '.join(map(str, c['uncapped'][:3]))
    msg = f'현재 상한 전 · 화염 / 냉기 / 번개 {before}%. ' + c['resistNote']
    return panel('compare', '장비 교체 후 저항 계산', note(msg) + calc + '''
    <details><summary>닌자와 실측값 차이</summary>
    <p>장갑을 제외한 장비와 패시브, 지역 페널티로 계산하면 70 / 76 / 47%입니다. 1막 베이라의 냉기, 2막 가루칸의 자매들의 번개, 3막 검은턱의 화염이 각 10%p, 4막 타투가 각 5%p라면 실측값과 일치합니다.</p></details>''', anchor='estimate')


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
    body = note('장갑과 투구는 구매 완료. 파밍 중에는 주얼부터 비교하세요. 가격순으로 연결했습니다.')
    body += table([
        ['부위', '교체 시 최소 조건', '목표'],
        ['세 번째 주얼', '에메랄드 · 중독 강도', '투사체 피해와 가속. 장착 전에는 홈을 열지 않습니다.'],
        ['목걸이', '민첩 22 · 지능 6, 힘 21 보존 권장', '장착 해제 시 힘 17 · 민첩 141 · 지능 76. 활 요구 민첩 163과 고사시키는 존재 요구 지능 82를 확보한 뒤 투사체 레벨을 올립니다.'],
        ['루비 반지', '화염 51% · 냉기 17%', '생명력과 물리 추가를 확보하고 절망 시전 속도와 희귀도 손실을 비교합니다.'],
        ['토파즈 반지', '번개 21% · 민첩 6', '현 민첩 10을 유지하는 편이 편합니다. 두 부위를 동시에 바꾸면 최소치를 다시 계산하세요.']])
    return panel('gear', '한 부위씩 바꿀 때의 조건', body, anchor='pair')


def trade():
    body = '''<div class="jumps"><a href="#jewel">주얼</a><a href="#amulet">목걸이</a><a href="#ring">반지</a><a href="#estimate">저항 계산</a><a href="#archive">구매 완료 · 보류</a></div>'''
    active = c['priorities']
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
    body = upgrades() + gem_plan() + progression()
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
    now = [f'{c[k]:,}' for k in ('life', 'es')] + [f'{c["evasion"]:,}']
    now += [' / '.join(str(min(c['chaosCap'] if i == 3 else c['cap'], n)) for i, n in enumerate(c['uncapped'])) + '%',
            f"{c['str']} / {c['dex']} / {c['int']}", f"{c['mana']} / {c['spirit']}"]
    body += panel('compare', '덫에서 독활까지', table([['항목', 'Lv. 60', 'Lv. 61', f"Lv. {c['level']} · 장갑 교체 후"],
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
