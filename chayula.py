"""Live curse build. Bow and conversion snapshots are linked only from history."""
from html import escape
import json
from pages import layout, panel, table, more, note, icon, RESISTS
from season import character as c, external, read
from doedre import URLS, ORDER
from field import waystones
import despair

RINGS = read('rings')
URL = {**URLS, **RINGS}
POB = 'EW40-Rings-96-100'
NINJA = 'https://poe.ninja/poe2/economy/conquerorsofwraeclast/'
TOOLS = ('sapphire','lavi','imminent','potency','bene','ard','fitted','rareEW','double','es1200')
SHOP = tuple(RINGS) + TOOLS + ORDER
PRESETS = [
    ('현재', [52,45,8], [10,45,50]),
    ('4딥 증오의 매듭', [41,52,10], [10,45,50]),
    ('1딥 최면의 눈', [38,49,11], [10,45,50]),
    ('최면의 눈 + 으스스한 장악', [38,49,11], [9,53,54]),
    ('폭풍 유지 + 으스스한 장악', [43,28,30], [9,53,54]),
    ('불안의 손가락 복제', [42,39,49], [42,39,49]),
    ('크라켄의 장악 복제', [24,37,36], [24,37,36]),
]


def link(k, title):
    return f'[{title} ↗]({URL[k]})'


def buttons(keys):
    return '<div class="jumps">' + ''.join(external(URL[k], label + ' ↗') for k, label in keys) + '</div>'


def pob():
    return f'<a href="{POB}.txt" target="_blank" rel="noopener">PoB 코드 ↗</a><a href="{POB}.xml" download>XML ↓</a>'


def home():
    return despair.home()


def calculator():
    data = escape(json.dumps(PRESETS,ensure_ascii=False),quote=True)
    opts = ''.join(f'<option value="{i}">{title}</option>' for i,(title,*_) in enumerate(PRESETS))
    raw = [n-a-b for n,a,b in zip(c['uncapped'],c['resA'],c['resB'])]
    fields = ''.join('<div class="fields">' + ''.join(f'<label>{slot} · {name}<input type="number" min="-100" max="300" step="1" required value="{v}"></label>' for name,v in zip(('화염','냉기','번개'),arr)) + '</div>' for slot,arr in [('A',c['resA']),('B',c['resB'])])
    return f"""<p>두 반지를 뺀 추정치는 화염 30 / 냉기 5 / 번개 20%. 고정 옵션과 모든 원소 저항을 포함한 부위별 총합을 입력한다. 두 방패의 번개 +22% 유지 기준이다.</p>
        <form id="rings" hidden data-presets="{data}" data-base="{','.join(map(str,raw))}" data-caps="76,78,77">
        <select aria-label="반지 조합">{opts}</select> <label><input type="checkbox"> A를 칼란드라로 복제</label>
        {fields}<output aria-live="polite"></output><button type="reset">실착으로 초기화</button></form>"""


def trade():
    body = panel('gear','반지 · 카카오 즉시 구입',table([
        ('검색','12/24 새벽 관찰가','매물 구분과 구매 순서'),
        (link('health','A · 생명력과 재생'),'**증오의 매듭 4딥** / 최면의 눈 1딥','분광 반지 생명력 139 · 카오스 36 · 마나 재생 64. 대안은 루비 반지 102 · 37 · 68. 둘 중 하나를 사고 B는 유지한다.'),
        (link('rightCast','B · 시전 속도'),'**으스스한 장악 17딥**','분광 반지 생명력 135 · 시전 15 · 카오스 40 · 모든 원소 9 · 냉기 52 · 번개 45. 냉기 20퀄 상태로 먼저 착용한다. 최저가 2딥 제품은 새 A와 함께 쓰면 화염 부족.'),
        (link('speed','A · 시전 속도'),'폭풍 유지 35딥','사파이어 반지 생명력 135 · 시전 18 · 카오스 48 · 냉기 28 · 화염 43 · 번개 30. 카오스 20퀄 완료. 기존 B를 써도 냉기는 상한에 딱 맞는다.'),
        (link('both','A · 주문과 카오스'),'불안의 손가락 61딥부터','주문 피해와 카오스 피해 합 55 이상. 마나와 생명력은 별도다. 단일 옵션이 충분히 크면 한 줄만으로도 검색될 수 있다.'),
        (link('kalandra','칼란드라의 손길'),'52딥 · 원본 별도','반대쪽 반지를 투영한다. 아래 원본 1개와 조합한다. 원본에만 기폭제를 쓴다.'),
        (link('copy','복제용 · 공격'),'불안의 손가락 61딥','루비 반지 주문 29 · 카오스 34 · 저항 42/39/49. 마나 재생과 생명력이 모두 없다.'),
        (link('defcopy','복제용 · 생존'),'크라켄의 장악 20딥','루비 반지 생명력 132 · 카오스 32 · 마나 재생 67 · 저항 24/37/36. 한 발 피해는 기존 두 개 퀄작보다 낮다.'),
    ]),more('builds.html#rings','성능 비교'),anchor='old-shop')
    body += note('가격은 12/24 새벽 조회 기준이며 판매되면 이름이 보이지 않을 수 있다. 수치는 필터 하한과 다르므로 직접 대조한다. A만 교체할 때 필요한 최소 화/냉/번은 36/28/7, B만 교체하면 0/28/49, 두 칸 복제 원본은 23/37/29다.')
    body += panel('chart','반지 저항 계산기',calculator(),anchor='estimate')
    body += panel('gem','기폭제 · 화폐 교환소',table([
        ('기폭제 선택','0 → 20퀄 예상 비용','선택'),
        ('차율라의 기폭제','40개 약 33카 · 1.33딥','카오스 피해 35 → 42, 36 → 43. 증오의 매듭은 36 → 43. 유지할 반지에만 사용.'),
        ('신경 기폭제','40개 약 15카 · 0.62딥','재생 68 → 81, 66 → 79. 마나 부족이 재발하면 선택.'),
        ('쇳소리 기폭제','20개 약 56카 · 2.24딥','시전 속도나 주문 피해가 큰 원본용. 현재 두 반지는 해당 옵션이 없다.'),
    ])+note('희귀 반지 한 개당 1%씩 20개 가정. 1딥 약 25카. 종류를 바꾸면 기존 퀄리티 효과가 사라진다. 으스스한 장악은 냉기 저항 단일 옵션 52 → 약 44를 반영하고 카오스 48을 목표로 한다. 타락·복제 여부와 거래 직전 환율을 확인한다.'),external(NINJA+'breach-catalyst','기폭제 시세 ↗'))
    old = buttons(zip(TOOLS,['회복 주얼','라비앙가','닥쳐오는 멸망','잔류물 효력','자애','아르듀라','완성 마법봉','대체 마법봉','장갑 2룬','고보호막 갑옷'],strict=True))
    names = ['최정점','원소 약화','저주난자','태양분열자 · 지능 전환','갑옷','우물의 심장','허리띠','냉기 반지','저항 반지','장화','장갑','위축 주얼','효율 투구','21 젬','무기','처치 회복','군주 방어','군주 대안','화염꽃']
    old += '<details><summary>전환 당시 부위별 검색</summary>'+buttons(zip(ORDER[:19],names,strict=True))+'</details>'
    old += '<details><summary>장기 목표 · 절망 40</summary>'+buttons(zip(ORDER[19:],['최정점 +5','절망 21','카오스 +4 주문 +1 마법봉','집중구','목걸이 +4','절망 분광기'],strict=True))+'</details>'
    archive = '<details><summary>12/24 원소 약화 · 과거 반지 비교와 계산기</summary>' + body + panel('star','예비 장비와 당시 목표',old,anchor='later') + '</details>'
    return layout('trade', despair.shopping() + archive, '절망 40 · 장비 3개와 젬 1개, 제작용 저주난자', level=97)



def compare():
    body = panel('compare','반지 교체별 피해와 생존',f'<div class="jumps">{pob()}<a href="trade.html">거래소 검색</a><a href="#old-tree">레벨별 트리</a></div>' + table([
        ('PoB Items · 퀄 포함 비용','한 발 / 현재 대비','생명력 / 초당 마나 재생','PoB DPS'),
        ('01 실착 · 0딥','49.53만','1,492 / 143.5','317.0만'),
        ('02 기존 둘 차율라 · 1.33딥','50.41만 / +1.8%','1,492 / 143.5','322.6만'),
        ('03 최면의 눈 + 기존 B · 2.33딥','50.54만 / +2.0%','1,599 / 143.5','323.4만'),
        ('**04 증오의 매듭 + 기존 B · 5.33딥**','**50.48만 / +1.9%**','**1,638 / 142.1**','323.0만'),
        ('05 폭풍 유지 + 기존 B · 35.67딥','50.79만 / +2.5%','1,634 / 120.4','361.6만'),
        ('06 최면의 눈 + 으스스한 장악 · 19.33딥','50.85만 / +2.7%','1,601 / 121.1','356.0만'),
        ('07 폭풍 유지 + 으스스한 장악 · 52.67딥','51.11만 / +3.2%','1,636 / 98.0','394.5만'),
        ('08 불안의 손가락 복제 · 113.67딥','53.76만 / +8.5%','1,352 / 98.0','344.0만'),
        ('09 크라켄의 장악 복제 · 72.67딥','49.84만 / +0.6%','1,630 / 143.5','319.0만'),
        ('10 기존 둘 신경 · 0.62딥','49.53만 / 동일','1,492 / 152.3','317.0만'),
        ('11 증오의 매듭 + 으스스한 장악 · 22.33딥','50.79만 / +2.5%','1,640 / 119.7','355.5만'),
        ('12 최면의 눈 + 으스스한 장악 냉기 유지 · 18.67딥','50.35만 / +1.7%','1,601 / 121.1','352.4만'),
    ]) + note('추천은 04. A부터 바꾸고 기존 B를 유지하면 생명력이 약 146 오른다. 회피 182가 빠지고 화염 여유는 5%p다. 시전 속도가 필요하면 11을 시험한다. 반지 2개를 동시에 바꾸면 초당 자연 재생이 내려가므로 기존 B를 보관한다. 04와 02의 한 발 차이는 약 0.13%라 4딥을 쓰는 주된 이유는 생명력이다.'),anchor='rings')
    body += panel('target','시전 속도와 한 발 피해',table([
        ('비교','현재 → 변경','해석'),
        ('한 번 깔고 이동','07은 초당 시전 2.71 → 3.19회','표기 DPS는 24.5% 늘어도 한 발은 +3.2%. 지대가 두 곳까지라 실제 맵핑 이득은 작을 수 있다.'),
        ('칼란드라','08은 생명력 −140 · 재생 −45.5/초','한 발 최대로 밀 때의 선택. 기존 A를 복제하면 번개 36%, B를 복제하면 화염 50%라 두 반지 모두 원본으로 쓰기 어렵다. 재생 수치는 라비앙가 회복 제외. 원소 약화 소모 157과 보스 지속 시전을 먼저 테스트한다.'),
        ('공통 투자','두꺼비는 카오스 주문 피해','원소 약화와 절망 모두 주문·카오스 피해를 활용한다. 원소 플랫과 공격 시 피해는 제외한다. 절망 전환 시 집중구와 목걸이 교체로 저항 조건이 바뀐다.'),
    ]))
    sources = [('FGG-6481/FGGEE','절망 · 마나'),('rel3elz-0061/ReBeL_Chaos','원소 약화 · 희귀도'),('kaqex-6076/JohngoMongo','원소 약화 · 시전')]
    refs = ''.join(external('https://poe.ninja/poe2/builds/conquerorsofwraeclast/character/'+slug, label+' ↗') for slug,label in sources)
    body += panel('star','칼란드라를 쓴 상위 빌더 3명', '<p>도이드리의 파멸 DPS 상위 20명을 실제 연결로 분류했다. 원소 약화 13명 중 2명, 절망 7명 중 1명이 투영했다. 원소 약화 두 사람은 시전·희귀도와 마나 재생에 투자하고 반지 밖에서 원소 저항을 해결했다. 현재 장비는 반지에서 화염 46, 냉기 73, 번개 57 이상이 필요하다.</p><div class="jumps">'+refs+external('https://poe2db.tw/kr/Kalandras_Touch','투영 효과 ↗')+'</div>',external(URL['topEW'],'닌자 순위 ↗'))
    body += panel('star','PoB 비교 기준',note('실착 기준은 Items 01, Tree 96, Skills 1 보스, Config 1 위축 10·화염 10·절망 적용. Skills 2와 Config 6은 화염 5·절망 없는 맵핑. Skills 3·4는 잔류물 효력 대안. 이동은 세트 Ⅱ와 Config 5. 주얼 친화는 수동 적용했다. 평균 명중은 암울한 결과 기준이며 실제 적중 횟수와 멸망 폭발은 별도다.')+
        '<p>PoB 0.26 재구성값은 ES 6,912, 닌자는 7,315다. 절대값보다 교체 차이를 본다. 반지 옵션은 기폭제 반영 후 수치로 넣어 추가 퀄작이 필요 없다. 게임에서 유지 중인 공명은 잔류물 효과가 5초 뒤 적용된다.</p>')
    body += panel('target','96~100레벨 패시브',table([
        ('Tree · 상단 레벨도 변경','공통 포인트 순서','현재 장비 기준'),
        ('96 현재','공통 109 · Ⅰ과 Ⅱ 각 10 · 전직 8','주얼 32671 군주 · 36130 사파이어 · 47055 우물.'),
        ('97 패기','47614 → 3688','최근 4초 내 발동 조건 시 한 발 49.53 → 52.05만.'),
        ('98 → 99 생존 권장','62230 옆 37974 → 2254 옆 15408','최대 ES 15%씩. 두 점 합산 로컬 ES 약 +403.'),
        ('99 공격 대안','생존 두 점 대신 24165 → 9069 → 63668','발동 주문 피해 14%씩. 패기 포함 한 발 53.82만.'),
        ('100 균형','패기 + 생존 두 점 + 9069','한 발 52.94만. 무기별 분기와 능력치는 유지.'),
    ])+'<a href="EW40-Swap-Tree.svg" target="_blank" rel="noopener"><img src="EW40-Swap-Tree.svg" alt="96레벨 세트별 분기와 주얼 위치" style="display:block;width:100%;max-width:820px;margin:16px auto"></a>',external('https://poe2db.tw/kr/Dynamism','패기 ↗'),anchor='old-tree')
    archive = '<details><summary>12/24 원소 약화 · 반지 비교와 예전 PoB</summary>' + body + '</details>'
    return layout('builds', panel('book','97레벨 PoB','<div class="jumps"><a href="Despair40-97.txt" target="_blank" rel="noopener">PoB 코드 ↗</a><a href="Despair40-97.xml" download>XML ↓</a></div>') + despair.checks() + despair.tree() + archive,
                  '절망 40 · 젬 구성 2종 · 전환 전후 트리', level=97)


def field_notes():
    return layout('field', despair.gems() + waystones(curse=True),
                  '세트 Ⅰ 절망 · 세트 Ⅱ 현실 찢기 · 균열 속으로 공통', level=97)


def redirect():
    return """<!doctype html><html lang="ko"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=index.html"><title>빠구리 차율라</title><a href="index.html">현재 캐릭터</a> · <a href="transition.html">전환 기록</a></html>"""
