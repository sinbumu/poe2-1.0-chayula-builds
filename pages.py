"""Korean static views. All paths stay relative to the Pages project."""
import re
from html import escape as e

import season as s
from icons import icon
from season import bow as c, external, inline

NAV = {'index': '캐릭터', 'trade': '거래소', 'builds': '빌드 비교',
       'field': '실전 수첩', 'farm': '파밍 일지', 'history': '변경 기록'}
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


def archive_menu():
    return panel('book', '이전 빌드 보관함', '<div class="jumps">' + ''.join(
        f'<a href="{slug}.html">{label}</a>' for slug, label in [
            ('bow-index', '독활 캐릭터'), ('bow-trade', '독활 거래소'), ('bow-builds', '독활 비교와 PoB'),
            ('bow-field', '독활 실전 수첩'), ('transition', '빠구리 전환 기록')]) + '</div>')


def layout(slug, content, subtitle='', *, level=None):
    archive = slug.startswith('bow-') or slug == 'transition'
    c = s.bow if slug.startswith('bow-') else s.character
    if slug == 'index':
        c = dict(c, level=97, date='2026-12-29', build='빠구리 · 절망 40 원버튼 파밍', act='도이드리의 파멸 · 무기 Ⅰ / Ⅱ')
    name = e(c['name'])
    title = '전환 당시 기록' if slug == 'transition' else NAV[slug.removeprefix('bow-')]
    if archive:
        title = ('독활 · ' if slug.startswith('bow-') else '빠구리 · ') + title
        if slug.startswith('bow-'):
            for key in ('index', 'trade', 'field', 'builds'):
                content = content.replace(f'href="{key}.html', f'href="bow-{key}.html')
        subtitle = '이전 세팅의 기록입니다. 현재 추천은 캐릭터 탭에서 확인하세요.'
        content = archive_menu() + content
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
          <div class="eyebrow">{name} · Lv. {level or c["level"]}</div>
          <h1>{title}</h1><p>{subtitle}</p></div></div>'''
    return f'''<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0e0d13">
<meta name="description" content="{name}의 PoE 2 시즌 노트 · {e(c['build'])} 빌드, 장비 검색과 파밍 일지">
<title>{title} · {name} | PoE 2 시즌 노트</title>
<link rel="icon" href="mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css?v=20261229-1"><script src="app.js?v=20261224-2" defer></script>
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
        {bars}<p>상한 전 {' / '.join(map(str, c['uncapped']))}% · 번개 여유 {c["uncapped"][2]-c["cap"]}%p</p>
        {more('trade.html#estimate','장비 저항 계산기')}'''
    return panel('chart', '12월 22일 · 닌자 기록', body, more('history.html#delta', '이전 수치 비교'))


def market():
    import json
    from urllib.parse import quote

    def search(label, stats, **query):
        filters = [{'id': ('implicit.stat_' if key in (1416292992, 2487305362) else 'explicit.stat_') + str(key), 'value': {'min': val}} for key, val in stats]
        obj = {'query': {'status': {'option': 'securable'}, **query,
                         'stats': [{'type': 'and', 'filters': filters}]}, 'sort': {'price': 'asc'}}
        return label, 'https://poe.kakaogames.com/trade2/search/poe2/Conquerors%20of%20Wraeclast?q=' + quote(json.dumps(obj, separators=(',', ':')))

    def rare(category):
        return {'type_filters': {'filters': {'category': {'option': category}, 'rarity': {'option': 'rare'}}}}

    bow = dict(name='전도성 균열', type='광신도 활')
    return [
        *farm_market(),
        *next_market(),
        search('에메랄드 · 가속 6%와 중독', [(538241406,6),('2487305362',10)], type='에메랄드'),
        search('① 혼백 창급 · 12딥', [(1202301673,1),(1754445556,23),(1241625305,35),(3261801346,33),(2487305362,18)], type='맹독성 화살통'),
        search('② 전도성 균열 · 4딥', [(3336890334,245),(2109189637,100)], **bow, filters={'equipment_filters':{'filters':{'aps':{'min':1.37}}},'misc_filters':{'filters':{'corrupted':{'option':'false'}}}}),
        search('③ 특수 싸개급 · 5카', [(1754445556,25),(3299347043,90),(1671376347,26),(681332047,10),(707457662,5)], filters=rare('armour.gloves')),
        search('④ 루비 반지 · 23카', [(1754445556,22),(3299347043,75),(4220027924,29),(3372524247,29),(328541901,31)], type='루비 반지'),
        search('맹독성 · 조건 완화', [(1202301673,1),(1754445556,23),(1241625305,25)], type='맹독성 화살통'),
        search('장갑 · 조건 완화', [(1754445556,25),(3299347043,90),(1671376347,25),(681332047,10)], filters=rare('armour.gloves')),
        search('루비 · 조건 완화', [(1754445556,22),(3299347043,65),(4220027924,29),(3372524247,25),(328541901,18)], type='루비 반지'),
        search('겁쟁이의 유물 · 2칸+', [(4080418644,-15),(1416292992,2)], name='겁쟁이의 유물', type='사슬 허리띠', filters={'misc_filters':{'filters':{'corrupted':{'option':'false'}}}}),
        search('처형 III', [], type='처형 III'),
        search('진노의 나사선급 · 번개와 생명력', [(3372524247,30),(4220027924,25),(4080418644,20),(1754445556,24),(3299347043,105)], type='토파즈 반지'),
        search('번개 토파즈 · 대체', [(3372524247,25),(4220027924,22),(4080418644,16),(1754445556,20),(3299347043,75)], type='토파즈 반지'),
        search('토파즈 · 물리와 번개', [(3372524247,25),(4220027924,22),(4080418644,16),(1754445556,22),(3032590688,7)], type='토파즈 반지'),
        search('토파즈 · 생명력', [(3372524247,25),(4220027924,22),(4080418644,16),(3299347043,85)], type='토파즈 반지'),
        search('토파즈 · 물리', [(3372524247,25),(4220027924,22),(4080418644,16),(3032590688,8)], type='토파즈 반지'),
        search('사파이어 · 물리', [(3372524247,25),(1671376347,21),(4080418644,16),(3032590688,7)], type='사파이어 반지'),
        search('전도성 균열 · 평균 245+', [(3336890334,245)], **bow),
        search('고속 활 · 초당 1.37+', [(3336890334,245)], **bow, filters={'equipment_filters':{'filters':{'aps':{'min':1.37}}}}),
        search('맹독성 화살통 · 번개 + 투사체', [(1202301673,1),(1754445556,28)], type='맹독성 화살통'),
        search('반지 · 물리와 번개', [(1754445556,28),(3032590688,11),(3299347043,85),(1671376347,22)], filters=rare('accessory.ring')),
        search('장갑 · 번개와 공속', [(1754445556,25),(3299347043,90),(1671376347,24),(681332047,10)], filters=rare('armour.gloves')),
        search('원죄', [], name='원죄', type='자수정 반지'),
        search('부족장 활 · 원소 DPS 245+', [], type='부족장 활', filters={'equipment_filters':{'filters':{'edps':{'min':245}}}}),
        search('희귀 활 · 원소 DPS 400+', [], filters={**rare('weapon.bow'),'equipment_filters':{'filters':{'edps':{'min':400}}}})]


def next_market():
    import json
    from urllib.parse import quote

    def query(title, stats=(), **fields):
        values = [{'id': k, **({'value': {'min': v}} if v is not None else {})} for k, v in stats]
        data = {'query': {'status': {'option': 'securable'}, 'stats': [{'type': 'and', 'filters': values}], **fields}, 'sort': {'price': 'asc'}}
        return title, 'https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast?q=' + quote(json.dumps(data, separators=(',', ':')))

    def gem(title, name, level, sockets):
        return query(title, type=name, filters={'type_filters': {'filters': {'quality': {'min': 20}}},
            'misc_filters': {'filters': {'gem_level': {'min': level, 'max': level}, 'gem_sockets': {'min': sockets}}}})

    heart = dict(name='Heart of the Well', type='Diamond')
    prism = dict(name='Prism of Belief', type='Diamond')

    def solar(title, strength, dexterity, intelligence, spirit, evasion=None):
        stats = [('explicit.stat_1202301673', 2),
                 ('pseudo.pseudo_total_strength', strength),
                 ('pseudo.pseudo_total_dexterity', dexterity),
                 ('pseudo.pseudo_total_intelligence', intelligence),
                 ('explicit.stat_3981240776', spirit)]
        if evasion:
            stats.append(('explicit.stat_2106365538', evasion))
        return query(title, stats, type='Solar Amulet',
                     filters={'misc_filters': {'filters': {'corrupted': {'option': 'false'}}}})

    return [
        solar('회피 35%+ · 40딥 후보', 16, 15, 16, 42, 35),
        solar('복합 방어 포함 · 30딥 대안', 15, 10, 12, 39),
        gem('영원한 격노 14/20', 'Eternal Rage', 14, 0),
        gem('혼의 춤 19/20', 'Ghost Dance', 19, 0),
        query('전도성 균열 3홈 · 7딥부터', [('explicit.stat_2109189637', 100), ('explicit.stat_3336890334', 240)],
              name='Voltaxic Rift', type='Fanatic Bow', filters={'equipment_filters': {'filters': {'rune_sockets': {'min': 3}}}}),
        gem('독 폭발 21/20 · 17딥', 'Poisonburst Arrow', 21, 5),
        gem('종양 21/20 · 14딥', 'Toxic Growth', 21, 5),
        query('심장 · 카오스와 최대 냉기 3딥', [('desecrated.stat_3398787959', 12), ('desecrated.stat_3676141501', None)], **heart),
        query('심장 · 번개 10 카오스 13', [('desecrated.stat_3278136794', 10), ('desecrated.stat_3398787959', 13)], **heart),
        query('프리즘 +2 · 19딥', [('explicit.stat_448592698|171', 2)], **prism),
        query('프리즘 +3 · 265딥', [('explicit.stat_448592698|171', 3)], **prism)]


def previous_shopping():
    links = market()[len(farm_market()):]
    body = '<p><b>1순위 · Empyrean Heart 40딥</b> 회피 50% · 생명력 137 · 번개 저항 34%. 12월 19일 공식 거래소에서 확인한 호가입니다. 검색에는 가격 상한이 없습니다.</p>'
    body += '<div class="jumps">' + ''.join(external(url, label) for label, url in links[:4]) + '</div>'
    body += '<p>미타락 태양의 목걸이 · 투사체 스킬 +2 이상. <b>전령에 극한타격 I을 유지하려면 정신력 합계 57 이상</b>입니다. 첫 검색은 추가 42부터이므로 고정 수치를 더하세요. 10 + 49는 통과합니다.</p>'
    body += '<p>토파즈에 적응형 20%를 쓸 때 목걸이의 최종 기여는 힘 18 · 민첩 17 · 지능 19 이상이어야 합니다. 모든 능력치 단일 옵션이면 기본 +16 이상, 반지로 힘을 보완하지 않으면 +19 이상이 필요합니다.</p>'
    body += '<p>검색은 후보를 넓게 잡습니다. 기존 퀄리티가 적용된 표시값에 20%를 다시 곱하지 마세요. 두 번째 검색은 회피가 없는 매물도 포함하므로 아래 30딥 대안과 대조하세요.</p>'
    body += '<details><summary>보류 · 3홈 활, 21레벨 젬, 고유 주얼과 이전 검색</summary><div class="jumps">' + ''.join(external(url,title) for title,url in links[4:]) + '</div></details>'
    return panel('gem','태양의 목걸이와 격노 젬 검색',body,anchor='shop',style='shopping')


def previous_plan():
    body = note('40딥 추천안 · 목걸이와 지속되는 외상 약 43딥에 기폭제, 젬, 우상과 골드가 추가됩니다. 갑옷과 겁쟁이의 유물, 두 반지, 희귀 주얼 3개는 그대로 씁니다.')
    body += '<div class="jumps"><a href="Rage14.txt">93 전환 PoB 코드</a><a download href="Rage14.xml">93 XML</a><a href="Rage-96.txt">96 성장 코드</a><a download href="Rage-96.xml">96 XML</a><a href="Before14.txt">전환 전 코드</a><a href="#torment93">30딥 대안</a></div>'
    body += '<h3 id="runes18">1 · 목걸이와 반지에 기폭제 적용</h3>'
    body += '<p><b>Empyrean Heart · 태양의 목걸이</b> 정신력 +10과 +49, 투사체 +2, 모든 능력치 +17, 회피 50% 증가, 생명력 +137, 번개 저항 +34%. 총 정신력은 기본 100 + 갑옷 48 + 목걸이 59 = 207입니다.</p>'
    body += table([['순서','화폐 거래소에서 준비','완료 기준'],
        ['① 목걸이','적응형 기폭제 20%','모든 능력치 +17 → +20. 목걸이만 작업하면 전환 후 힘 101'],
        ['② 토파즈 반지 · 진노의 나사선','적응형 기폭제 20%','힘 +24 → +28. 9%에서 +26으로 격노 요구치 충족, 20% 기준 최종 힘 105'],
        ['③ 루비 반지 · 으스스한 선회','에쉬의 기폭제 20%','공격 시 번개 1~43 → 1~51. 현재 장비에 먼저 적용 가능'],
        ['④ 목걸이 · 지속되는 외상','농축된 액체 고통 → 액체 집착 → 액체 선망','부여 결과를 확인하고 장착. 기존 중량 탄약 목걸이는 보관']])
    body += '<p>기폭제는 장신구마다 한 종류로 맞추세요. 토파즈의 적응형을 에쉬로 바꾸면 힘이 다시 부족해집니다. 스룰다나의 우상과 타카티의 진노는 미리 준비합니다.</p>'
    body += '<h3 id="rings93">반지 20퀄 비교 · 전환 전 양쪽 번개 피해로 DOT +1.86%</h3><details><summary>기폭제별 딜과 생명력 비교 보기</summary>'
    body += table([['독 폭발 20/14','토파즈 / 루비','닌자 환산 DOT'],
        ['전환 전','둘 다 0퀄','77.05만'],
        ['전환 전','에쉬 / 0퀄','77.81만 · +0.99%'],
        ['전환 전','0퀄 / 에쉬','77.73만 · +0.88%'],
        ['전환 전','에쉬 / 에쉬','78.49만 · +1.86%'],
        ['40딥 · 격노 15','적응형 / 0퀄','105.51만'],
        ['40딥 · 격노 15','적응형 / 에쉬','106.44만 · +0.88%'],
        ['40딥 · 격노 15','적응형 / 육체','105.51만 · 생명력 2,162 (+17)']])
    body += '<p>루비는 강탈자 20%도 에쉬와 같은 수치입니다. 반지의 추가 번개 피해만 늘어나서 전체 중독 상승폭은 작습니다. 결과는 기존 반지 0퀄을 기준으로 한 PoB 추정입니다.</p><div class="jumps">' + ''.join(external('https://poe2db.tw/kr/'+slug, label) for slug,label in [('Adaptive_Catalyst','적응형'),('Eshs_Catalyst','에쉬'),('Reaver_Catalyst','강탈자'),('Flesh_Catalyst','육체')]) + '</div></details>'
    body += '<h3 id="nodes93">2 · 목걸이를 장착하고 민첩 9개를 힘으로</h3><p>공용 트리에서 금색 번호만 각각 민첩 +5 → 힘 +5로 바꿉니다. 연결을 끊거나 새 포인트를 쓸 필요가 없습니다. 번호는 지도용이며 괄호 안 숫자는 PoB 노드 ID입니다.</p>'
    body += '<a href="rage-route.svg"><img style="width:100%;height:auto" src="rage-route.svg" alt="몽크 시작점 오른쪽에서 힘으로 바꿀 공용 능력치 노드 아홉 개"></a>'
    body += table([['순서','지도에서 찾는 위치','변경 후 힘 / 민첩'],
        ['① ②','기존 힘 56045에서 오른쪽 위로 두 칸 (11604 → 17088)','70 / 201'],
        ['③','56045 바로 왼쪽 아래 (24647)','75 / 196'],
        ['④','연 날리기 왼쪽 아래, 투사체 피해와 지능 경로의 분기점 (41877)','80 / 191'],
        ['⑤ ⑥ ⑦','오른쪽 외곽을 따라 위에서 아래로 (30808 → 14267 → 15671)','95 / 176'],
        ['⑧','중앙 가로 길에서 회피 및 보호막 33366 왼쪽 아래 (26598)','100 / 171'],
        ['⑨','아래쪽 민첩 60505와 63888 사이 (28050)','105 / 166']])
    body += '<p>기존 힘 56045, 민첩 48773·57821·60505·63888·65009와 모든 지능 노드는 유지합니다. 무기 세트 전용 포인트도 그대로 둡니다. 활 세트의 최소 요구치는 힘 103 · 민첩 163 · 지능 126입니다.</p>'
    body += '<p>목걸이와 반지 작업 후 힘 60 / 민첩 211에서 시작해 힘 105 / 민첩 166 / 지능 127을 확인하세요. 상한 전 화염 79% · 냉기 85% · 번개 110% · 카오스 92%입니다.</p>'
    body += '<p>전환 후 PoB 기준 생명력 2,145 · 보호막 1,485 · 회피 8,939. 마나는 1,046 → 875로 줄어듭니다. 독 폭발 1회 소모는 58이므로 마나 플라스크를 유지하세요.</p>'
    body += '<h3 id="gems93">3 · 극한타격 I을 유지하고 격노 켜기</h3>'
    body += table([['순서','변경','확인'],
        ['①','혼의 춤 19/0 → 19/20. 기존 젬에 퀄리티를 올려도 됨','재사용 대기시간 회복 II 유지 · 점유 30 → 25'],
        ['②','독성 운반자를 끄고 젬과 보조젬 보관','바람의 무희는 유지. 역병의 전령에 극한타격 I과 카오스 숙련 유지'],
        ['③','운반자 자리에 영원한 격노 14/20 단독 장착','힘 105 기준 14레벨 고정. 격노와 혼의 춤은 양쪽 세트에서 활성 확인'],
        ['④','활 세트에서 네 버프와 격노 수치 확인','독 폭발 화살에서 격화되는 중독만 타카티의 진노로 교체. 종양 20/20은 그대로'],
        ['⑤','활의 타카티 영혼 핵만 스룰다나의 우상으로 교체','기존 핵은 회수 불가. 세스케 추가 화살, 장화 영혼 핵, 갑옷 크라칸 유지']])
    body += '<p><b>활 세트 점유 205 / 207</b> · 격노 100 + 무희 30 + 전령 50(기본 30 + 극한타격 I 20) + 혼의 춤 25. 혼의 춤이 0퀄이면 210이 필요합니다. 목걸이의 두 줄 합계와 혼의 춤 퀄리티를 먼저 확인하세요.</p>'
    body += '<p><b>독 폭발 화살 20/14</b> · 치명적인 중독 II / 타카티의 진노 / 갈래 / 처형 III / 고통 격화 II. 가스 화살과 아콘, 절망은 기존 연결을 유지합니다.</p>'
    body += '<h3 id="play93">4 · 맵핑과 보스전</h3><p><b>맵핑</b> · 입장 직후 격노 수치를 확인하고 이동하면서 무리 앞쪽에 독 폭발을 쏩니다. 갈래와 전령으로 정리하고 보라색 잔류물을 회수합니다. 운반자 방출 키는 비워 둡니다. 남은 희귀 몬스터에만 가스와 종양을 추가합니다.</p>'
    body += '<p><b>보스</b> · Ⅱ 지팡이로 절망 → Ⅰ 활로 가스 화살 → 구름에 종양 1~2회 → 독 폭발 연사로 중독을 유지합니다. 보스가 움직이면 가스 위치부터 바꾸고, 절망이 끝날 때만 갱신합니다. 영광이 차면 활 세트에서 아콘을 켜세요. 마나가 부족하면 덩굴과 종양 반복부터 줄이고 플라스크를 씁니다.</p>'
    body += '<p>영원한 격노 14/20은 PoB 기준 초당 4 재생입니다. 소모와 손실이 없으면 0에서 30까지 약 7.5초입니다. 실제 전투 중 격노가 유지되는지 확인하세요.</p>'
    body += table([['독 폭발 20/14','전환 전','격노 0','격노 15','격노 30'],['DOT 환산','77.05만','81.77만','106.44만','132.87만']])
    body += '<p>PoB는 격노 15로 저장했습니다. 같은 장비에서 극한타격 I을 빼면 96.16만으로, 유지할 때 약 10.7% 높습니다. 12월 18일 닌자 79.27만에 위축 10, 낮은 생명력, 최대 중독 기준 PoB 변화율을 적용한 추정입니다. 21/20 젬과 고유 주얼은 보류합니다.</p>'
    body += '<h3 id="torment93">대안 · 30딥으로 맞출 때 달라지는 점</h3>'
    body += '<p><b>Torment Heart</b> · 투사체 +2, 정신력 14 + 42, 모든 능력치 +13, 힘 +21, 전체 방어도·회피·보호막 20% 증가, 희귀도 14%. 이 조합은 지능과 정신력이 달라 아래 변경을 함께 적용합니다.</p>'
    body += table([['구분','40딥 · Empyrean Heart','30딥 · Torment Heart'],
        ['기폭제 20%','목걸이와 토파즈 적응형, 루비 에쉬','목걸이 적응형, 두 반지 모두 에쉬'],
        ['공용 노드','①~⑨ 전부 힘','①~⑦ 힘 · ⑧ 지능 · ⑨ 민첩 유지'],
        ['힘 / 민첩 / 지능','105 / 166 / 127','111 / 166 / 127'],
        ['극한타격 I','역병의 전령 · 205/207','혼의 춤 19/20으로 이동 · 202/204'],
        ['생명력 / 보호막','2,145 / 1,485','2,014 / 1,586'],
        ['회피 / 격노 15 DOT','8,939 / 106.44만','8,250 / 107.49만']])
    body += '<p>30딥은 전령에 카오스 숙련만 남기고 혼의 춤에 재사용 대기시간 회복 II와 극한타격 I을 둡니다. 혼의 춤 점유 42와 전령 30을 게임에서 확인하세요. 40딥은 회피가 689 높고 생명력이 131 더 많습니다.</p>'
    body += '<div class="jumps"><a href="Torment-93.txt">30딥 전용 PoB 코드</a><a download href="Torment-93.xml">30딥 XML</a><a href="#nodes93">노드 위치</a></div>'
    return panel('bow','40딥 회피 목걸이 · 격노 전환 순서',body,more('trade.html#shop','전환 검색'),'buy18')


def million_plan():
    body = note('12월 17일 계산 기록입니다. 당시 장비와 비교용입니다.')
    body += '<div class="jumps"><a href="Rift-91.txt">전환 PoB 코드</a><a download href="Rift-91.xml">장비 5세트 XML</a></div>'
    body += table([['장비 세트 · 누적 교체','로컬 독 DOT','닌자 기준','최대 중독'],['01 · 현재 부족장 활','49.46만','53.6만 실측','5'],['02 · 전도성 균열','61.65만','66.8만 예상','4'],['03 · 번개 화살통','69.17만','75.0만 예상','4'],['04 · 번개 장갑','71.79만','77.8만 예상','4'],['05 · 번개 루비 반지','75.88만','82.2만 예상','4']])
    body += '<p>02는 번개 1~498 · 전환 100% · 공속 12% · 추가 화살과 중독 강도 25% 포함. 03은 번개 2~58 · 활 피해 32% · 투사체 +1 · 민첩 33 · 중독 강도 20%. 04는 물리 추가, 05는 마나 31을 각각 번개 2~50으로 대체한 가정입니다. 명중과 마나 흡수, 루비 반지 지능 31과 저항을 확인하세요.</p>'
    body += '<p>전날 닌자 원본에 오늘 확인한 전령 연결을 반영했습니다. PoB 0.26.0 · 절망 · 위축 10 · 적 생명력 35% 초과. 닌자 환산은 현재 표시값에 로컬 비율을 곱한 근사치입니다. 활 변경 후에는 오차가 커질 수 있습니다.</p>'
    body += '<h3>보스가 빨리 쓰러지는 이유</h3><p>극한타격 전후 모두 초당 1.93회, 최대 5중독입니다. 독 폭발만 계속 맞히면 첫 적용부터 다섯 번째까지 약 2.1초입니다. PoB 독 DOT는 중첩을 반영하므로 다시 5배 하지 않습니다. 적 생명력 35% 이하에서 처형 III까지 반영하면 로컬 49.46만 → 64.14만입니다. 이 효과는 교체 전에도 있었습니다.</p>'
    body += '<h3>100만 실험 · 격노 유지가 관건</h3><p>90레벨 이상 전도성 균열 독활 차율라 475명 중 DOT 100만대로 표시된 6명을 골라 확인했습니다. 5명이 갈래, 5명이 타카티의 진노와 영원한 격노를 채용했습니다. 전체 사용률은 아닙니다.</p>'
    body += '<p>05에서 고통 격화 II를 타카티의 진노로 바꾸고 영원한 격노 14를 사용했습니다. 민첩 노드 9개를 힘으로 바꿔 힘 103 · 민첩 168을 맞추고 독성 운반자, 혼의 춤, 바람의 무희, 극한타격 I을 뺐습니다. 격노 0 / 15 / 30일 때 환산 62.5 / 80.7 / 99.9만입니다. 격노 30에서 고통 격화 II를 유지해도 97.2만입니다. 우선 03~05의 방어와 맵핑을 유지하세요.</p>'
    body += '<div class="jumps"><a href="Rage-91.txt">격노 30 실험 코드</a><a download href="Rage-91.xml">실험 XML</a>'+external('https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula&skills=Poisonburst+Arrow&min-level=90&items=Voltaxic+Rift&sort=dps','닌자 비교군')+external('https://poe2db.tw/kr/Tacatis_Ire','타카티의 진노')+external('https://poe2db.tw/kr/Eternal_Rage','영원한 격노')+'</div>'
    return panel('target','전도성 균열 · 75만 전환과 100만 실험',body,more('trade.html#shop','장비 검색'),'million')


def lowlife_plan():
    body = note('12월 16일 · 독 폭발 화살 닌자 DOT 31.64만 → 48.29만. 장비와 젬을 함께 바꾼 결과입니다. 60만까지 현재 대비 24.2%가 더 필요합니다.')
    body += '<p>살상 본능의 낮은 생명력 공격 피해 60% 증가는 이미 적용됩니다. 생명력을 일부러 깎을 필요가 없습니다. 독 폭발에서 터져 나오는 역병을 빼고 갈래를 남겨 전령과 독성 운반자로 무리를 정리합니다.</p>'
    body += '<div class="jumps"><a href="LowLife-91.txt">최신 PoB 코드</a><a download href="LowLife-91.xml">XML 다운로드</a></div>'
    body += table([['PoB 스킬 세트','교체 내용','로컬 독 DOT','닌자 환산','마나 재생/초'],
        ['01 · 현재','독성 운반자 + 명상 II','44.58만','48.29만 실측','68.3'],
        ['02 · 맵핑','역병의 전령에서 명상 II → 극한타격 I','49.46만 · +11.0%','53.58만','49.3'],
        ['03 · 보스 시험','운반자 끄기 · 명상 I · 혼의 춤에 극한타격 II','51.41만 · +15.3%','55.70만','60.7'],
        ['04 · 아콘 시험','02에서 아콘 부식 → 처형 III · 바람의 무희 생명력 흡수 III 제거','49.46만','53.58만','49.3']])
    body += '<p>우선 02로 시험합니다. 한 발에 마나 66이 들어가므로 희귀 몬스터나 보스에게 연사할 때 플라스크가 자주 비면 01로 돌아갑니다. 03은 운반자 방출 피해가 빠집니다. 04는 아콘 전용 실험입니다. 흡수를 그대로 두면 요구 힘 60이 현재 58을 넘고, 빼면 55가 됩니다.</p>'
    body += '<p>PoB 0.26.0 · 활 세트 · 절망과 위축 10. 독 폭발 화살만 비교했습니다. 02~04는 닌자 실측에 로컬 변화율을 곱한 추정치입니다. 각 세트는 정신력 140을 씁니다. 극한타격 I과 II를 함께 넣으면 운반자와 명상을 모두 꺼도 150이 필요해 총 148로는 부족합니다. 게임 내 중첩 여부는 미확인입니다.</p>'
    body += '<h3>다른 차율라는 어떻게 쓰나</h3><p>90레벨 이상 독 폭발 화살 + 겁쟁이의 유물 212명 중 약 92%가 전도성 균열을 사용했습니다. 낮은 생명력 옵션이 있는 23명 표본은 전도성 균열 15명과 다른 활 8명입니다. 전체 점유율과 구분해서 봅니다.</p>'
    body += table([['조건','표본','판단'],['살상 본능','23/23','이미 연결'],['극한타격','18/23 · 다른 활 7/8','I은 정신력 20, II는 40. 공격 피해 증가 50%와 70%'],['처형 III','독 폭발 22 · 종양 19 · 아콘 15 · 운반자 0','운반자를 자주 방출하면 현재 구성 유지'],['낮은 생명력에서 사용 시 회복량 증폭','생명력 플라스크 2/23','78~81% 증폭 사례. 현재 회복 속도 50%와 비교'],['낮은 생명력 공격 피해 장신구','2/23','반지 회피 54를 공격 피해 증가 20%로 가정하면 DOT +4.4%. 재제작 보류']])
    body += '<p>투구에 스타콘자의 머리의 유산을 넣으면 회피 7,528 → 9,823, 회피 확률 45 → 51%지만 범위의 룬을 잃어 DOT가 4.1% 감소합니다. 장화에 테크로드의 응시를 넣으면 이동 속도는 약 10%p 오르지만 카오스 저항이 상한 전 92 → 66%로 떨어집니다. 둘 다 유지합니다.</p>'
    body += '<div class="jumps">'+external('https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula&skills=Poisonburst+Arrow&min-level=90&items=Coward%27s+Legacy&sort=dps','닌자 비교군')+''.join(external('https://poe2db.tw/kr/'+k,v) for k,v in [('Killer_Instinct','살상 본능'),('Direstrike_I','극한타격 I'),('Direstrike_II','극한타격 II'),('Execute_III','처형 III')])+'</div>'
    return panel('target','겁쟁이의 유물 이후 · 극한타격 시험',body,more('#next','패시브 계획'),'lowlife')


def coward_plan():
    body = note('진노의 나사선 45카를 우선합니다. 생명력과 힘, 세 저항을 맞추고 전도성 균열에도 쓸 수 있습니다. 전도성 균열은 보유액이 20~30딥이 되면 당시 거래소에서 다시 견적을 냅니다.')
    body += '<div class="jumps"><a href="Coward-91.txt">겁쟁이의 유물 PoB 코드</a><a download href="Coward-91.xml">XML 다운로드</a><a href="trade.html#shop">실매물 조건 검색</a></div>'
    body += '<p>호신부 2칸, 힘 −15, 민첩 +20, 이동 속도 5%, 플라스크 회복 39%의 비타락 벨트를 18카에 확인했습니다. 처형 III는 1카, 보유 시 제외합니다. 아래 비용은 1딥 약 34.1카 기준입니다.</p>'
    body += table([
        ['장비 · 토파즈 자리 교체','총비용','생명력 / 마나','힘 / 민첩','화염·냉기·번개 추정','맵핑 중독 DPS'],
        ['05 · 현재','보유','1,999 / 1,056','44 / 190','85 / 82 / 92','29.21만'],
        ['벨트만 · 착용 보류','18카','1,872 / 948','29 / 210','50 / 53 / 92','힘 부족'],
        ['06 · 진노의 나사선 추천','64카','1,941 / 948','53 / 200','84 / 79 / 80','39.47만 · +35%'],
        ['07 · 천공인 매듭','42카','1,841 / 1,047','59 / 200','85 / 79 / 78','40.06만 · +37%'],
        ['08 · 독수리의 눈','4딥 + 19카','1,900 / 948','58 / 200','77 / 93 / 82','40.93만 · +40%'],
        ['01 · 맹공 관절','1딥 + 19카','1,929 / 1,005','59 / 200','85 / 91 / 81','37.39만 · +28%'],
        ['02 · 황혼 띠','29카','1,833 / 1,034','55 / 200','91 / 80 / 83','38.83만 · +33%'],
        ['03 · 해골 눈','29카','1,835 / 1,088','56 / 200','83 / 79 / 78','39.09만 · +34%'],
        ['04 · 골렘 관절','2딥 + 19카','1,955 / 948','54 / 200','76 / 81 / 80','39.42만 · +35%']])
    body += '<p>현재 게임 실측과 닌자의 이전 차이 +15%p를 원소별로 한 번 반영했습니다. 반지 교체 후 필요한 최소치는 화염 25%, 냉기 22%, 번개 21%, 힘 16입니다. 지능 129와 카오스 92% 상한 전 수치를 유지합니다. 기존 허리띠의 생명력 97, 마나 108, 기절 한계치 30%, 호신부 충전 소모 감소 13%를 잃습니다. 06의 기절 한계치는 약 2,599 → 1,941입니다.</p>'
    body += table([
        ['반지','거래소 식별 옵션'],
        ['진노의 나사선 · 45카','토파즈 · 번개 26 · 화염 34 · 냉기 26 · 힘 24 · 생명력 112 · 회피 54 · 공격 시 번개 2~46'],
        ['천공인 매듭 · 23카','토파즈 · 번개 24 · 화염 35 · 냉기 26 · 힘 30 · 마나 99 · 회피 184 · 공격 시 번개 3~59'],
        ['독수리의 눈 · 4딥','토파즈 · 번개 28 · 화염 27 · 냉기 40 · 힘 29 · 생명력 61 · 공격 시 물리 8~17 및 번개 1~48'],
        ['맹공 관절 · 1딥','토파즈 · 번개 27 · 화염 35 · 냉기 38 · 힘 30 · 생명력 88 · 회피 123 · 마나 6%'],
        ['황혼 띠 · 10카','토파즈 · 번개 29 · 화염 41 · 냉기 27 · 힘 26 · 물리 10~17 · 마나 86'],
        ['해골 눈 · 10카','사파이어 · 냉기 26 · 화염 33 · 번개 24 · 힘 27 · 물리 12~20 · 마나 140 · 정확도 332'],
        ['골렘 관절 · 2딥','토파즈 · 번개 26 · 화염 26 · 냉기 28 · 힘 25 · 생명력 124 · 카오스 피해 39%']])
    body += '<h3>전도성 균열로 바꿔도 쓸 반지</h3><p>겁쟁이의 유물과 맵핑 연결을 유지하고 활만 번개 498 · 공속 12% · 전환 100%로 교체했습니다. 맹공 관절 46.30만 → 진노의 나사선 49.11만입니다. 4딥 독수리의 눈은 50.35만으로 추가 이득이 2.5%뿐입니다. 45카 매물이 빠지면 1.5딥 안에서 대체 매물을 기다립니다.</p><p>PoB 장비 09는 진노의 나사선과 전도성 균열, 10은 맹공 관절과 전도성 균열입니다. 11은 09에 유황 막대와 마엘스트롬 손가락까지 장착해 로컬 59.79만입니다. 번개 저항 추정 76%로 여유가 1%p라서 추후 장갑 교체 시 확인하세요. 실제 닌자 수치는 전환 후 확인합니다.</p><h3>처형 III는 어디에 넣나</h3><p>벨트의 낮은 생명력 판정은 실제 체력을 깎지 않습니다. 활 세트 살상 본능의 공격 피해 60% 증가와 처형 III의 명중 피해 30% 증폭이 켜집니다. 적도 생명력 35% 이하일 때 추가 증폭이 적용됩니다. 자가 절망에는 크라칸과 동혈수호자를 유지합니다. 저주 효과 감소와 낮은 생명력 판정은 별개입니다.</p>'
    body += table([
        ['진노의 나사선 기준','PoB 중독 DPS','상황'],
        ['벨트와 반지만','34.29만','기존 젬 유지 · +17.4%'],
        ['01 · 격화되는 중독 → 처형 III','39.47만','맵핑 추천 · 5 → 4중첩, 갈래와 폭발 유지 · 마나 72 → 79'],
        ['02 · 터져 나오는 역병 → 처형 III','44.58만','보스용 · 5중첩 유지 · 마나 66. 적 35% 이하 구간은 57.80만'],
        ['04 · 고통 격화 II → 처형 III','36.09만','폭발과 5중첩을 유지하나 이득이 작습니다.']])
    body += '<p>기존 종양의 아라칼리는 유지합니다. 맹공 관절 조합에서 중독 5중첩 고정 폭발부는 아라칼리 14.37만, 처형 대체 13.35만입니다. 실제 전투에서는 중첩을 확인하세요. 기존 장비에서 비용 없이 역병을 신중으로 바꾸면 35.05만이므로 보스만 비교하면 02의 추가 이득은 약 27%입니다.</p>'
    body += '<p>PoB 0.26.0 · 절망과 위축 10, 최대 생명력 조건 해제, 적 35% 초과 기준. 닌자 31.64만과 로컬 29.21만은 다릅니다. 현재 비율을 적용하면 06 장비의 맵핑은 약 42.8만이며 교체 후 닌자 실측이 필요합니다. </p>'
    body += '<p>PoB 선택 순서는 장비 / 스킬 / 설정입니다. 기본 06 / 01 / 01, 보스 06 / 02 / 01, 적 35% 이하 06 / 02 / 02, 현재 05 / 03 / 03입니다. 이 버전은 벨트의 낮은 생명력을 자동 인식하지 않아 설정에서 켰습니다. 이때 PoB가 체력도 35%로 제한하므로 생존 비교에는 최대 생명력을 사용하세요.</p>'
    body += '<div class="jumps">' + ''.join(external('https://poe2db.tw/kr/'+slug,label) for slug,label in [('Cowards_Legacy','겁쟁이의 유물'),('Execute_III','처형 III'),('Killer_Instinct','살상 본능'),('Escalating_Poison','격화되는 중독')]) + '</div>'
    return panel('target','부족장 활 · 겁쟁이의 유물과 처형 III',body,more('trade.html#shop','거래소'),'coward')


def budget_plan():
    body = note('맵핑 젬을 유지하면서 닌자 독 폭발 화살 DOT 60만을 목표로 한다면 대기합니다. 현재 31.64만은 닌자 실측이며 나머지는 추정입니다.')
    body += '<div class="jumps"><a href="Rift-12d.txt">12딥 비교 PoB 코드</a><a download href="Rift-12d.xml">XML 다운로드</a><a href="trade.html#shop">매물 검색</a></div>'
    body += table([
        ['장비 세트','약 비용','PoB 맵핑','닌자 맵핑','닌자 신중'],
        ['01 · 현재','보유','29.21만','31.64만','37.97만'],
        ['02 · 전도성 균열 498 / 12%','4.6딥','35.82만','38.81만','46.57만'],
        ['03 · 02 + 화살통과 반지','7.6딥','44.20만','47.89만','57.46만'],
        ['04 · 03 + 마나 흡수 장갑','8.6딥','46.63만','50.52만','60.62만'],
        ['05 · 03 + 물리·번개 장갑','10.6딥','47.33만','51.28만','61.53만'],
        ['06 · 03의 활만 498 / 15%','11.6딥','44.73만','48.46만','58.15만']])
    body += '<p>12월 16일 오후 카카오 즉시 구매 호가. 세스케 0.196딥, 타카티 영혼 핵 0.174딥, 장갑 마난 룬 0.055딥과 홈·퀄리티 소모품을 합쳐 약 0.6딥으로 잡았습니다. 거래 수수료 골드는 별도입니다. 전환 87% 타락 3딥은 제외했습니다. 공속 15% 활에 4딥을 더 써도 03 대비 약 1.2% 오릅니다.</p>'
    body += table([
        ['부위','확인한 매물','필수 확인'],
        ['화살통 2딥','유황 막대 · 중독 강도 20% · 번개 2~58 · 활 피해 32% · 투사체 +1 · 민첩 33','반지와 함께 바꾸면 민첩 183. 정확도 404 손실 후 PoB 명중 100%'],
        ['반지 1딥','혐오스러운 선회 · 물리 8~17 · 번개 1~59 · 생명력 88 · 냉기 23 · 번개 저항 32 · 처치 마나 17','04의 상한 전 번개 저항은 닌자 67%, 이전 액트 보정 포함 추정 82%'],
        ['장갑 1딥','마엘스트롬 손가락 · 번개 1~59 · 생명력 99 · 공속 13% · 번개 저항 26 · 마나 흡수 6.38%','04 생명력 1,962. 물리 마나 흡수 초당 13.2 → 3.4. 플라스크 유지'],
        ['장갑 3딥','격노 손길 · 물리 7~9 · 번개 1~54 · 생명력 155 · 공속 16% · 번개 저항 43','05 생명력 2,018. 마나 흡수 없음']])
    body += '<p>스킬 세트 01은 터져 나오는 역병, 02는 신중입니다. 신중은 피해 20% 증폭 대신 폭발이 빠지고 공격 중 이동 페널티가 커집니다. 04에서 신중을 쓰면 로컬 55.96만입니다. 절망 해제 시 맵핑 35.33만, 신중 42.39만입니다.</p>'
    body += '<p>계산은 닌자 원본의 절망과 위축 10을 유지한 PoB 0.26.0에 현재 닌자 31.64만 ÷ 로컬 29.21만을 곱했습니다. 비교한 6명은 표시값과 로컬 비율이 약 1.00~1.11로 달랐습니다. 60만 근처는 확정할 수 없습니다. 스룰다나의 우상은 감속 10%가 로컬에서 반영되지 않아 표에서 제외했습니다.</p>'
    body += '<p>66.1만 사례는 번개 427 / 공속 15%에 네 부위 번개 추가, 독 폭발 +2 믿음의 분광기와 겁쟁이의 유물·처형 III를 사용합니다. 분광기만 9딥입니다. 64.3만 사례는 원죄·마법사의 피와 영원한 격노를 사용합니다. 영원한 격노 14레벨은 힘 103, 기본 정신력 100이 필요해 현재 힘 44에서 바로 쓸 수 없습니다.</p>'
    base = 'https://poe.ninja/poe2/builds/conquerorsofwraeclast/character/'
    body += '<div class="jumps">' + external(base+'Rami555-1166/Nerfed_Baboon','66.1만 사례') + external(base+'szymidzimi-6081/chayula_szymi','64.3만 사례') + external('https://poe2db.tw/kr/Deliberation','신중') + '</div>'
    return panel('target','전환 목표 · 닌자 DOT 60만',body,more('trade.html#shop','현재 검색'),'budget')


def gem_plan():
    body = note('현재 연결 전체는 캐릭터 탭에 있습니다. 기본 20레벨과 5홈은 완료했습니다. 아래는 교체 판단입니다.')
    body += table([
        ['스킬','권장 변경','판단 근거'],
        ['아콘 · 지도','범위 확대 II 적용 완료','지속시간 연장 II · 위축의 손길 · 카오스 숙련 · 부식 유지. 3초마다 생성되는 회오리의 범위 확보. 영광 100을 모아 정예 팩이나 보스 직전에 사용'],
        ['아콘 · 보스','마무리 타격 II 유지 가능','회오리 명중으로 마무리를 노립니다. 부식은 회오리가 중독을 걸어야 방어구를 깎습니다. 카오스 중독에는 직접 이득이 적어 전환 후에는 부식 대신 범위 확대도 가능'],
        ['맹독성 종양','아라칼리의 욕망 적용 완료','기존 중독당 명중 피해 8% 증폭, 최대 40%. 먼저 중첩을 만든 뒤 폭파. PoB 폭발부 중독은 현 활 5중첩 +7.4%, 균열 463 예시 4중첩 +1.4%. 첫 타나 저중첩이면 고통 격화 유지'],
        ['독 폭발 화살','지도는 현행 유지','타카티의 진노는 격노당 중독 피해 2% 가속. 현재 지속 공급이 없어 고통 격화 II 교체 시 29.21만 → 23.59만. 격노 세팅 뒤 재검토'],
        ['가스 · 덩굴','4홈으로 시작 · 5홈은 실전 수첩 참고','가스는 종양 기폭과 지대 유지 우선. 아콘이 꺼진 구간에 위축이 비면 덩굴의 고통 격화 II 대신 위축의 손길 시험'],
        ['절망 · 균열 속으로','절망은 Ⅱ로 제한 · 잔류물 3종 유지','활에서 절망을 바로 쓰면 지팡이 +3을 놓칩니다. 원죄 근접 구간에서는 절망보다 공격을 우선합니다.'],
        ['정신력','전령 · 무희 · 혼의 춤 우선','독성 운반자 방출을 거의 쓰지 않으면 먼저 해제. 명상 II 유지. 장착과 실제 활성은 게임에서 구분합니다.']])
    body += '<p>닌자 90+ 전도성 균열 차율라 중 아콘 311명은 지속시간 95%, 위축 90%, 범위 76%. 종양 370명은 아라칼리 68%, 고통 격화 7%. 95~96레벨 비교 5명 전원이 종양에 아라칼리를 연결했습니다. 아라칼리 약 0.018딥, 타카티 약 0.014딥. 종양 수치는 전체 폭발 합산 전이며 중첩 고정, 절망 활성 조건입니다.</p>'
    body += '<div class="jumps">' + ''.join(external('https://poe2db.tw/kr/'+slug,label) for slug,label in [('Archon_of_Chayula','아콘'),('Arakaalis_Lust','아라칼리'),('Tacatis_Ire','타카티')]) + '</div>'
    return panel('gem','아콘과 혈통 보조젬',body,more('index.html#gems','장착 젬 전체'),'gem-plan')


def upgrades():
    body = note('동혈수호자 50% + 크라칸의 수호의 룬 50% 유지. 겁쟁이의 유물로 절망이 걸려도 카오스 저항이 내려가지 않는 것을 게임에서 확인했습니다.')
    body += '<p id="defence">저주 자체는 걸립니다. 갑옷 회피 1,972 유지. 목걸이 전환 전후로 회피 8,778 → 8,939 · 보호막 1,561 → 1,485입니다. 철 룬을 추가하려고 크라칸을 빼면 저주 효과 감소가 50%로 줄어듭니다.</p>'
    body += '<div class="jumps">'+external('https://poe2db.tw/kr/Craiceanns_Rune_of_Warding','크라칸의 수호의 룬')+external('https://poe2db.tw/kr/The_Hollowkeeper','동혈수호자')+'</div>'
    return panel('gear','갑옷 룬 선택',body,more('#rift','활 비교'),'upgrade')


def rift_plan():
    body = note('이전 절망 해제 비교용 PoB 스킬 4세트 기준입니다. 최신 12딥 비교와 세트 번호가 다릅니다. 전도성 균열 1~492, 번개 화살통, 토파즈 반지 순으로 맞춥니다. 중량 탄약과 현재 패시브는 유지합니다.')
    body += table([
        ['PoB 장비 세트','독 폭발 중독 DPS','현재 대비','조건'],
        ['01 · 부족장 활','22.13만','기준','공격 +2 · 최대 5중첩'],
        ['03 · 전도성 균열 464','25.99만','+17.5%','2딥 · 공속 12% · 최대 4중첩'],
        ['04 · 전도성 균열 492','26.79만','+21.1%','3딥 · 공속 10% · 표시 23'],
        ['05 · 04 + 화살통','28.36만','+28.2%','화염 17~27 → 번개 2~56'],
        ['06 · 05 + 토파즈','29.62만','+33.9%','물리 6~12 → 번개 2~51'],
        ['07 · 06 + 장갑과 루비','31.88만','+44.1%','기존 물리 대신 번개 2~48과 4~64'],
        ['08 · 원죄만','22.14만','+0.1%','토파즈 제거. 번개 저항 복구 전'],
        ['09 · 원죄 + Rage Barrage','21.71만','−1.9%','20카 · 부족장 원소 DPS 252 · 공속 10%'],
        ['10 · 원죄 + Onslaught Stinger','30.75만','+39.0%','60딥 · 전쟁광 활 원소 DPS 430 · 투사체 +4 · 공속 18%']])
    body += '<p>12월 16일 PoB 0.26.0 · 활 세트 · 위축 10 · 적 카오스 저항 0 · 절망 끔. 독 폭발 화살의 지속 공격 중독만 비교했습니다. 감전 추가 보너스, 종양과 회오리 합산은 제외했습니다. 비교 활은 퀄리티 20%, 세스케 추가 화살과 타카티 영혼 핵으로 통일했습니다. 장착비 약 0.42딥을 더하면 04는 3.42딥입니다. 05~07은 다른 옵션이 동일하다는 가정이며 실매물 견적은 아닙니다.</p>'
    body += '<h3>전환할 때 지킬 옵션</h3><p>맹독성 화살통은 투사체 +1, 정확도 404와 민첩을 우선합니다. 민첩 31을 전부 잃으면 159로 활 요구치 163에 미달합니다. 토파즈는 생명력 90과 번개 저항 21% 이상을 목표로 하고, 루비는 지능과 저항 때문에 마지막에 바꿉니다. 물리 마나 흡수는 초당 13.2 → 3.6으로 줄어듭니다. 명상과 플라스크를 유지하세요.</p>'
    body += '<h3>원죄를 살 조건</h3><p>원죄는 모든 원소를 카오스로 전환하고 접근 범위 안 적의 카오스 저항을 0으로 고정합니다. 저항이 높은 적에 유리하지만 절망으로 음수를 만들던 상황에서는 손해입니다. 원거리에서는 이 고정을 기대할 수 없습니다. 현재 활로 절망을 적용하면 29.21만까지 올라가므로 10의 30.75만과도 차이가 작아집니다.</p>'
    body += '<p>원죄 29~35카에 희귀 활과 저항 복구 비용을 더합니다. 토파즈를 빼면 생명력 1,908, 추정 번개 저항 54%입니다. 장화 카오스 영혼 핵을 번개로 교체하고 부족분은 허리띠에서 채웁니다. 원소 DPS 400 이상 희귀 활 3건은 60·188·268딥, 부족장 한정은 0건입니다. 물리와 원소 혼합 활도 실제 매물로 06을 넘을 때 다시 검토합니다.</p>'
    base = 'https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula&skills=Poisonburst+Arrow&min-level=90'
    body += '<p>닌자 90+ 독 폭발 차율라 489명 중 전도성 균열 354명, 원죄 69명. 원죄 상위 4명 중 2명은 전도성 균열과 동시 사용해 표본이 겹칩니다.</p>'
    body += '<div class="jumps">'+''.join(external(u,l) for u,l in [(base,'전체'),(base+'&items=Voltaxic+Rift','전도성 균열'),(base+'&items=Original+Sin&sort=dps','원죄'),('https://poe2db.tw/kr/Original_Sin','원죄 옵션')])+'</div>'
    return panel('gear','이전 비교 · 전도성 균열과 원죄',body,more('trade.html#shop','거래소'),'rift')


def progression():
    body = '<div class="jumps"><a href="Live-96.txt">96 통합 PoB 코드</a><a href="Live-96.xml" download>XML ↓</a><a href="#pob96">장비 선택 방법</a></div>'
    result = panel('target','패시브와 PoB',body,more('index.html#ascendancy','성장 경로'),'next')
    body = '<p>12월 19일 닌자에서 90+ 전도성 균열 독 폭발 차율라 754명 중 독성 운반자 25%, 영원한 격노 47%. DPS 100만 이상 191명은 각각 9%, 91%. 상위 10명 전원 활에 추가 화살, 9명 갈래, 운반자 0명입니다. 같은 사람의 시간별 변화는 아닙니다.</p>'
    body += '<p>아래 네 가지는 독 폭발 20/20으로 비교하던 이전 실험입니다. 최신 장비와 젬은 통합 PoB 트리 01에서 확인하세요.</p>'
    for key, title in [('Rage-93','12딥 목걸이 · 무희'), ('Bearer-93','12딥 목걸이 · 운반자'), ('Three-93','12딥 목걸이 · 3홈 활과 무희'), ('Rosary-93','30딥 목걸이 · 무희')]:
        body += f'<div class="jumps"><b>{title}</b><a href="{key}.txt">코드</a><a download href="{key}.xml">XML</a></div>'
    body += '<p>네 파일 모두 93레벨 · 격노 15로 저장했습니다. 0/15/30을 바꿔 비교하세요. 이전 비격노 맵핑 파일은 <a href="Mapping-96.txt">12월 18일 코드</a>로 남겨 뒀습니다.</p>'
    body += table([['현재 Dragon Vessel 교체','닌자 환산 DOT','추가 효과'],
        ['기존 희귀 주얼','79.27만','플라스크 생명력 회복 12% 유지'],
        ['3딥 심장 · 카오스 12%','79.10만','최대 냉기 +1%p · 공속 2% · 이동 중 마나 재생 20%'],
        ['심장 · 번개 10% 카오스 13%','79.40만','예시 공속 2% · 최대 냉기 +1%p'],
        ['독 폭발 프리즘 +2 / +3','82.74 / 86.99만','소모 마나 66 / 72']])
    body += '<p>추가 번개 피해는 장비 전환으로 다시 카오스가 되지 않아 단독 실험에서 중독 상승이 없었습니다. 최대 냉기 저항 75 → 76이면 관통 등이 없을 때 냉기 피해를 4% 덜 받습니다. 고유 주얼 교체 시 플라스크 회복 옵션이 빠집니다.</p>'
    body += '<div class="jumps">' + external('https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula&skills=Poisonburst+Arrow&items=Voltaxic+Rift&min-level=90&min-dps=1000000&sort=dps','닌자 100만 이상') + external('https://poe2db.tw/kr/Herald_of_Plague','역병의 전령') + '</div>'
    return result + '<details id="rage96"><summary>이전 비교 · 20/20 기준 대안과 보류한 주얼</summary>' + panel('gem','이전 비교',body) + '</details>'


def farm_market():
    """Kakao instant-buy filters checked on Dec 22 after the glove change."""
    import json
    from urllib.parse import quote

    def query(label, base, stats=(), **kwargs):
        mods = [{'id': key if isinstance(key, str) else f'explicit.stat_{key}',
                 'value': {'min': val}} for key, val in stats]
        payload = {'query': {'status': {'option': 'securable'}, 'stats': [{'type': 'and', 'filters': mods}],
                             'type': base, **kwargs}, 'sort': {'price': 'asc'}}
        return label, 'https://poe.kakaogames.com/trade2/search/poe2/Conquerors%20of%20Wraeclast?q=' + quote(json.dumps(payload, separators=(',', ':')))

    life = 'pseudo.pseudo_total_life'

    def tiara(label, lightning, hp, es):
        return query(label, '선대의 티아라', [(1671376347, lightning), (life, hp)],
                     filters={'equipment_filters': {'filters': {'es': {'min': es}}}})

    return [
        query('① 키메라의 행진 · 4딥', '세케마 샌들', [(2250533757, 35), (2923486259, 18),
              (4220027924, 41), (328541901, 24), (3299347043, 126)]),
        tiara('② 소용돌이의 앞챙 · 2딥', 37, 165, 420),
        tiara('대안 · 상형 문자의 후광 1딥', 35, 124, 448),
        query('투사체 · 중독 · 가속', '에메랄드', [(2487305362, 10), (1839076647, 10), (538241406, 5)]),
        query('강도 두 줄 · 가속', '에메랄드', [(2487305362, 10), (1303248024, 10), (538241406, 5)]),
        query('독 폭발 분광기 +3', '다이아몬드', [('explicit.stat_448592698|171', 3)], name='믿음의 분광기')]


def shopping():
    links = farm_market()
    body = '<p><b>장화 4딥 → 투구 2딥</b> · 12월 22일 오전 2시 30분경 카카오 즉시 구입 호가. 가격은 장비만 합산했습니다. 구매 전 이름과 수치를 확인하세요.</p>'
    body += '<div class="jumps">' + ''.join(external(url,title) for title,url in links[:3]) + '</div>'
    body += '<p>새 장화에 타카티를 장착한 다음 투구를 바꾸세요. 투구만 먼저 바꾸면 냉기 저항이 51%로 떨어집니다. 같은 검색의 다른 매물은 아래 옵션과 대조하세요.</p>'
    body += '<details><summary>딜 투자 후보 · 에메랄드와 분광기</summary><div class="jumps">' + ''.join(external(url,title) for title,url in links[3:]) + '</div></details>'
    body += '<details><summary>이전 검색 · 이미 구매한 장비와 목걸이</summary>' + previous_shopping() + '</details>'
    return panel('gem','다음 구매 · 장화와 투구',body,more('#farm-plan','교체 순서와 주의점'),anchor='current-shop',style='shopping')


def mapping_plan():
    body = '<p id="pob96"><b>PoB 상단 Loadouts</b>에서 01 현재 → 02 장화 → 03 두 부위 순서로 비교하세요. 레벨은 Auto로 둡니다. 04는 03과 투구만 다릅니다.</p>'
    body += '<div class="jumps"><a href="Live-96.txt">96레벨 통합 PoB 코드</a><a download href="Live-96.xml">XML 다운로드 ↓</a><a href="#farm-jewels">주얼 효율</a><a href="#passive98">97~98레벨</a></div>'
    body += table([['구성 · 장비 합계','생명력 / 보호막','물리 / 냉기 최대 피격','마나 소모 · 독 폭발 / 종양'],
        ['01 현재 · 격노 미트', '2,243 / 1,376', '2,526 / 8,004', '55 / 73'],
        ['02 키메라의 행진 · 4딥', '2,279 / 1,782', '3,014 / 9,554', '55 / 73'],
        ['**03 장화 + 소용돌이 · 6딥**', '**2,291 / 2,161**', '**3,457 / 11,851**', '55 / 73'],
        ['04 장화 + 상형 문자 · 5딥', '2,245 / 2,226', '3,516 / 11,155', '**51 / 68**']])
    body += note('03은 물리 최대 피격량 +36.9%, 냉기 +48.1%입니다. 04는 최대 냉기 저항 76%를 유지하며 물리 피격과 마나 소모에 더 유리합니다. 네 구성 모두 독 폭발 139.20만, 종양 42.45만입니다.')
    body += '<h3>① 장화부터 · 키메라의 행진</h3><p>세케마 샌들 · 이동 속도 35%, 생명력 131, 지능 26, 냉기 44%, 카오스 18%, 보호막 83% 증가. 매물은 미타락 무홈입니다. <b>퀄리티 20% → 숙련공의 오브로 1홈 → 타카티의 영혼 핵(+13%)</b>까지 준비한 뒤 장착하세요. 보호막 152 → 182. 카오스 저항은 상한 전 86%로 여유가 1%p입니다.</p>'
    body += '<p>이속이 5%p 오르고 지능은 153이 됩니다. 기존 장화의 감전 지속시간 55% 감소, 회피 146과 마나 106을 잃습니다. 지능 보정 후 총마나 887 → 831. 감전 지대와 마나 회복 제한 지도는 주의하세요.</p>'
    body += '<div class="jumps">' + external('https://poe2db.tw/kr/Artificers_Orb','숙련공의 오브') + external('https://poe2db.tw/kr/Soul_Core_of_Tacati','타카티의 영혼 핵') + external('https://poe2db.tw/kr/Rune_of_Reach','범위의 룬') + '</div>'
    body += '<h3>② 투구는 한 개만 · 선대의 티아라</h3><p><b>소용돌이의 앞챙</b>은 타락 고정 옵션 냉기 저항 최대치 +2%가 핵심입니다. 생명력 168, 번개 37%, 희귀도 10%. 기존 방어 18% 룬을 범위의 룬으로 교체해 잔류물 효과를 유지합니다. 투구 보호막은 거래소 427 → PoB 389입니다.</p>'
    body += '<p><b>상형 문자의 후광</b>은 마나 소모 효율 9%, 생명력 124, 번개 35%, 희귀도 17%. 같은 룬 교체 후 448 → 411입니다. 장비 호가에 가공비와 룬 비용은 포함하지 않았습니다.</p>'
    body += '<p>03 상한 전 저항은 화염 79 / 냉기 81 / 번개 89 / 카오스 86%. 대체 매물은 기존 투구의 냉기 34%가 사라지므로 <b>장화 냉기 41% 이상</b>이 필요합니다. 투구에 자체 냉기가 있으면 그만큼 낮춰도 됩니다. 장화 카오스 18% 이상은 타카티를 별도로 넣는 조건입니다. 매물이 바뀌면 최대 냉기 저항과 마나 소모 효율은 직접 확인하세요.</p>'
    body += '<h3 id="farm-jewels">딜 투자 · 장화와 투구 이후</h3>'
    body += table([['Loadouts · 추가 호가','독 폭발 / 종양 중독 DPS','독 폭발 상승','교체 옵션'],
        ['05 혼란 유발의 영액 · 14딥','141.89 / 43.67만','+1.9%','투사체 11 · 중독 10 · 가속 5%'],
        ['06 역병 돌 · 20딥','142.55 / 43.95만','+2.4%','투사체 11 · 중독 10 · 가속 6%'],
        ['07 혼백 지복 · 35딥','143.47 / 44.23만','+3.1%','중독 11 · 상태 이상 10 · 가속 6 · 지속 8%'],
        ['**08 솔 꽃 · 35딥**','**143.84 / 44.26만**','**+3.3%**','중독 12 · 상태 이상 12 · 가속 5%'],
        ['09 분광기 +3 · 95딥','146.01 / 42.45만','+4.9%','독 폭발만 26 → 27 · 마나 55 → 59']])
    body += '<p>05~08은 연 날리기 옆 Dragon Vessel(15438)을 교체해 플라스크 생명력 회복 12%를 잃습니다. 09는 기존 분광기(32671)만 교체합니다. 03 기준 개별 비교이며 판매 회수액은 제외했습니다. 우물의 심장과 Spirit Star는 유지합니다.</p>'
    body += '<h3 id="passive98"><span id="ascendancy"></span>다음 패시브 · 초기화 없이 두 점</h3><p>03에서 97레벨에 62841(회피와 최대 보호막 각각 12% 증가)을 찍으면 보호막 2,249, 회피 10,053입니다. 98레벨에 53941(Shimmering)로 보호막 재충전 시작 10% 가속과 보호막 보유 중 이속 3%를 챙깁니다. Loadouts 10과 11로 확인하세요.</p>'
    body += '<p id="farm-gems">독 폭발 26 · 종양 24 · 각 21/20 젬과 5홈. 호신부와 지도 필터는 <a href="field.html">실전 수첩</a>에 있습니다.</p>'
    body += '<details><summary>측정 조건과 해석</summary><p>닌자 DOT 2.3M은 프로필 표시값입니다. 위 표는 PoB에서 최근 피격, 격노 30, 적 4중독과 위축 10중첩, 호신부 발동 제외 조건을 맞췄습니다. 독 폭발과 종양 중독 DPS는 합산하지 않습니다. 적 위축 5/0중첩은 설정 02/03에서 비교하세요. 회피는 최근 피격 조건에 따라 닌자와 다릅니다. 최대 피격량은 감전이나 지도 옵션에 따라 달라질 수 있습니다.</p></details>'
    return panel('gear','생존 보강 · 화살통 유지',body,anchor='farm-plan') + '<details><summary>이전 기록 · 94레벨 트리와 타락 활 8종</summary>' + archived_94() + '</details>'


def archived_94():
    body = '<h3 id="pob94">PoB 하나에서 트리와 활 비교</h3>'
    body += '<div class="jumps"><a href="AllPaths.txt">통합 PoB 코드</a><a download href="AllPaths.xml">통합 XML ↓</a><a href="#old-passive98">회수 순서</a><a href="#farm-bow">활 8종 비교</a></div>'
    body += '<p>처음 한 번만 가져옵니다. <b>Tree</b>의 트리 목록에서 01 현재 → 04 추천 → 05 성장 순으로 선택하세요. 레벨은 Auto로 두면 포인트에 맞춰 바뀌고, 분광기는 네 번째 홈과 함께 적용됩니다. <b>Items</b>에서 활을 따로 고릅니다. <b>Loadouts</b>에서 트리를 고르면 현재 활과 설정 01로 돌아갑니다.</p>'
    body += note('파밍 추천은 Tree 04 + Items 01입니다. 20딥으로 분광기를 추가하고 지금 활을 먼저 써보세요. 이후 희귀·보스가 느리면 Items 03, 일반 몹까지 전반적으로 올리려면 02 또는 05를 비교하세요.')
    body += '<h3>94레벨 · 낮은 역치와 분광기를 함께 쓰면</h3>'
    body += table([['트리 · 현재 활', '독 폭발 / 종양 중독 DPS', '1회 마나 · 독 폭발 / 종양', '추천 상황'],
        ['01 현재', '94.22만 / 31.35만', '62 / 95', '우물의 심장과 기존 희귀 주얼 2개'],
        ['02 낮은 역치만', '101.99만 / 34.27만', '62 / 95', '골드만 써서 추가 화살 체감 확인'],
        ['03 낮은 역치 + 마나', '93.94만 / 31.56만', '47 / 73', '04 구입 직전 시험용 · 보호막 1,545'],
        ['**04 낮은 역치 + 분광기**', '**103.50만 / 31.56만**', '**55 / 73**', '첫 중독 강화 · 회피 9,951 · 보호막 1,485'],
        ['09 분광기만', '106.33만 / 32.42만', '55 / 73', '한 대상을 오래 때릴 때 · 실명의 타격 유지']])
    body += '<p>이전 계획은 지속딜과 마나를 우선해 공용 4점으로 분광기 홈을 먼저 열었습니다. 04에서는 활 전용 포인트도 옮겨 낮은 역치까지 찍습니다. 09보다 4중독 DPS는 2.7% 낮고 중독 지속시간은 3.59 → 3.47초입니다. 대신 새 무리에 강한 첫 중독을 넣을 수 있습니다.</p>'
    body += '<p><b>낮은 역치의 60%는 중독되지 않은 대상에게 적용되는 강도 증가</b>입니다. 다른 강도 증가와 합산됩니다. 설정 02에서 04 트리의 마지막 노드 42959만 껐다 켜면 조건부 중독 DPS 추정치가 약 16.1% 오릅니다. 독이 유지되는 보스에게 반복 적용되지 않으며, 가스가 먼저 중독시키면 뒤따르는 독 폭발에는 적용되지 않습니다. 새 무리에는 독 폭발부터 사용하세요.</p>'
    body += '<details><summary>수치 해석 · 첫 중독, 지속딜과 닌자 DOT</summary><p>PoB 0.26.0 설정 01에서 적 중독 4개, 격노 30, 위축 10, 낮은 생명력, 최근 피격, 적 카오스 저항 0%로 통일했습니다. 호신부 발동은 제외했습니다. 종양은 폭발 기준이며 두 중독 수치는 합산하지 않습니다. 추가 투사체에 따른 맵 커버와 종양 수 차이도 별도입니다.</p><p>설정 02는 일반 적, 위축 없음, 중독되지 않은 조건에서 비교합니다. 표시값에는 PoB의 중첩 추정이 들어가므로 첫 한 발의 실제 피해로 읽지 마세요. 설정 03 자동은 낮은 역치가 지속 적용된 것처럼 잡힐 수 있습니다. 설정 04는 일반 적 4중독 비교입니다. 닌자 1.4M과 표의 숫자는 서로 다른 조건입니다.</p></details>'
    body += passive_path()
    body += bow_options()
    body += '<h3 id="old-farm-jewels">주얼 · 3개 유지 후 분광기 추가</h3><p>중첩되는 독소 쪽 우물의 심장(33989)으로 원소 상한 76%를 유지합니다. Spirit Star와 Dragon Vessel도 두고 32671에 <b>독 폭발 화살 전용 +2 믿음의 분광기</b>를 넣으세요. 현재 트리에서 Dragon Vessel을 빼면 종양 29.65만, 독 폭발 마나 72가 되고 플라스크 회복 12%도 잃습니다. 기존 희귀 주얼의 소폭 개선은 활 이후로 미룹니다.</p>'
    body += '<h3 id="old-farm-gems">젬과 호신부 · 구매 완료</h3><p>독 폭발과 종양은 모두 기본 20 + 타락 1 + 장비 3으로 24레벨, 퀄리티 20%, 보조 5홈입니다. 종양은 범위 집중, 가스와 절망은 지속시간 연장 II 유지. 태동하는 희망 · 돌 · 도끼의 추락을 사용 중입니다. 출혈 맵과 통과의례는 <a href="field.html#charms">실전 수첩</a>에서 비교하세요.</p>'
    return panel('bow','다음 투자 · 낮은 역치와 분광기',body,anchor='old-plan94') + '<details><summary>이전 기록 · 격노 전환과 보조젬 비교</summary>' + rage_archive() + '</details>'


def passive_path():
    cohort = 'https://poe.ninja/poe2/builds/conquerorsofwraeclast'
    query = '?class=Acolyte+of+Chayula&skills=Poisonburst+Arrow%2CToxic+Growth&items=Voltaxic+Rift%2CCoward%27s+Legacy&spiritgems=Eternal+Rage&min-level=95&sort=dps'
    body = '<h3 id="old-passive98">트리 01 → 04 · 94레벨 초기화 순서</h3>'
    body += note('현재 01에서 바로 바꾸는 순서입니다. 02와 03은 독립적인 시험안입니다. 먼저 02로 사냥해 봤다면 01로 돌린 뒤 아래 순서로 진행하세요. 03에서 04는 마지막 1점만 바꿉니다.')
    body += table([['순서', '회수하거나 찍을 노드 · PoB ID', '주의점'],
        ['① 공용 4점 회수', '빠른 손가락 33542 → 32319 → 57615 → 52800', '민첩 48773 유지. 추가 투사체 초과 확률 50%p 상실. 세스케 확정 +1과 갈래 유지'],
        ['② 활 Ⅰ 4점 회수', '실명의 타격 20916 → 53698 → 46782, 중독 지속시간 8% 9703', '공격 피해 증가 합계 40%와 일부 기절·실명 효과 감소. 2500에서 6030으로 연결되므로 중독 면역 2134는 유지'],
        ['③ 활 Ⅰ 경로 교체', '35644 옆 45193을 먼저 찍고 33815 회수', '지속시간 8% → 중독 피해 가속 5%. 4083과 망가뜨리는 독소 43677 유지'],
        ['④ 공용 1점을 활로 이동', '작용이 빠른 독소 55를 공용에서 회수 → 같은 55를 활 Ⅰ로 재할당', '활에서 피해 가속 12% 유지. 공용 5점과 활 3점 사용 가능'],
        ['⑤ 낮은 역치', '26598 옆 14658은 **공용 민첩**. 그 뒤 22517 → 59644 → 42959는 **활 Ⅰ**', '중독 강도 10% 두 개를 통과. 무기 Ⅱ의 절망 경로는 그대로'],
        ['⑥ 마나와 분광기', '11604에서 **공용** 29408 → 31888 → 보수적인 시전 34300 → 홈 32671', '마나 소모 효율 31% 증가. 분광기 구매 전에는 홈 대신 56045 옆 62841로 03 시험']])
    body += '<p>확인값은 활 Ⅰ 24점 · 지팡이 Ⅱ 24점, 힘 105 · 민첩 171 · 지능 127, 요구치 103 / 163 / 126, 정신력 202/207입니다. 화살이 줄어 맵 정리가 불편하면 빠른 손가락을 유지하고 95~98에 마나와 홈을 추가하는 11로 가세요.</p>'
    body += '<details><summary>02만 가볍게 시험하거나 09로 보스에 집중할 때</summary><p>둘 다 ①을 먼저 합니다. 활 Ⅰ의 43677을 잠시 회수하고 45193을 찍은 뒤 33815를 회수하고 43677을 복구합니다. 02는 ⑤의 네 노드를 모두 공용으로 찍습니다. 09는 ⑥만 공용으로 찍습니다. 두 경우 모두 실명의 타격, 9703과 공용 55를 유지합니다.</p></details>'
    body += '<h3>95~100레벨 · 04에서 출발</h3>'
    body += table([['트리', '추가 공용 포인트', '현재 활 · 독 폭발 / 종양'],
        ['05 · 96 공격', '60505에서 19808 → 끔찍한 상처 30695. 상태 이상에 걸린 적 명중 강화', '110.82만 / 33.79만'],
        ['06 · 98 공격', '05에서 21746 옆 46782 → 53698을 **공용**으로 복구', '115.26만 / 35.15만'],
        ['07 · 98 방어', '04에서 48773 옆 44776 → 14539 → 38728 → 강화 반사신경 51707', '103.50만 / 31.56만 · 회피 11,255, 튕겨내기 평점 3,489'],
        ['08 · 100 균형', '07에 끔찍한 상처 2점 추가. 06에서는 53698과 46782를 회수하고 강화 반사신경 4점', '110.82만 / 33.79만 · 방어 경로 유지']])
    body += '<details><summary>이전 PoB 10개는 어디서 보나</summary><p>현재 01 · 낮은 역치 02 · 분광기 09 · 마나와 보호막 10 · 빠른 손가락 유지 11 · 98 공용 낮은 역치 12 · 98 강화 반사신경 13 · 98 상처와 일렁임 14 · 100 상처와 반사신경 15입니다. 이전 3홈 전환안은 Tree 09 + Items 08입니다.</p></details>'
    body += '<details><summary>상위 20명은 어떻게 찍었나 · 채택 수와 비교 대상</summary><p>12월 20일 닌자에서 95레벨 이상 차율라 중 전도성 균열 · 겁쟁이의 유물 · 영원한 격노 · 독 폭발 · 종양을 함께 쓰는 59명을 찾았습니다. 표시 DPS 순 상위 20명의 공용과 활 세트를 확인했습니다. 무기 Ⅱ 전용 노드는 제외했습니다.</p>'
    body += table([['선택', '20명 중', '해석'],
        ['중독 가속 45193 / 지속시간 33815', '20 / 0', '기존 연결을 유지하고 1점 교체 가능'],
        ['낮은 역치 / 빠른 손가락', '20 / 2', '희귀 회피 갑옷 4명도 각각 4 / 0. 낮은 역치와 투사체 수를 직접 비교'],
        ['보수적인 시전 / 주얼 홈 32671', '10 / 10', '독 폭발 +2 분광기 17명 · 주얼 4개 이상 11명'],
        ['끔찍한 상처 / 강화 반사신경 / 일렁임', '13 / 7 / 5', '명중 피해와 방어를 목표에 맞춰 선택'],
        ['모리오르 인빅투스 / 3홈 활', '16 / 11', '갑옷을 그대로 따라 바꾸면 정신력과 능력치 재조정 필요']])
    body += '<p>CHAYUTWO는 희귀 회피 갑옷에 보수적인 시전과 네 번째 홈을, PurpleToad는 강화 반사신경과 일렁임을 사용했습니다. 현재 갑옷의 정신력 48 · 민첩 27 · 화염 31% · 냉기 12%와 크라칸을 유지합니다. 표본은 DPS 순이라 생존이나 맵핑 속도 순위로 해석하기 어렵습니다.</p>'
    body += '<div class="jumps">' + external(cohort+query,'닌자 비교군') + external(cohort+'/character/Stonerzlife-2850/CHAYUTWO','CHAYUTWO') + external(cohort+'/character/Peaches-3054/PurpleToad','PurpleToad') + external('https://poe2db.tw/kr/Low_Tolerance','낮은 역치') + external('https://poe2db.tw/kr/Quick_Fingers','빠른 손가락') + '</div></details>'
    return body


def bow_options():
    body = '<h3 id="farm-bow">전도성 균열 · 고수치 타락 2홈과 3홈</h3>'
    body += '<p>'+ external('https://poe.ninja/poe2/builds/conquerorsofwraeclast/character/modybless-5506/Blessu_Chayula','Blessu_Chayula') + '는 96레벨에 낮은 역치와 분광기 +2를 함께 썼습니다. 활은 2홈 번개 1~590, 공속 10%, 전환 120%, 세스케와 스룰다나입니다. 모리오르 인빅투스와 주얼 5개를 쓰는 캐릭터라 여기서는 활만 옮겨 비교했습니다.</p>'
    body += table([['Items · 번개 최대 / 공속', '즉시 구입', 'Tree 04 · 희귀·고유 독 폭발', '판단'],
        ['01 · 현재 2홈 497 / 14%', '보유', '103.50만 · 2.055회/초', '세스케와 스룰다나 유지'],
        ['**02 · 3홈 497 / 12% 타카티**', '**25딥**', '110.45만 · +6.7%', '중독 강도 25% · 일반 적도 적용'],
        ['**03 · 3홈 497 / 13% 페룰**', '**30딥**', '**114.59만 · +10.7%**', '희귀·고유 상대 공격 피해 50% 증가 · 일반 적은 효과 없음'],
        ['04 · 3홈 495 / 12% 페누무스', '25딥', '108.30만 · +4.6%', '추가 카오스 13% · 같은 가격이면 02'],
        ['**05 · 2홈 590 / 9% 전환 117%**', '**48딥**', '**113.27만 · +9.4%**', '일반 적도 적용 · 1.965회/초'],
        ['06 · 2홈 590 / 10% 전환 120%', '125딥', '113.27만 · +9.4%', '링크와 같은 수치 · 1.980회/초. 05 대비 가격 부담'],
        ['07 · 2홈 572 / 15% 전환 104%', '100딥', '111.38만 · +7.6%', '2.070회/초 · 공속 중시'],
        ['08 · 3홈 480 / 15% 타카티', '직전 14딥', '108.55만 · +4.9%', '이번 검색에서 같은 조건을 확인하지 못함']])
    body += '<p>분광기까지 합치면 <b>범용 45딥, 희귀·보스 50딥, 번개 590 범용 68딥</b>입니다. 일반 몹이 이미 한 번에 죽는다면 03을 우선합니다. 일반 적 설정 04에서 독 폭발은 현재와 페룰 모두 85.20만, 타카티 90.93만, 590/9% 93.25만입니다. 공속이 느려지면 중첩과 이동 사격 체감도 달라집니다.</p>'
    body += '<p>일반·희귀 모두 세스케 추가 화살 1개와 스룰다나 중독 한도 +1 및 피해 10% 감속을 확인하세요. 타락으로 전환이 100%를 넘어도 같은 590/10%에서 100%와 120%의 PoB 중독 DPS는 같았습니다. 거래소의 번개 추가 필터는 평균값이므로 활의 실제 옵션과 룬을 각각 대조하세요.</p>'
    body += '<details><summary>현재 트리에서 활만 바꾸는 경우</summary><p>트리 01 고정 시 현재 94.22만 → 타카티 100.91만 / 페룰 103.52만 / 590 타락 103.12만입니다. 4중독 고정은 공속의 영향을 작게 표시합니다. 04에서 낮은 역치의 조건부 노드만 빼고 자동 중첩을 추정하면 590/9% 152.52만, 590/10% 153.03만, 572/15% 153.27만으로 차이가 작습니다.</p></details>'
    body += '<div class="jumps">'+external('https://poe2db.tw/kr/Farruls_Rune_of_the_Hunt','페룰의 사냥의 룬') + external('https://poe2db.tw/kr/Fenumus_Rune_of_Agony','페누무스의 괴로움의 룬') + '</div>'
    return body


def rage_archive():
    cohort = 'https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula&skills=Poisonburst+Arrow%2CToxic+Growth&items=Voltaxic+Rift%2CCoward%27s+Legacy&spiritgems=Eternal+Rage'
    common = '&linkedgems-Poisonburst%20Arrow=Fork%2CTacati%27s+Ire%2CExecute+III%2CDeadly+Poison+II'
    suffix = '&min-level=90&sort=dps'
    body = '<div class="jumps"><a href="RageLive-93.txt">93 동기화 재현</a><a href="RageSetup-93.txt">93 추천 PoB</a><a download href="RageSetup-93.xml">93 XML</a><a href="RageSetup-96.txt">96 성장 PoB</a><a download href="RageSetup-96.xml">96 XML</a></div>'
    body += '<h3 id="ragebow">1 · 활부터 확인하고 독 폭발 변경</h3>'
    body += '<p>닌자에는 세스케와 타카티 영혼 핵이 있었습니다. 세스케의 추가 화살을 남기고 <b>활의 타카티 영혼 핵만 스룰다나의 우상</b>으로 교체하세요. 우상이 이미 있으면 이 단계는 건너뜁니다. 장화의 영혼 핵은 유지합니다.</p>'
    body += '<p>독 폭발 화살 20/14에서 <b>격화되는 중독 → 타카티의 진노</b>. 치명적인 중독 II · 갈래 · 처형 III · 고통 격화 II는 유지합니다. 타카티는 격노 1당 중독 피해를 2% 더 빠르게 줍니다. 지속시간도 짧아지므로 끊기지 않게 다시 맞히세요.</p>'
    body += table([['독 폭발 · 로컬 PoB','격노 15','격노 30','최대 중독'],
        ['동기화 당시 영혼 핵 · 기존 젬','85.79만','96.98만','4'],
        ['우상만 교체','92.40만','104.46만','5'],
        ['01 · 격화되는 중독 대신 타카티','98.25만','122.65만','4'],
        ['04 · 고통 격화 II 대신 타카티','86.79만','107.27만','5'],
        ['03 · 갈래 대신 타카티','102.53만','125.07만','5']])
    body += '<p>격노 30에서 01은 우상만 쓸 때보다 약 17.4%, 교체 전보다 약 26.5% 높습니다. 03은 01보다 약 2% 높지만 맵핑에서 갈래를 잃고 한 번 더 맞혀야 합니다. 01을 기본으로 쓰세요. 격노가 8 미만이면 우상만 바꾼 쪽이 더 높을 수 있습니다.</p>'
    body += '<p>12월 19일 닌자 표시는 1.1M입니다. 위 표는 별도 PoB 0.26.0에서 독 폭발의 폭발 부분만 비교했습니다. 낮은 생명력 · 위축 10 · 연속 명중 기준이며 전체 보스 DPS에 해당하지 않습니다.</p>'
    body += '<h3 id="growth93">2 · 맹독성 종양은 아라칼리 유지</h3>'
    body += '<p><b>처형 III · 치명적인 중독 II · 범위 집중 · 긴 퓨즈 II · 아라칼리의 욕망</b>. 01에서는 종양의 격화되는 중독만 범위 집중으로 바꿉니다. 새 혈통 젬은 필요 없습니다.</p>'
    body += '<p>아라칼리는 적에게 이미 걸린 중독 하나당 명중 피해를 8% 증폭합니다. 4개면 32%, 5개부터 최대 40%입니다. 농포가 자체적으로 흡수한 중독은 농포 성장에 쓰입니다. 두 효과를 따로 보세요.</p>'
    body += '<p>격노 30 · 적 중독 4개로 고정하고 PoB의 Explosion을 선택하면 평균 명중 피해가 14,810 → 19,306으로 오릅니다. 범위 집중은 농포가 떨어지는 범위와 폭발 반경을 함께 줄입니다. 한곳에 서는 보스에게 먼저 시험하고, 움직이는 희귀를 자주 빗맞히면 02의 기존 연결로 돌아가세요. 실제 겹치는 폭발 수와 농포 성장량은 달라집니다.</p>'
    body += '<h3 id="rotation93">3 · 보스와 단단한 희귀</h3><p>보스는 Ⅱ 절망 → Ⅰ 가스 화살 → 구름 위에 종양 1~2회 → 독 폭발 연사. 농포가 터질 때 적에게 중독이 쌓여 있도록 합니다. 빨리 터지는 상대라면 독 폭발을 먼저 몇 발 맞히세요. 일반 무리는 갈래와 전령으로 정리합니다.</p>'
    body += '<p>가스 화살은 현재 4개 보조를 유지하세요. 구름을 자주 다시 깔아야 하면 범위 확대 II 대신 지속시간 연장 II를 시험합니다. 5번째 홈이 있으면 둘 다 사용해도 됩니다. 혼의 춤, 무희, 전령, 아콘과 절망의 연결은 유지합니다.</p>'
    body += '<details><summary>비슷한 장비의 닌자 빌더들은 어떻게 쓰나</summary>'
    body += '<p>12월 19일 · 레벨 90 이상 차율라, 전도성 균열, 겁쟁이의 유물, 영원한 격노, 독 폭발과 종양을 같이 쓰는 182명. 독 폭발에 타카티 95%, 종양에 범위 집중 86%, 아라칼리 73%, 긴 퓨즈 II 90%입니다.</p>'
    body += '<p>독 폭발에 갈래·타카티·처형 III·치명적인 중독 II를 고정한 116명은 고통 격화 II 42%, 격화되는 중독 41%입니다. 이 중 가스 화살도 쓰는 100명은 가스에 지속시간 연장 II 70%, 범위 확대 II 37%였습니다.</p>'
    body += '<div class="jumps">' + external(cohort+suffix,'동일 장비 182명') + external(cohort+common+suffix,'독 폭발 4홈 고정') + external('https://poe2db.tw/us/Toxic_Growth','농포 기제') + '</div></details>'
    body += '<p>추천 PoB의 Skills에서 01 기본, 02 종양 원복, 03 보스 전용, 04 고통 격화 제외를 비교하세요. 동기화 재현 파일은 기존 PoB에 닌자 변경 사항을 반영했습니다.</p>'
    return panel('bow','격노 독활 · 보조젬 교체 순서',body,anchor='supports93') + '<details><summary>이전 기록 · 전환 전 목걸이, 반지와 패시브 9개</summary>' + previous_plan() + '</details>'


def home():
    dashboard = f'<div class="grid">{vitals()}{shopping()}</div>'
    gear = table([['부위', '장착 옵션', '확인 사항'], *c['equipment']])
    body = f'<p>{e(c["plan"])}</p>{note(c["tip"])}{gear}'
    gems = panel('gem', '닌자 장착 젬 · 96레벨', table([['스킬', '기록 당시 연결', '사용법'], *c['gems']]), more('#farm-gems','젬 진행 상황'), 'gems')
    lead = panel('target', '96레벨 · 격노 미트와 마난 룬 장착', '<p><b>닌자 독 폭발 DOT 2.3M</b> · 이중 타락 3홈 전도성 균열, 낮은 역치와 분광기 +2 적용 완료. 혼백 창은 유지하고 장화와 투구로 생존을 보강합니다.</p><div class="jumps"><a href="#current-shop">거래소</a><a href="#farm-plan">6딥 방어구 비교</a><a href="Live-96.txt">통합 PoB 코드</a><a href="Live-96.xml" download>XML ↓</a><a href="#passive98">97~98레벨</a><a href="#farm-jewels">다음 주얼</a><a href="#equipment">장착 장비</a><a href="#gems">현재 젬</a><a href="farm.html">파밍 일지</a></div>')
    return layout('bow-index', lead + dashboard + mapping_plan() + panel('gear', '닌자 장비 · 96레벨', body, more('trade.html','거래소'), 'equipment') + gems)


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
    <p>새 장비에서 얻는 저항과 잃는 저항의 차이를 입력하세요. 예를 들어 번개 32% 장갑을 빼면 −32입니다.</p>
    <div class="fields">{"".join(f'<label>{name} 변화 (%p)<input type="number" name="{key}" value="0" step="1"></label>' for key, name in RESISTS[:3])}</div>
    <div class="calc-bottom"><output aria-live="polite">{labels}</output><button type="reset">초기화</button></div>
    </form>'''
    before = ' / '.join(map(str, c['uncapped'][:3]))
    msg = f'현재 상한 전 · 화염 / 냉기 / 번개 {before}%. ' + c['resistNote']
    return panel('compare', '장비 교체 후 저항 계산', note(msg) + calc, anchor='estimate')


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


def trade():
    active = c['priorities']
    body = shopping() + mapping_plan() + estimator()
    body += '<details id="archive"><summary>구매 완료 · 보류 항목과 활 제작 기록</summary><p>구매 당시 조건입니다. 현재 능력치와 저항에 맞춰 다시 계산하세요.</p>'
    body += ''.join(trade_panel(g) for g in s.trades if g['id'] not in active)
    body += bow_craft() + '</details>'
    body += f'<div class="guide">{more("history.html#old-trade","Lv. 60 과거 거래 검색")}</div>'
    return layout('bow-trade', body, '정복자 일반 리그 · 즉시 구입 · 낮은 가격순')


def build_comparison():
    parts = s.builds.split('### ')[1:]
    options = ''
    for block in parts:
        heading, text = block.strip().split('\n', 1)
        content = ''.join(f'<p>{inline(line.removeprefix("- "))}</p>'
                          for line in text.splitlines() if line)
        options += f'<details><summary>{e(heading)}</summary>{content}</details>'
    body = mapping_plan() + '<details><summary>이전 기록 · 격노와 저주 대응</summary>' + progression() + upgrades() + '</details>'
    body += '<details><summary>12월 17일 · 이전 장비 가정과 격노 실험</summary>' + million_plan() + '</details>'
    body += '<details><summary>12월 16일 · 극한타격 적용 전 비교</summary>' + lowlife_plan() + '</details>'
    body += '<details><summary>교체 전 기록 · 당시 장비 기준 견적과 젬, 전도성 균열과 원죄 비교</summary>' + coward_plan() + budget_plan() + gem_plan() + rift_plan() + '</details>'
    body += panel('book', '시즌 초 세 빌드', note('2026년 12월 13일 초기 조사입니다. 능력치와 시세는 당시 기준입니다.') +
                  f'<p>{inline(s.builds.splitlines()[2])}</p>' + table(s.comparisons) + options)
    return layout('bow-builds', body, '현재 독활의 다음 투자와 시즌 초 빌드 비교를 함께 봅니다.')


def history():
    timeline = ''
    for date, stage, change, reason in reversed(s.changes[1:]):
        when = '2026.12.13' if date == '12/13' else date
        timeline += f'''<li><small>{e(when)} KST</small><div><h3>{e(stage)}</h3>
            <p>{e(change)}</p><p>{e(reason)}</p></div></li>'''
    body = archive_menu() + panel('date', '시즌 변경 내역', f'<ol class="timeline">{timeline}</ol>')
    now = [f'{c[k]:,}' for k in ('life', 'es')] + [f'{c["evasion"]:,}']
    now += [' / '.join(str(min(c['chaosCap'] if i == 3 else c['cap'], n)) for i, n in enumerate(c['uncapped'])) + '%',
            f"{c['str']} / {c['dex']} / {c['int']}", f"{c['mana']} / {c['spirit']}"]
    body += panel('compare', '덫에서 독활까지', table([['항목', 'Lv. 60', 'Lv. 61', f"Lv. {c['level']} · 아콘 · 회피 갑옷"],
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
