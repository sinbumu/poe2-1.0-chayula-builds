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
        {bars}<p>상한 전 추정 83 / 91 / 92 / 92% · 반지와 장갑 반영</p>
        {more('trade.html#estimate','장비 저항 계산기')}'''
    return panel('chart', '목걸이·반지 교체 후 · 닌자 기준', body, more('history.html#delta', '이전 수치 비교'))


def shopping():
    body = ''
    for key in c['priorities']:
        group = GROUPS[key]
        searches = list(s.searches(group))
        title = group['item']
        hint = '갑옷만 교체 · 화염 21% · 냉기 5% · 정신력 31 이상 우선'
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
    body = note('완료 · 독 폭발 화살과 맹독성 종양은 기본 19 + 활 2 + 화살통 1 + 목걸이 2 = 표시 24. 둘 다 퀄리티 20%와 고통 격화 II 포함 5홈입니다.')
    body += table([
        ['90레벨 목표', '현재 19 → 기본 20', '같은 조건에서의 변화'],
        ['독 폭발 화살', '공격 배율 334 → 350% · 기본 마나 52 → 55', '약 +4.8%. 현재 닌자 지속 피해 24.1만을 단순 환산하면 약 25.3만입니다.'],
        ['맹독성 종양', '폭발 배율 109 → 114% · 기본 마나 87 → 93', '약 +4.6%. 최대 보너스에 필요한 중독 피해는 2,901 → 3,108로 늘어납니다.']])
    body += '''<p>기본 20은 캐릭터 90레벨과 민첩 157이 필요합니다. 민첩 163으로 충족합니다. 첫 미가공 젬은 기존 독 폭발 화살에, 다음 젬은 종양에 사용합니다. 표의 마나는 보조 적용 전이며 피해는 보스 전체 DPS와 다릅니다.</p>
    <p>지도에서는 갈래와 터져 나오는 역병 유지. 부하 없는 보스는 터져 나오는 역병 대신 신중을 시험합니다. 공격 중 이동이 느려져 피격이 늘면 원래 연결로 복귀하세요.</p>
    <div class="jumps"><a href="https://poe2db.tw/us/Poisonburst_Arrow">화살 배율 ↗</a><a href="https://poe2db.tw/us/Toxic_Growth">종양 배율 ↗</a><a href="https://poe.ninja/poe2/economy/conquerorsofwraeclast/uncut-gems/uncut-skill-gem-level-20">20레벨 시세 ↗</a></div>'''
    return panel('gem', '기본 20레벨 젬 · 표시 24 → 25', body, more('#next','패시브 순서'), 'gem-plan')


def upgrades():
    sample = ('https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula'
              '&weaponmode=Bow+%2F+Quiver&skills=Poisonburst+Arrow&items=Rare+Bow'
              '&itembasetypes-Weapon=Chieftain+Bow&min-level=90')
    body = note('88레벨 · 닌자 독 폭발 화살 지속 피해 13.3만 → 24.1만. 중량 탄약으로 피해를 올리고 혼의 춤과 갑옷으로 연속 피격에 대비합니다.')
    body += '''<div class="jumps"><a href="#defence">방어 비교</a><a href="trade.html#chest">갑옷 검색</a><a href="#gem-plan">20레벨 젬</a><a href="#next">패시브와 PoB</a></div>'''
    body += table([
        ['순서', '할 일', '판단 기준'],
        ['1 · 생존', '바람의 무희 유지 · 혼의 춤 시험', '게임에서 정신력 30을 확보합니다. 부족하면 독성 운반자가 활성 중일 때 먼저 끄고, 필요하면 고사시키는 존재와 교대로 비교합니다. 닌자의 31은 게임 내 여유분으로 단정하지 않습니다.'],
        ['2 · 방어', '고회피 갑옷과 혼합 갑옷 비교', '현재 생명력 153과 정신력 31을 고려합니다. 저항과 생명력을 지키는 혼합 갑옷도 좋은 후보입니다. 무기 전환 후에도 갑옷과 정신력 스킬이 유지돼야 합니다.'],
        ['지금 · 공격', '중량 탄약 부여', '약 0.14딥으로 현재 활 중독 DPS +10.6%. 전도성 균열로 교체해도 유지합니다.'],
        ['3 · 90레벨', '독 폭발 화살 → 맹독성 종양', '기본 20레벨 젬을 순서대로 사용합니다. 주력 5홈은 이미 완료했습니다.'],
        ['4 · 장기', '균열 퀘스트와 아콘 · 활 비교', '아콘 해금 후 악몽의 진액을 뺐을 때 보스전 마나와 처치 시간을 비교하세요. 장갑의 물리 흡수는 전도성 균열의 카오스 피해를 직접 흡수하지 못합니다.']])
    body += more('#rift', '성유별 비용과 전도성 균열 비교')
    body += '''<h3>갑옷 이후에는 사망 원인과 보스 시간을 기준으로</h3>
    <p>비슷한 등급과 옵션의 지도 5장에서 보스 처치 시간, 마나 플라스크 사용 횟수, 사망 직전 보호막을 기록하세요. 한 번에 한 부위만 바꿔 비교합니다.</p>
    <p>한 번에 쓰러진다면 기만의 가면을 찍은 뒤 보호막 350 이상 투구를 비교하세요. 260 → 350이면 기초 보호막과 회피가 각각 90 늘어납니다. 현재 생명력 156과 저항, 지능 요구치까지 넣어 생명력과 보호막 합이 줄면 보류합니다.</p>
    <p>생존이 충분하면 토파즈 반지의 물리 추가 6~12를 15~23 이상으로 올리는 매물을 비교하세요. 평균 물리 추가가 10 늘어납니다. 현재 민첩 10과 번개 38%, 생명력 91을 보존하는 조건부터 봅니다. 활은 이보다 투자 대비 보스 시간 단축이 클 때 교체합니다.</p>'''
    body += '<h3 id="defence">갑옷과 투구에서 얻는 방어</h3>'
    body += '''<p>이미 찍은 <a href="https://poe2db.tw/kr/Spectral_Ward">영체 수호</a>는 갑옷 자체 회피 12당 최대 보호막 1을 더합니다. 목걸이 회피 43%는 전체 회피 증가에 합산되며, 영체 수호 계산에 쓰는 갑옷 수치는 바꾸지 않습니다. <a href="https://poe2db.tw/kr/Subterfuge_Mask">기만의 가면</a>은 현재 투구의 보호막 260으로 기초 회피 260을 더합니다.</p>'''
    body += table([
        ['갑옷 예시', '기초 보호막 기여 근사치', '비교'],
        ['현재 회피 392 · 보호막 122', '122 + 392 ÷ 12 ≈ 155', '생명력 153 · 정신력 31도 제공'],
        ['순수 회피 1,500', '125', '보호막 약 30 손실. 생명력과 가격이 좋을 때 고려'],
        ['순수 회피 1,860', '155', '현재 보호막 기여와 비슷한 선'],
        ['순수 회피 2,160', '180', '기초 보호막 약 25 증가. 생명력 손실 별도 확인'],
        ['회피 1,000 · 보호막 150', '약 233', '기초 보호막 약 79 증가. 회피와 재생량은 순수 회피형보다 낮음']])
    body += '''<p><a href="https://poe2db.tw/kr/Ghost_Dance">혼의 춤</a>은 피격으로 유령 연막을 최근 잃으면 회피의 2%만큼 매초 보호막을 재생합니다. 현재 닌자 회피 2,168이면 초당 약 43, 전투 중 회피 8,000이면 160입니다. 연막은 최대 3개입니다. <a href="https://poe2db.tw/kr/Cooldown_Recovery_II">재사용 대기시간 회복 II</a>를 연결해 연막 수급을 보완하세요. 한 방에 사망하는 상황에서는 최대 생명력과 보호막을 우선합니다.</p>'''
    body += '<h3>12월 15일 · ' + external(sample, '90레벨 이상 희귀 부족장 활 차율라 23명') + '</h3>'
    body += '<p>순수 회피 갑옷 19명(중앙값 1,898), 혼합 방어 갑옷 4명. 미끄러진 타격 조끼 12명, 목걸이 회피 증가 12명, 영체 수호 21명, 기만의 가면 15명입니다. 혼의 춤 21명 중 20명이 재사용 대기시간 회복 II를 연결했습니다. 14명은 목걸이에 정신력이 있어 현재 세팅과 점유 조건이 다릅니다.</p>'
    body += '<p>' + external('https://poe.ninja/poe2/builds/conquerorsofwraeclast/character/kprodric-1023/희뉴_빌드망해서다시키움','94레벨 사례') + '는 갑옷 회피 2,165 · 투구 보호막 434 · 목걸이 회피 46%와 투사체 +2입니다. ' + external('https://poe.ninja/poe2/builds/conquerorsofwraeclast/character/하드코어-0962/앗지리의포치티','94레벨 정신력 사례') + '는 갑옷 회피 2,271 · 정신력 57에 목걸이 정신력 46을 더했습니다. 두 사례의 총회피는 다른 패시브와 버프까지 반영된 수치입니다.</p>'
    return panel('gear', '다음 투자 순서', body, more('trade.html#pair','갑옷 비교 계산기'), 'upgrade')


def rift_plan():
    body = note('12월 15일 · 88레벨. 현재 목걸이에 중량 탄약부터 부여하고, 전도성 균열은 번개 최대치 460 이상과 홈 2개를 기준으로 비교합니다.')
    body += table([
        ['목걸이 성유', '재료 합계', '현재 활 중독 DPS', '효과 및 재료'],
        ['중량 탄약', '0.143딥', '24.73만 · +10.6%', '희석된 액체 죄책감 1개와 희석된 액체 탐욕 2개. 투사체 피해 40% 증가, 공속 5% 감소. 초당 1.99 → 1.92회'],
        ['독사의 유대', '0.214딥', '23.78만 · +6.4%', '희석된 액체 진노 2개와 액체 혐오 1개. 공속 유지, 중독 지속 4.32 → 4.63초'],
        ['신중한 조준', '0.135딥', '23.64만 · +5.7%', '희석된 액체 죄책감 2개와 액체 집착 1개. 공속 유지'],
        ['지속되는 외상', '2.27딥', '24.62만 · +10.1%', '중독 지속 4.71초. 현 장비에서는 중량 탄약보다 비쌉니다.'],
        ['심해지는 위험', '2.69딥', '22.36만 · 변화 없음', '이전 추천 철회. 제한 카오스 저항 85%여도 지속 카오스 피해 증가가 중독 강도에 다시 적용되지 않습니다.']])
    body += '''<div class="jumps"><a href="https://poe2db.tw/kr/Heavy_Ammunition">중량 탄약</a><a href="https://poe2db.tw/kr/Bond_of_the_Viper">독사의 유대</a><a href="https://poe2db.tw/us/Poison">중독 계산</a><a href="https://poe.ninja/poe2/economy/conquerorsofwraeclast/delirium">성유 시세</a></div>
    <h3>활만 바꾸면 얼마나 오르나</h3><p>PoB 0.26.0에서 닌자 원본의 활 세트를 활성화했습니다. 닌자 표시 24.1만과 로컬 계산 22.36만이 달라 아래 변화율은 로컬 기준으로 통일했습니다. 독 폭발 화살 지속 공격의 중독 DPS이며 종양, 추가 화살의 맵 정리 효과, 별도 감전 보너스는 더하지 않았습니다.</p>'''
    body += table([
        ['장비 세트', '중독 DPS', '현재 대비'],
        ['01 · 현 부족장 활, 표시 24 · 5중첩', '22.36만', '기준'],
        ['04 / 05 · 룬 없는 전도성 균열, 표시 22 · 4중첩', '번개 400 → 22.51만 / 460 → 24.44만', '+0.7% / +9.3%. 공속 12% 기준 번개 300은 −13.7%'],
        ['06 · 번개 463 공속 11%, 세스케 궁술 + 타카티 영혼 핵', '26.26만', '+17.4%. 추가 화살을 쓰는 지도용'],
        ['07 · 06에 중량 탄약 추가', '28.93만', '+29.4%. 양쪽 모두 중량 탄약이면 부족장 대비 +17.0%'],
        ['08 · 궁술 대신 상위 폭풍 룬, 중량 탄약 유지', '30.08만', '+34.5%. 추가 화살을 포기하는 단일 대상용'],
        ['09 · 06에서 토파즈 반지 물리 6~12를 번개 2~51로 변경', '27.55만', '06 대비 +4.9%. 민첩 10과 번개 저항 보존'],
        ['10 · 07에서 두 반지, 장갑, 화살통 물리 추가를 번개로 변경', '34.52만', '+54.4%. 나머지 옵션을 고정한 모의 비교'],
        ['11 · 다른 빌더의 물리 +2 부족장 활만 적용', '26.21만', '+17.2%. 비슷한 가격이면 기존 장비 유지 가능']])
    body += '''<p>전도성 균열의 번개 피해는 카오스로 전환됩니다. 기존 물리 추가도 중독에 기여하므로 한꺼번에 바꿀 필요는 없습니다. 민첩 163은 두 활의 요구치와 같습니다. 악몽의 진액을 뺄 경우 마나 흡수를 다시 확인하세요.</p>
    <h3>전환 비용과 다른 빌더의 세팅</h3><p><a href="https://poecaddy.com/economy/conquerors-of-wraeclast/unique-weapons/voltaxic-rift">전도성 균열 공개 시세</a>는 최저 1.88딥, 대표값 2.82딥입니다. 번개 460 이상 호가는 따로 확인해야 합니다. 완성 활 가격에 타카티 0.159딥과 상위 폭풍 0.014딥 또는 세스케 0.312딥을 더합니다. 중량 탄약까지 포함하면 활값 +0.32딥 또는 +0.61딥입니다. 홈과 퀄리티 작업 및 희귀 장비 비용은 별도입니다.</p>
    <p>독 폭발 화살을 현재 19레벨과 동일 보조 5개로 맞추고 위축·격노·조건부 체크를 끈 별도 비교입니다. 장비, 트리, 나머지 젬, 레벨은 각 빌더의 원본입니다. 위 표와 직접 비교하지 마세요.</p>'''
    body += table([
        ['동일 주력 젬 · 조건 해제', '중독 DPS', '해석'],
        ['몽탱이월드 88', '13.50만', '같은 조건에서 06 활만 교체하면 15.78만'],
        ['이거어떻게하는거여요 90', '21.04만', '현재 대비 +56%. 번개 추가 4부위, 투사체 +3 목걸이, 다른 트리. 내 활을 이 빌더에게 적용하면 17.24만'],
        ['みざゅら 95', '24.83만', '현재 대비 +84%. 496 번개, 공속 14%, 세스케와 타카티']])
    body += '<p>예산 예시로 활을 3딥에 샀다면 지도용 세팅과 중량 탄약까지 3.61딥입니다. 두 반지와 장갑, 화살통에 부위당 0.5~1딥으로 지출 한도를 두면 합계 5.61~7.61딥입니다. 실제 매물 견적은 아니며 투사체 +3 목걸이, 허리띠와 전직 변경은 제외했습니다.</p>'
    body += '''<p>90레벨 사례는 화살통에 민첩이 없고 현재와 다른 패시브에서 능력치를 확보합니다. 방어와 요구치를 맞춘 뒤 한 부위씩 바꾸세요. 카오스 저항과 정신력, 세트 전환도 확인하세요.</p>
    <p>12월 15일 닌자 90레벨 이상 최고 표시값은 전도성 균열 252명 중 160만, 희귀 부족장 26명 중 70.6만입니다. 후자는 물리와 번개 혼합입니다. 두 최고 사례 모두 중독 +1 스룰다나의 우상을 사용하며 PoB 0.26.0은 중독 피해 10% 감속을 인식하지 못했습니다. 표본 크기와 젬, 조건이 달라 종결 배율로 해석할 수 없습니다.</p>'''
    base = 'https://poe.ninja/poe2/builds/conquerorsofwraeclast'
    pool = base + '?class=Acolyte+of+Chayula&skills=Poisonburst+Arrow&min-level=90&sort=dps&items='
    body += '<div class="jumps">' + ''.join(external(url, label) for url,label in [
        (pool+'Voltaxic+Rift','전도성 균열 순위'), (pool+'Rare+Bow&itembasetypes-Weapon=Chieftain+Bow','부족장 활 순위'),
        (base+'/character/도후이-4648/이거어떻게하는거여요','90레벨 사례'), (base+'/character/Miz4-6214/みざゅら','95레벨 사례'),
        ('https://poe2db.tw/kr/Voltaxic_Rift','전도성 균열 옵션')]) + '</div>'
    return panel('gear', '성유와 전도성 균열 비교', body, more('#next','다음 패시브'), 'rift')


def progression():
    body = note('계획 파일 시작은 87레벨 110점 · 공용 86점과 무기 세트별 24점, 주얼 3개로 시작합니다. 현재 88레벨은 탈출 속도까지 완료했습니다. 안개 같은 걸음은 유지합니다.')
    body += '''<div class="jumps"><a href="Chayula-87-96.txt">PoB 코드 열기</a><a download href="Chayula-87-96.xml">PoB XML 다운로드</a></div>
    <p>패시브와 실제 에메랄드 3개 전용입니다. Tree에서 레벨을 고르고 캐릭터 레벨도 맞추세요. 피해 계산에는 닌자 원본 장비와 젬을 사용합니다.</p>'''
    body += table([
        ['레벨', 'Defence · 기본 추천', 'Damage · 생존이 충분할 때'],
        ['88 · 완료', '회피 소형 다음 탈출 속도', '동일 · 회피 30%, 이동 속도 3% 증가'],
        ['89~90', '민첩 +5 → 회피·보호막 12%', '중독 피해 가속 5% 두 번'],
        ['91~92', '회피·보호막 12% → 기만의 가면', '민첩 +5 → 회피·보호막 12%'],
        ['93~94', '회피·보호막 12% → 일렁임', '회피·보호막 12% → 기만의 가면'],
        ['95~96', '중독 피해 가속 5% 두 번', '회피·보호막 12% → 일렁임']])
    body += '<p>기만의 가면은 공용 지능 노드 32701 옆 26598에서 민첩을 고른 뒤 33366 → 10944 → 55193 순서입니다. 96레벨에 두 경로가 합류합니다.</p>'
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
    return layout('index', panel('target', '88레벨 · 회피 갑옷과 혼의 춤', '<p>주력 두 개 기본 19 · 5홈, 투사체 +2 목걸이, 루비 반지와 세 번째 주얼 완료. 탈출 속도 완료. 중량 탄약 → 혼의 춤과 갑옷 → 활 비교 → 90레벨 젬 순서입니다.</p><div class="jumps"><a href="builds.html#rift">성유·전도성 균열 비교</a><a href="trade.html#chest">갑옷 6종</a><a href="trade.html#pair">교체 계산기</a><a href="builds.html#upgrade">투자 순서</a><a href="builds.html#defence">방어 비교</a><a href="builds.html#gem-plan">20레벨 젬</a><a href="Chayula-87-96.txt">PoB 코드</a><a href="farm.html">파밍 일지</a></div>') + dashboard + '<a class="cta" href="builds.html#next">87~96레벨 패시브 순서 · 주얼 · PoB ↗</a>' + next_points() + panel('gear', '장착 장비', body,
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
    <p>현재 장비와 패시브, 지역 페널티로 계산하면 68 / 76 / 77%입니다. 1막 베이라의 냉기, 2막 가루칸의 자매들의 번개, 3막 검은턱의 화염이 각 10%p, 4막 타투가 각 5%p라면 위 추정치와 일치합니다.</p></details>''', anchor='estimate')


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
    body = note('갑옷만 교체할 때 화염 21%, 냉기 5% 이상이 필요합니다. 정신력 31을 유지하면 점유 여건이 같습니다. 활 세트 민첩은 요구치와 같은 163입니다. 화살통을 뺀 민첩을 약 123으로 잡았으니 지팡이 세트에서 실제 요구치도 확인하세요.')
    body += '''<p>퀄리티와 룬을 포함한 새 갑옷의 최종 수치를 넣으세요. 없는 옵션은 0입니다. 영체 수호를 포함한 기초 보호막과 생명력 옵션 차이이며 캐릭터의 최종 수치와는 다릅니다.</p>
    <form id="chest-check" hidden><div class="fields">'''
    for label, value in [('회피',392),('에너지 보호막',122),('최대 생명력',153),('정신력',31),('화염 저항 (%)',29),('냉기 저항 (%)',21)]:
        body += f'<label>{label}<input type="number" min="0" value="{value}" required></label>'
    body += '''</div><div class="calc-bottom"><output aria-live="polite"></output><button type="reset">초기화</button></div></form>
    <p>현재 갑옷의 기초 보호막 기여는 약 155입니다. 순수 회피 1,860이면 비슷하고 회피 1,000에 보호막 150이면 약 233입니다. 높은 회피와 생명력, 정신력이 함께 붙은 매물이 비싸면 혼합형부터 비교하세요. 생명력 조건이 없는 검색은 실제 생명력 손실을 꼭 확인하세요.</p>'''
    return panel('compare', '갑옷 교체 계산기', body, more('builds.html#defence','방어 비교'), 'pair')


def trade():
    body = '''<div class="jumps"><a href="#chest">갑옷 검색</a><a href="#pair">교체 비교</a><a href="#estimate">저항 계산</a><a href="#archive">구매 완료 · 보류</a></div>'''
    active = c['priorities']
    body += combinations() + ''.join(trade_panel(GROUPS[k]) for k in active)
    body += estimator()
    body += '<details id="archive"><summary>구매 완료 · 보류 항목과 활 제작 기록</summary><p>구매 당시 조건입니다. 현재 능력치와 저항에 맞춰 다시 계산하세요.</p>'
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
    body = upgrades() + rift_plan() + gem_plan() + progression()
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
    body += panel('compare', '덫에서 독활까지', table([['항목', 'Lv. 60', 'Lv. 61', f"Lv. {c['level']} · 목걸이·반지 교체 후"],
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
