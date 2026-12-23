"""Trading and testing the level 96 Elemental Weakness conversion."""
import base64
import gzip
import json

from pages import external, layout, more, note, panel, table
from season import ROOT

URLS = json.loads((ROOT / 'notes/doedre.json').read_text(encoding='utf-8'))
ORDER = tuple(k for k, v in URLS.items() if '/trade2/' in v)


def search_links():
    links = []
    for key in ORDER:
        url = URLS[key]
        query = json.loads(gzip.decompress(base64.urlsafe_b64decode(url.rsplit('/', 1)[1] + '===')))
        if not url.startswith('https://poe.kakaogames.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/') or (
                query['status']['option'] != 'securable' or not (query.get('type') or query.get('filters'))):
            raise ValueError(f'거래 검색 조건 오류 {key}')
        links.append(url)
    if len(set(links)) != len(links):
        raise ValueError('빠구리 수첩 검색 중복')
    return links


def link(key, title):
    return f'[{title} ↗]({URLS[key]})'


def budget():
    fields = [('funds', '시작 자본', 300), ('helm', '최정점 +4', 50), ('gem', '원소 약화', 3),
              ('wand', '저주난자', 6), ('guard', '태양분열자', 3), ('robe', '갑옷', 40),
              ('well', '우물의 심장', 15), ('small', '벨트·반지·장화 등¹', 3.37),
              ('core', '악담 영혼핵', 1.7), ('oil', '끝없는 눈보라', 9.1),
              ('jewel', '군주 주얼 선택', 0), ('extra', '기타 비용 여유분', 18.83)]
    inputs = ''
    for key, label, price in fields:
        inputs += f'<div><label>{label}<input name="{key}" type="number" value="{price}" min="0" step="any" required></label>'
        if key not in ('funds', 'extra'):
            inputs += (f'<div class="do-actions"><label><input type="checkbox" name="{key}Bought" '
                       f'aria-label="{label} 구매 완료">구매 완료</label></div>')
        inputs += '</div>'
    return f"""<div id="do-plan" data-record="ew40-1223">
    <div class="do-budget" hidden><div class="fields">{inputs}</div>
    <output aria-live="polite"></output>
    <p>단위는 딥. 시작 자본은 화염꽃 구매 후, 위 목록을 사기 전 금액이다. 보유품은 0을 입력한다. ¹ 87.6카에는 벨트 70카, 반지 6카, 장화 1카, 파멸 7.5카, 지혜 룬 3.1카가 들어간다. 1딥을 26카로 환산했다.</p>
    <small role="status">구매한 품목은 실구매가를 쓰고 체크한다. 총액에는 한 번만 포함된다. 입력값은 이 브라우저에만 저장된다.</small></div></div>"""


def guide():
    intro = """<div class="jumps">
    <a href="EW40-96.xml" download>96레벨 PoB 다운로드 ↓</a>
    <a href="EW40-96.txt">가져오기 코드</a>
    <a href="#buy">거래소</a><a href="#runes">룬·주입</a><a href="#tree">패시브</a>
    <a href="#skills">스킬·운용</a><a href="#test">딜·생존</a><a href="#later">군주·절망</a></div>
    <p><strong>이번에는 150딥 안에서 원소 약화 40까지.</strong> 보유한 화염꽃을 쓰고 독활은 보관한다. 최정점 +4와 20/20 젬부터 확보한다. 기존 29딥 투구는 빠졌다.</p>
    <div class="do-items"><article class="do-item"><div class="do-title"><h3>1차 · 장비와 5홈 젬</h3><b>약 122.1딥</b></div>
    <strong>원소 약화 39 · ES 6,037</strong><p>저항을 맞추고 처치 회복 주얼까지 장착한 견적. 독활로 파밍하면서 준비한다.</p></article>
    <article class="do-item"><div class="do-title"><h3>2차 · 화염꽃 주입</h3><b>누적 약 131.2딥</b></div>
    <strong>암울한 결과 40 · PoB 246.3만</strong><p>9.1딥을 더 쓰면 폭발 딜이 211.6만에서 16.4% 오른다. 나머지 룬·장갑·사파이어·보조젬과 가격 변동에 약 18.8딥을 배정했다.</p></article></div>"""
    intro += note('PoB 2에서 코드 전체를 가져온 뒤 원소 약화 그룹의 두 번째 스킬 Dark Consequences를 선택한다. Config에서 위축 10·5·0중첩을 바꿀 수 있다. 보유가 확인된 전환 전용 장비는 화염꽃 한 개다.')
    buy = table([
        ('카카오 거래소', '확인 가격', '같은 매물인지 확인할 옵션'),
        (link('ward', '① 최정점 +4'), '50딥 · 다음 55', '부족 가면, 카오스 저항 16%, ES 65, 회피 188, 장비 능력치 요구 없음. 스킬 젬에는 지능이 필요하다. 투구 룬 효과는 계산에서 제외했다.'),
        (link('gem20', '원소 약화 20/20'), '3딥', '보조 5홈, 퀄리티 20%, 타락. 레벨 변동이 없는 매물. 다음은 99카.'),
        (link('bestWand', '② 저주난자 2홈'), '6딥', '원소 약화 +4 · 주문 피해 44% 증폭 · 시전 속도 17% · 마나 재생 44%. 타락 2홈에 아래 보강재 두 개를 넣는다.'),
        (link('shield', '태양분열자 2홈'), '3딥', '화염 +1 · 냉기 +2 · 번개 +1. 최대 저항은 각각 +2/+1/+3. 생명력 +75, 요구치 전환이 붙은 제품. 검색은 홈 수만 제한하므로 레벨 합계 +4 필수.'),
        (link('tripleChest', '③ 불안의 장막'), '40딥', '끔찍한 로브 27퀄 · ES 1,024 · 화염 33 / 냉기 39 / 번개 27. 타락. 37딥 ES 1,000 제품은 화염 21이라 그대로 교체하면 부족하다.'),
        (link('heart', '우물의 심장'), '15딥', '추가 카오스 12%, 갑옷 ES 60% 증가, 처치 생명력 1%, 최대 냉기 저항 +1%. 차선은 12딥 11%·49%·처치 2%. 기존 우물과 동시에 장착할 수 없다.'),
        (link('goodBelt', '④ 엔트로피 줄'), '70카', '판금 허리띠 · 화염 40 / 번개 51 / 카오스 27. 저항 증폭 적용 후 수치. 자체 호신부 한 칸.'),
        (link('coldRing', '타락한 회전'), '3카', '사파이어 반지 · 화염 34 / 냉기 합계 69 · 카오스 피해 27% · 마나 재생 57%.'),
        (link('allRing', '격노 손톱'), '3카', '분광 반지 · 모든 원소 저항 합계 22 / 번개 추가 34 · 카오스 피해 25% · 마나 재생 58%. 공격 냉기 추가는 주문에 기여하지 않는다.'),
        (link('boots', '⑤ 바람의 괴성'), '1카', 'ES 70 · 이동 18% · 지능 11 · 저주 시전 속도 10%. 멸망의 속삭임과 저주 활성화 지연 없음 모두 확인.'),
        (link('tenure', '도이드리의 임기'), '1엑', 'ES 44 · 주문 피해 100% 증가 · 지능 15 · 총 시전 시간 +0.1초. 장화와 함께 미타락 제품을 사서 홈을 준비한다.'),
        (link('wither', '위축 사파이어 ×2'), '각 1엑부터', '검색 하한 8%, PoB는 9% 두 개. 하나는 시전 속도 2%, 다른 하나는 ES 기반 기절 한계치 옵션. 추가 지출은 보류.'),
    ])
    buy += note('12월 23일 21시 32~44분 카카오 즉시 구매 검색 기준. 링크는 조건 검색이며 판매 뒤에는 다른 아이템이 뜬다. 희귀 장비는 갑옷부터 고르고 벨트와 반지 두 개를 한 묶음으로 재계산한다. 교환소 참고가는 별도다.')
    runes = table([
        ('대상', '세팅', '교환소 참고가와 주의점'),
        ('화염꽃 · 보유', link('oils', '끝없는 눈보라'), '농축된 액체 고립 + 고통 + 두려움. 약 6.4딥 + 2딥 + 18카. 냉기 스킬 +1. 화염 퀄리티 25%, 화염 +5, 정신력 13, 마나 재생 40%, 점화 시 자해 125인 기존 22딥 목걸이에 주입한다.'),
        ('저주난자 ①', link('runes', '아산드라의 지혜 룬'), '주문 스킬 +1 · 약 3.1카. 장착 후 원소 약화에 적용되는지 본다.'),
        ('저주난자 ②', link('core', '지콰니의 악담 영혼핵'), '저주 스킬 +1 · 약 1.7딥. 완성된 무기의 기여도는 +6이다.'),
        ('태양분열자', 'Greater Body Rune + Soul Core of Zantipi', '매물 그대로 생명력 +75, 요구치 40%를 지능으로 전환. 대체품에서 전환이 빠지면 민첩 요구와 최정점의 장비 면제 여부를 확인한다.'),
        ('갑옷 · 투구', '갑옷 보강재 방어 수치 합계 +40% 유지', '이미 ES 1,024에 포함된다. 투구는 빈 홈이 있을 때만 범위의 룬을 검토한다. 저항 부족 시 저항 룬이 우선이다.'),
        ('장갑 · 장화', '페누무스의 고갈의 룬 / Farrul’s Rune of the Chase', '장갑 위축 강도 20%, 장화 이동 속도 5%. PoB는 각 1홈, 방어구 퀄리티 0% 기준. 위축 강도는 이번 PoB에서 명중 딜 증가가 재현되지 않았다.'),
    ])
    runes += note('20 젬 + 저주난자 4 + 보강재 2 + 방패 4 + 화염꽃 5 + 최정점 4 + 주입 1 = 40. PoB XML은 화염꽃을 기폭제 전 +4와 자해 100으로 저장하고 25%를 한 번 적용한다.')
    tree = table([
        ('전환 순서', '핵심 패시브', '적용 방법'),
        ('1 · 독활 보관', '일반 119점 · 전직 8점', '현재 독활과 PoB를 보관한다. 두 무기 세트의 활 전용 분기를 모두 회수한다. 96레벨 BDConquerorsMonk 경로에서 Dynamism 1점을 빼고 두 세트에 공통으로 찍었다.'),
        ('2 · 능력치', '이동 노드 32개 중 힘 6 / 민첩 4 / 지능 22', '합계 힘 50 / 민첩 54 / 지능 199. PoB 요구 20 / 49 / 157. 최정점과 지능을 먼저 맞추고 나머지를 입는다.'),
        ('3 · 방어', 'Pure Energy → Patient Barrier → Melding · Dampening Shield', '주변 ES 노드를 잇고 밤의 체화(Embrace the Night)를 찍는다. 정신력은 0이 되므로 독활의 격노·전령·혼의 춤·바람의 무희를 끈다.'),
        ('4 · 전직', '백일몽 → 힘의 선택 · 넘실거리는 추위 · 차율라의 선물', '기존 아콘을 빼고 카오스 명중으로 동결을 축적한다. 보라색 화염 선택과 물리 피해 일부의 카오스 전환을 확인한다.'),
        ('5 · 마나와 저주', 'Conservative Casting · Mana Blessing · Celestial Concoction · Zone of Control · Invocated Efficiency', '마나와 플라스크 회복을 확보한다. Dark Entries는 보조 절망에 +1을 준다. 원소 약화의 +1은 목걸이 주입에서 온다.'),
        ('6 · 주얼', '47055 우물의 심장 / 32671·36130 사파이어', '독활 우물을 빼고 새 우물을 끼운다. 군주 주얼을 시험할 때는 36130의 두 번째 사파이어를 뺀다.'),
        ('7 · 마지막', '고사(Wither Away) · 위축시키는 분해(Withering Disintegration)', '지속 피해를 줄 수 없게 되므로 독활을 쓰는 동안 찍지 않는다. Event Horizon은 카오스 스킬 사용 시 생명력과 ES를 3%씩 잃는다. 절망은 필요할 때만 갱신한다.'),
    ])
    skills = table([
        ('스킬', '보조젬 순서', '실전 운용'),
        ('원소 약화 20/20 → 40', link('gem', '도이드리의 파멸') + ' · 닥쳐오는 멸망 · 효율 II · 연속 주문 · 위축의 손길', '파멸 참고가 7.5카. 우클릭으로 무리 앞이나 보스 발밑에 깐다. 두 지대가 유지되면 이동하며 마나를 회복한다. 보스가 빠져나가면 다시 깐다.'),
        ('절망 19/20 → 27', '효율 II · 의식의 저주 · 고조된 저주 · 지속시간 연장 II · 카오스 숙련', '기존 5홈 젬을 재사용한다. 휠로 보스·단단한 희귀에 먼저 건다. 범위 확대 II를 효율 II로 바꾸면 PoB 소모가 391에서 181로 감소한다. 효율 II는 두 장 필요하다.'),
        ('균열 속으로 20', 'Remnant Resonance · Harmonic Remnants II · Abundant Remnants II', '독활의 전직 스킬 보조를 재사용한다. 이동하면서 보라색 화염을 회수한다. PoB에 최대 화염 중첩을 더하지 않았다.'),
        ('기타', '부패·받아넘기기 기본 제공', '추가 5홈 비용 없음. 저주 한도 2이므로 시간의 사슬은 켜지 않는다. 보조 무기 이동 세팅은 견적에서 제외했다.'),
        ('마나 790 · 재생 124.2/초', '원소 약화 187 · 절망 181', '절망 1회와 원소 약화 2회는 555 소모. 원소 약화만 써도 자연 재생으로는 약 1.5초에 한 번이다. 기존 마나 플라스크를 유지한다.'),
        ('생명력·호신부', '기존 생명력 플라스크와 동결 해제 호신부 우선', '생명력 1,431의 1%로 처치당 10 상실을 메운다. 추가 칸이 열렸을 때만 기존 은 호신부를 쓴다. 호신부 발동 효과는 수치에서 제외했다.'),
    ])
    test = table([
        ('PoB 0.26 · 96레벨', '현재 독활', '원소 약화 40'),
        ('주력기 DPS', '214.2만 · 독폭발 화살', '246.3만 · 암울한 결과, 약 +15%'),
        ('생명력 / ES', '2,291 / 1,940', '1,431 / 6,037 · 밤의 수호 1,060 별도'),
        ('유효 생명력 / 물리 최대 피격', '17,845 / 3,562', '26,701 / 8,702 · 각각 약 +50%, 2.44배'),
        ('원소·카오스 저항', '74 / 76 / 76 / 85', '77 / 77 / 78 / 85 · 상한 전 79 / 80 / 84 / 118'),
        ('주요 변수', '저생명력 · 격노 30 · 무희 3', '회피 12% · 막기 20% · 밤의 수호 점유 5초. 연속 피격에 주의한다.'),
    ])
    test += note('동일한 최종 보스 설정, 위축 10, 근처 희귀·고유 1, 플라스크 비활성. 출혈·냉각·점화·최근 치명타 가정을 뺐다. 닌자에서 가져온 독활의 기존 설정은 242만이다. 로컬 PoB의 액트·타투와 장갑 시전 시간 가산, 일부 호신부·위축 강도 계산에는 한계가 있다. 게임 내 캐릭터 창에서 다시 확인한다.')
    test += table([
        ('폭발만 계산', '예상 DPS', '조건'),
        ('절망 사용 · 위축 0 / 5 / 10', '136.8 / 191.6 / 246.3만', 'PoB 초당 5.84회. 위축 10에서 평균 1회 421,790. 절망을 끄면 177.2만.'),
        ('실제 적중 4 / 6 / 8회 가정', '168.7 / 253.1 / 337.4만', '지대당 0.25초마다 한 마리, 최대 두 지대. 8회는 생성 즉시 모두 명중하는 이상적 상황이다. 이동과 도약 지연에 따라 빗나간다.'),
        ('기존 우물 유지 시', '247.1만 · ES 5,422', '새 우물은 약 0.3%의 딜을 내주고 ES 615와 처치 회복을 얻는다. 주얼 두 개를 중복 계산하지 않았다.'),
    ])
    test += note('독활과 비교하려면 초당 약 5.1회 이상 맞혀야 한다. 독활의 종양·가스, 빠구리의 추가 멸망 피해는 합치지 않았다. 같은 지도 3장과 같은 보스에서 처치 시간·사망·마나 공백을 확인한 뒤 독활 처분을 결정한다.')
    later = table([
        ('대안·후속 검색', '예산', '판단 기준'),
        (link('manaHelm', '최정점 +3 · 마나 효율') + ' / ' + link('gem21', '21/20 젬'), '45 + 9딥', '마나 효율 17%, 카저 17%, ES 36. 원소 약화 40, 소모 166. PoB 0.26은 타락 +1을 폭발에 넘기지 않아 39, 210.1만으로 계산한다. 실제 게임의 타락 레벨 적용은 미확인이다.'),
        (link('wand', '대체 저주난자') + ' / ' + link('kill', '처치 회복 주얼'), '매물 교체용', '원소 약화 +4, 2홈을 지킨다. 새 우물을 못 샀다면 처치 시 생명력 1% 이상을 사파이어에서 보완한다.'),
        (link('aegis', '군주 · Aegis'), '27딥 · 선택', 'Moderate Bewitchment + Lesser Aegis. ES 속성 장비 1/2/3부위에서 ES 12% 증가 / 최대 ES +50 / 재충전 시작 8% 가속. 미타락 매물부터 본다.'),
        (link('arcana', '군주 · Arcana'), '20딥 · 다음 24', '첫 매물은 타락. 두 군주 중 한 개만 장착한다. PoB가 친화 효과를 인식하지 않아 기본 견적과 딜에서 뺐다.'),
        (link('flower', '화염꽃 보유품 비교'), '22딥 지출 완료', '다시 구매할 필요 없음. 주입 전에 화염 +5와 기존 주입 유무를 본다.'),
        (link('plus5', '최정점 +5') + ' / ' + link('desp21', '절망 21'), '장기 목표', '절망 21 + 투구 5 + 무기 7 + 목걸이 4 + 집중구 1 + 어둠의 등장 1 + 분광기 1 = 40. 이번 예산에서 선구매하지 않는다.'),
        (link('wand7', '무기') + ' / ' + link('focus1', '집중구') + ' / ' + link('neck', '목걸이') + ' / ' + link('desp', '분광기'), '절망용 조건 검색', '이 경로는 주력 젬과 화염꽃·방패까지 교체한다. 절망 40 전환 직전에 시세와 실제 폭발 레벨, 최대 저항을 다시 계산한다.'),
    ])
    later += note('군주 주얼은 같은 속성이 한 부위에 여러 번 있어도 한 번만 센다. Moderate Bewitchment는 저주 속성 1~5부위에서 순서대로 마나 소모 효율 12%, 시전 속도 12%, 적 모든 저항 −5%, 저주 강도 12%, 추가 저주 1개가 열린다. 장비 태그별 실제 활성 단계를 확인한 뒤 결정한다.')
    refs = [(URLS['ninja'], '96레벨 닌자'), (URLS['ref1'], 'malynamanana'), (URLS['ref2'], 'BDConquerorsMonk'),
            (URLS['currency'], '교환비'), ('https://poe2db.tw/kr/Doedres_Undoing', '파멸과 폭발'),
            ('https://poe2db.tw/kr/Endless_Blizzard', '주입 재료'), ('https://poe2db.tw/kr/Embrace_the_Night', '밤의 체화'),
            ('https://poe2db.tw/us/Pale_Sovereigns_Demand', '군주 주얼'),
            ('https://gall.dcinside.com/mgallery/board/view/?id=poe2&no=491678&exception_mode=recommend&page=1', '절망 40 공략'),
            ('https://claude.ai/artifact/2k1JtL99pttEHTVHbx2Yii#budget', '냥현이 가이드')]
    return layout('doedre', panel('gem', '원소 약화 40 · 전환 계획', intro, more('#buy', '구매 순서'))
                  + panel('gear', '거래소 · 위에서부터 준비', buy + budget(), anchor='buy')
                  + panel('star', '룬과 목걸이 주입', runes, anchor='runes')
                  + panel('target', '96레벨 패시브 교체', tree, anchor='tree')
                  + panel('gem', '스킬젬과 보스 운용', skills, anchor='skills')
                  + panel('target', '독활과 같은 조건에서 비교', test, anchor='test')
                  + panel('star', '대체 매물 · 군주와 절망 40', later, anchor='later')
                  + '<div class="jumps">' + ''.join(external(url, label + ' ↗') for url, label in refs) + '</div>',
                  '독활 보관 → 원소 약화 40 → 절망 40 검토 · 2026.12.23 카카오 거래소 · 전환 전 시뮬레이션', level=96)
