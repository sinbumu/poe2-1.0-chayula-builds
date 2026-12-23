"""Trading and testing the level 96 Elemental Weakness conversion."""
import base64
import gzip
import json

from pages import external, layout, more, note, panel, table
from season import ROOT

URLS = json.loads((ROOT / 'notes/doedre.json').read_text(encoding='utf-8'))
ORDER = tuple(k for k, v in URLS.items() if '/trade2/' in v)
SEARCH_ORDER = ('shield',) + tuple(k for k in ORDER if k != 'shield')


def search_links():
    links = []
    for key in SEARCH_ORDER:
        url = URLS[key]
        query = json.loads(gzip.decompress(base64.urlsafe_b64decode(url.rsplit('/', 1)[1] + '===')))
        if not url.startswith('https://poe.kakaogames.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/') or (
                query['status']['option'] != 'securable' or not (query.get('type') or query.get('filters'))):
            raise ValueError(f'거래 검색 조건 오류 {key}')
        if key == 'shield':
            base, levels = query['stats']
            assert base == {'type': 'and', 'filters': [{'id': 'rune.stat_2913012734', 'value': {'min': 40}}]}
            assert query['filters']['equipment_filters']['filters']['rune_sockets']['min'] >= 2
            assert levels['type'] == 'weight' and levels['value']['min'] >= 4
            assert {s['id'] for s in levels['filters']} == {'explicit.stat_1078455967', 'explicit.stat_599749213', 'explicit.stat_1147690586'}
            assert all(s['value']['weight'] == 1 for s in levels['filters'])
        links.append(url)
    if len(set(links)) != len(links):
        raise ValueError('빠구리 수첩 검색 중복')
    return links


def link(key, title):
    return f'[{title} ↗]({URLS[key]})'


def checklist():
    stages = [
        ('gear', '01 · 원소 약화 40 준비', '저주난자 2홈과 화염꽃 주입을 확인한다. 주력 젬 20/23의 5홈에 넣을 보조젬을 꺼내 둔다.', 'runes', '룬과 주입'),
        ('tree', '02 · 독활 보관 후 초기화', '독활 PoB와 장비를 따로 보관한다. 일반 119점과 전직 8점을 다시 배분한다. 민첩 84가 목표다.', 'tree', '패시브 지도'),
        ('items', '03 · 장비와 주얼 3개', '최정점부터 착용하고 새 우물의 심장, 군주, 사파이어를 끼운다. 방패와 번개 저항을 확인한다.', 'buy', '착용 순서'),
        ('gems', '04 · 보조젬과 시험 운용', '도이드리의 파멸을 연결한다. 주 무기에서 절망과 원소 약화를 함께 쓰고 지대와 마나를 확인한다.', 'skills', '젬과 운용'),
    ]
    cards = ''.join(f'''<div class="do-item"><div class="do-title"><h3>{title}</h3></div>
        <p>{desc}</p><div class="do-actions"><label><input name="{key}" type="checkbox">완료</label>
        {more('#' + anchor, label)}</div></div>''' for key, title, desc, anchor, label in stages)
    return f'<div id="do-ready"><div class="do-items">{cards}</div><p role="status">완료 표시는 이 브라우저에 저장됩니다.</p></div>'


def guide():
    intro = """<div class="jumps"><a href="EW40-Ready-96.txt" target="_blank" rel="noopener">PoB 코드 ↗</a>
        <a href="EW40-Ready-96.xml" download>PoB XML ↓</a><a href="EW40-Tree.svg" target="_blank" rel="noopener">주얼 위치 크게 보기 ↗</a>
        <a href="#shield">방패 비교</a><a href="#test">완성 수치</a><a href="#later">거래 검색</a></div>"""
    intro += note('본체와 주얼 구매 완료 · 아직 착용 전. 패시브를 지우기 전에 원소 약화 +3 보강과 도이드리의 파멸 보유 여부부터 확인한다. PoB 가져오기에서 코드 전체를 붙여 넣고 Items 01을 선택한다.')
    intro += checklist()
    runes = table([
        ('부위', '할 일', '확인 기준'),
        ('기본 합계 37', '원소 약화 20/23 + 최정점 4 + 저주난자 4 + 태양분열자 4 + 화염꽃 5', '원소 약화는 화염·냉기·번개 보너스를 함께 받는다. 방패의 화염 1 + 냉기 2 + 번개 1을 모두 센다.'),
        ('저주난자 → 39', link('runes', '산울마녀 아산드라의 지혜의 룬') + ' + ' + link('core', '지콰니의 악담 영혼핵'), '복사본에 2홈은 있지만 보강재 효과가 없다. 주문 +1과 저주 +1을 하나씩 장착해 무기 기여도가 총 +6인지 확인한다.'),
        ('화염꽃 → 40', link('oils', '끝없는 눈보라') + ' · 농축된 액체 고립 + 고통 + 두려움', '이전 보유품인 화염 퀄리티 25%·화염 스킬 +5 기준. 이번 복사본에 없어 주입 여부는 미확인이다. 이미 끝없는 눈보라가 있으면 생략한다. 냉기 스킬 +1.'),
        ('도이드리의 임기', '숙련공의 오브로 1홈 → 페누무스의 고갈의 룬', '현재 홈 없음, 미타락. 위축 강도 20%용이며 40레벨과 무관하다. 퀄리티 14%에서 20%는 선택이다.'),
        ('바람의 괴성', '선택 · Farrul’s Rune of the Chase', '냉기 +24%는 타락 고정 옵션이다. 기존 빈 홈에 이동 속도 +5%를 넣을 수 있다.'),
        ('유지할 보강재', '투구 소모 효율 15% · 갑옷 방어 수치 56% · 방패 치명타 추가 피해 감소 50%와 번개 +22%', '갑옷 ES 1,056에 보강재가 이미 포함된다. 방패의 번개 저항을 옮기려면 아래 잔티피 절차를 먼저 확인한다.'),
    ])
    tree = table([
        ('순서', '패시브', '게임에서 할 일'),
        ('1 · 독활 보관', '무기 세트 1·2 공통으로 전환', '안전한 마을에서 독활 장비·주얼과 보조 무기를 보관한다. 격노·전령·혼의 춤·바람의 무희를 끄고 두 세트 전용 활 분기를 끝에서부터 회수한다.'),
        ('2 · 길 연결', '일반 119점 중 능력치 32개 · **힘 6 / 민첩 10 / 지능 16**', '아래 몽크 시작점부터 이어 간다. 완성 시 힘 50 / 민첩 84 / 지능 171. 기존 수첩의 민첩 54로는 방패를 들 수 없다.'),
        ('3 · 전직 8점', '백일몽 → 힘의 선택과 넘실거리는 추위 · 별도 차율라의 선물', '아콘 분기를 회수한다. 힘의 선택에서는 보라색 화염을 고른다. 균열 속으로는 유지한다.'),
        ('4 · 보호막', 'Pure Energy · Melding · Patient Barrier · Dampening Shield → 밤의 체화', '밤의 체화로 정신력이 0이 된다. 신성 모독을 켜지 않는다. 밤의 수호는 ES와 별개다.'),
        ('5 · 저주와 마나', 'Conservative Casting · Mana Blessing · Celestial Concoction · Zone of Control · Invocated Efficiency', '왼쪽 위 Dark Entries는 절망 +1이다. 원소 약화 +1은 목걸이에서 얻는다. 아래 세 홈까지 연결한다.'),
        ('6 · 마지막', '고사(Wither Away) · **위축시키는 분해**', '위축시키는 분해를 찍으면 지속 피해를 줄 수 없다. 독활 파밍을 끝낸 뒤에 찍는다. Event Horizon 때문에 카오스 스킬 사용 시 생명력과 ES를 각각 3% 잃는다.'),
    ])
    tree += note('그림에서 빨강은 힘, 초록은 민첩, 파랑은 지능, 보라는 주얼이다. 번호는 PoB 노드 ID다. 구버전 EW40-96에서 옮긴다면 46554·47976·48736·59538·61403·61196 여섯 곳을 지능에서 민첩으로 바꾼다. 새 PoB에는 반영되어 있다.')
    tree += """<a href="EW40-Tree.svg" target="_blank" rel="noopener"><img src="EW40-Tree.svg" alt="몽크 시작점과 일반 119점, 사파이어 왼쪽 위·우물 오른쪽 위·군주 중앙 아래" style="display:block;width:100%;max-width:840px;height:auto;margin:16px auto"></a>"""
    tree += table([
        ('홈 위치 · PoB 번호', '넣을 주얼', '구분 방법'),
        ('중앙 아래 · 32671', '**창백한 군주의 요구** · 28딥', 'Conservative Casting 바로 위. Lesser Aegis와 Moderate Bewitchment.'),
        ('왼쪽 위 · 36130', '**천공인불꽃** · 5카', 'Celestial Concoction과 Remnant Attraction 사이. 최대 ES 14%, 위축 강도 9%.'),
        ('오른쪽 위 · 47055', '**우물의 심장** · 15딥', 'Pure Chaos 왼쪽 위. 독활용 대신 갑옷 ES 53%, 처치 시 생명력 2% 회복, 추가 카오스 12%인 새 주얼을 넣는다.'),
    ])
    tree += note('세 홈을 모두 쓴다. 반경 조건이 없어 세 주얼끼리는 위치를 바꿔도 된다. 군주는 투구·갑옷·장갑·장화로 Aegis 3/3, 투구·무기·장화로 Bewitchment 3/5 예상. 착용 후 ES 12% 증가·최대 ES +50·재충전 시작 8% 가속과 저주 소모 효율 12%·시전 속도 12%·저주받은 적 모든 저항 −5%를 확인한다.')
    buy = table([
        ('착용 순서', '구매 장비', '인게임 복사본 기준'),
        ('1 · 투구와 목걸이', '최정점 50딥 · 화염꽃 기존 보유', '최정점은 모든 저주 +4, 카오스 저항 +17%. 스킬 젬의 능력치 요구를 없앤다. 원소 약화에 보이던 지능 157 미충족은 완성 시 해결된다. 방패·갑옷 요구치는 여전히 맞춰야 한다.'),
        ('2 · 반지와 허리띠', '맹공 손가락 3카 · 경악의 회전 20카 · 맹공 묶음 7딥', '두 반지의 마나 재생 합계 134%. 허리띠 저항은 증폭 후 화염 43 / 번개 48 / 카오스 28이다. 자체 호신부 2칸에 2막 보상 1칸을 더해 동결·기절·은 호신부를 유지한다.'),
        ('3 · 지능 확보', '도이드리의 임기 1엑 → 바람의 괴성 5카', '장갑 지능 +15, 장화 +14. 장화는 저주 시전 속도 18%와 냉기 저항 +24%.'),
        ('4 · 지능 121', '키메라의 외투 25딥', 'ES 1,056, 화염 +37%, 제작 냉기 +31%, 초당 생명력 재생 29.6. 타락 3홈 그대로 사용한다.'),
        ('5 · 주 무기 세트', '저주난자 15딥 → 태양분열자 4딥', '지능 60 / 민첩 83. 주문 피해 44% 증폭, 시전 속도 18%, 처치 시 생명력 10 손실. 새 우물의 처치 회복 2%로 보완한다.'),
    ])
    buy += note('이번 13건 합계 147딥 + 33카 + 1엑. 이전 화염꽃 22딥과 별도 보강재·주입·보조젬 비용은 제외했다.')
    shield = table([
        ('방패 선택', '조건과 비용', 'PoB 96레벨 비교'),
        ('추천 · 기존 4딥 방패 유지', '**Tree 01 + Items 01** · 추가 구매 없이 민첩 84 / 지능 171', '치명타 방어와 번개 +22% 유지. 마나 827, 재생 136.6/초. 장화에 선택 이동 속도 룬을 넣을 수 있다.'),
        ('선택 · 기존 방패에 잔티피', '**Tree 02 + Items 03** · 민첩 54 / 지능 202', '마나 886(+59), 재생 146.4/초(+9.8). 장화 이동 속도 +5%를 포기한다. DPS·ES·최대 저항은 같다. 능력치 6개의 종류만 바뀌며 남는 패시브는 0점이다.'),
        ('교체 검색 · 12/23 23시', '지능 전환 40% · 2홈 · 화염+냉기+번개 스킬 합계 4 이상', '즉시 구입 6건. 최저 3딥은 회피 367, 최대 저항 2/3/1. 번개 저항과 치명타 방어를 별도로 채워야 한다. 5딥은 회피 363, 최대 저항 1/3/2, 번개 +18%라 3%p가 부족하다. 현재 회피 452, 최대 저항 1/3/2 방패를 유지한다.'),
    ])
    shield += note('잔티피로 바꿀 때만 진행한다. 먼저 장화 빈 홈에 완벽한 폭풍 룬(+22%)을 넣는다. 방패에서 번개 +22% 쪽만 잔티피의 영혼 핵으로 덮는다. 치명타 피해 보너스 감소 50%는 남긴다. 방패 요구치가 민첩 49·지능 33이 된 뒤 위의 여섯 노드를 지능으로 돌린다. 덮은 보강재는 사라진다. 두 재료의 닌자 참고가 합계 약 1.46딥(0.14 + 1.32), 실제 교환가는 변동된다.')
    skills = table([
        ('스킬과 키', '보조젬 5개 · 연결 확인', '운용'),
        ('우클릭 · 원소 약화 20/23 → 40 · 3딥', link('gem', '도이드리의 파멸') + ' · 닥쳐오는 멸망 · 효율 II · 연속 주문 · 위축의 손길', '**도이드리의 파멸**이 있어야 개구리가 나온다. 첨부 목록만으로 보조젬 보유 여부는 확인되지 않았다. 위축의 손길은 아콘에서 옮긴다. 무리 앞에 깔고 지대 2개가 유지되면 이동한다.'),
        ('휠 · 절망 19/20 → 27', '효율 II · 의식의 저주 · 고조된 저주 · 지속시간 연장 II · 카오스 숙련', '독활의 5홈 절망을 재사용한다. 집중된 저주를 의식의 저주로 바꾸고 2번 세트 전용 지정을 해제한다. 주 무기로 보스에게 먼저 건다. 효율 II는 총 2개다.'),
        ('균열 속으로 20', 'Remnant Resonance · Harmonic Remnants II · Abundant Remnants II', '기존 전직 보조젬 유지. 보라색 화염을 회수한다. 저주 한도 2이므로 시간의 사슬은 끈다.'),
    ])
    skills += note('시험 순서 · 절망 1회(152) → 보스 발밑에 원소 약화 2회(각 157) → 이동하며 회복. 총 마나 466 예상. 적이 지대에서 나가면 다시 깐다. 지대가 남아 있을 때 연타하지 않는다. 플라스크를 유지하고 장화 착용과 절망의 무기 세트 설정을 먼저 확인한다.')
    test = table([
        ('확인 항목', '예상치', '확인할 차이'),
        ('Tree 01 · Items 02', '원소 약화 37 · 암울한 결과 37 · 약 155만', '기존 화염꽃에 주입이 없고 무기·장갑·장화 보강 전으로 가정했다. 두 세트 모두 전환 후 패시브와 보조젬을 쓴다.'),
        ('Tree 01 · Items 01', '**원소 약화 40 · 암울한 결과 40** · 약 259.7만', 'PoB 0.26 정점 보스 · 절망 · 위축 10 · 평균 명중 44.78만 × 초당 5.8회. 보강 전보다 약 68% 증가하며 장갑 위축 룬까지 포함한 차이다.'),
        ('위축과 친화', '위축 5 → 약 202만 · 0 → 약 144.3만', 'Config 1·3·4는 군주 친화를 수동 반영한다. 저주받은 적 카오스 저항 −5% 포함. 친화를 자동 계산하는 버전에서는 Config 2로 중복을 피한다. 현 버전에서 수동 보정 제외 시 250.7만 / ES 6,557.'),
        ('생존', '생명력 1,492 · ES 6,950 · 밤의 수호 1,060 별도', 'EHP 약 3.21만, 물리 최대 피격 9,814. 플라스크·호신부 발동, 보라색 화염 최대 중첩 제외.'),
        ('저항 · 화/냉/번/카', '76 / 78 / 77 / 85% · 상한 전 92 / 95 / 78 / 122%', '**번개 여유 1%p**. 마을에서 영구 보상과 실제 저항을 확인한다. 부족하면 우선 장화의 이동 속도 룬 자리를 활용한다.'),
    ])
    test += note('PoB는 장갑의 추가 시전 시간 0.1초와 실제 도약 명중률을 온전히 반영하지 못한다. 같은 지도 3장과 같은 보스에서 생존·마나·처치 시간을 확인한 뒤 독활 처분을 결정한다.')
    titles = ('최정점 +4', '원소 약화 20', '저주난자', '태양분열자 · 지능 전환 40% · 2홈 · 원소 합계 4 이상',
              '갑옷', '우물의 심장', '허리띠 2칸', '냉기 반지', '모든 저항 반지', '바람의 괴성', '도이드리의 임기', '사파이어',
              '효율 투구', '21 젬', '대체 무기', '처치 회복', '군주 Aegis', '군주 Arcana', '화염꽃',
              '최정점 +5', '절망 21', '무기 +7', '집중구', '목걸이', '분광기')
    links = dict(zip(ORDER, titles, strict=True))
    def buttons(keys):
        return '<div class="jumps">' + ''.join(external(URLS[k], links[k] + ' ↗') for k in keys) + '</div>'
    later = buttons(['shield'])
    later += '<details><summary>다른 부위 교체용 조건 검색 · 구매 완료</summary>' + buttons([k for k in ORDER[:19] if k != 'shield']) + '</details>'
    later += '<details><summary>장기 목표 · 절망 40</summary>' + buttons(ORDER[19:]) + note('절망 21 + 투구 5 + 무기 7 + 목걸이 4 + 집중구 1 + 어둠의 등장 1 + 분광기 1 = 40. 전환 직전에 저항과 폭발 레벨을 다시 확인한다.') + '</details>'
    refs = [(URLS['ninja'], '96레벨 닌자'), (URLS['ref1'], 'malynamanana'), (URLS['ref2'], 'BDConquerorsMonk'),
            (URLS['currency'], '교환비'), ('https://poe2db.tw/kr/Soul_Core_of_Zantipi', '잔티피'),
            ('https://poe2db.tw/kr/Perfect_Storm_Rune', '완벽한 폭풍 룬'), ('https://poe2db.tw/kr/Doedres_Undoing', '파멸과 폭발'),
            ('https://poe2db.tw/kr/Endless_Blizzard', '주입 재료'), ('https://poe2db.tw/kr/Embrace_the_Night', '밤의 체화'),
            ('https://poe2db.tw/us/Pale_Sovereigns_Demand', '군주 주얼'),
            ('https://gall.dcinside.com/mgallery/board/view/?id=poe2&no=491678&exception_mode=recommend&page=1', '절망 40 공략'),
            ('https://claude.ai/artifact/2k1JtL99pttEHTVHbx2Yii#budget', '냥현이 가이드')]
    return layout('doedre', panel('gem', '원소 약화 40 · 전환 체크리스트', intro, more('#skills', '보조젬 확인'))
                  + panel('star', '먼저 확인할 보강재와 주입', runes, anchor='runes')
                  + panel('target', '96레벨 패시브와 주얼 배치', tree, anchor='tree')
                  + panel('gear', '구매품 착용 순서', buy, anchor='buy')
                  + panel('gear', '태양분열자 · 현재 방패 유지 추천', shield, more('#later', '지능 전환 검색'), anchor='shield')
                  + panel('gem', '젬 연결과 보스 운용', skills, anchor='skills')
                  + panel('target', '첫 지도에서 비교할 수치', test, anchor='test')
                  + panel('star', '교체용 거래 검색', later, anchor='later')
                  + '<div class="jumps">' + ''.join(external(url, label + ' ↗') for url, label in refs) + '</div>',
                  '구매 완료 · 96레벨 착용 전 계획 · 2026.12.23 인게임 복사본 기준', level=96)
