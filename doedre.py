"""Trading and testing the level 96 Elemental Weakness conversion."""
import base64
import gzip
import json

from pages import external, layout, more, note, panel, table
from season import ROOT

URLS = json.loads((ROOT / 'notes/doedre.json').read_text(encoding='utf-8'))
UPGRADES = ('fitted', 'rareEW', 'double', 'es1200')
DONE = ('sapphire', 'lavi', 'imminent', 'potency', 'bene', 'ard')
ORDER = tuple(k for k, v in URLS.items() if '/trade2/' in v and k not in UPGRADES + DONE)
SEARCH_ORDER = UPGRADES + DONE + ('shield',) + tuple(k for k in ORDER if k != 'shield')


def search_links():
    links = []
    for key in SEARCH_ORDER:
        url = URLS[key]
        query = json.loads(gzip.decompress(base64.urlsafe_b64decode(url.rsplit('/', 1)[1] + '===')))
        if not url.startswith('https://poe.kakaogames.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/') or (
                query['status']['option'] != 'securable' or not (query.get('type') or query.get('filters'))):
            raise ValueError(f'거래 검색 조건 오류 {key}')
        if key in ('fitted', 'rareEW'):
            required, element = query['stats']
            mods = {f['id']: f['value']['min'] for f in required['filters']}
            assert mods['explicit.stat_586295982'] >= 60
            assert element['type'] == 'count' and element['value']['min'] == 1
            assert len(element['filters']) == 3 and all(m['value']['min'] == 4 for m in element['filters'])
            if key == 'fitted':
                assert mods['rune.stat_124131830'] == mods['rune.stat_805298720'] == 1
                assert mods['explicit.stat_2891184298'] >= 22 and mods['explicit.stat_789117908'] >= 40
        if key in ('neck', 'wand7'):
            group, = query['stats']
            assert group['type'] == 'and'
            mods = {f['id']: f['value']['min'] for f in group['filters']}
            assert mods == ({'explicit.stat_124131830': 4} if key == 'neck' else
                            {'explicit.stat_4226189338': 4, 'explicit.stat_124131830': 1})
        if key == 'ard':
            assert query['name'] == '아르듀라의 문양'
            assert query['stats'][0]['filters'] == [{'id': 'explicit.stat_1004011302', 'value': {'min': 48}}]
            assert query['filters']['equipment_filters']['filters']['rune_sockets']['min'] >= 1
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
        ('wand40', '마법봉 교체 전후', '현재 무기를 보관한다. Ⅰ에서 원소 약화 40, 암울한 결과 40, 군주 친화 3단계를 확인한다.', 'upgrades', '매물과 수치'),
        ('mana40', '같은 조건에서 시험', '비슷한 지도 3장과 같은 보스에서 재시전 횟수, 마나 부족, 처치 시간을 비교한다.', 'test', '비교 기준'),
        ('dyn97', '97레벨 · 패기', '주력 세트의 기존 발동 피해 노드 옆에 공통 1점을 추가한다. 96레벨은 초기화하지 않는다.', 'growth', '노드 위치'),
        ('es99', '98~99레벨 · 생존', '최대 ES 15% 두 곳을 우선한다. 생존이 충분하면 발동 주문 피해 두 점으로 바꿔 비교한다.', 'growth', '트리 선택'),
    ]
    cards = ''.join(f'''<div class="do-item"><div class="do-title"><h3>{title}</h3></div>
        <p>{desc}</p><div class="do-actions"><label><input name="{key}" type="checkbox">완료</label>
        {more('#' + anchor, label)}</div></div>''' for key, title, desc, anchor, label in stages)
    return f'<div id="do-ready"><div class="do-items">{cards}</div><p role="status">완료 표시는 이 브라우저에 저장됩니다.</p></div>'


def guide():
    intro = """<div class="jumps"><a href="EW40-Farm-96-100.txt" target="_blank" rel="noopener">PoB 코드 ↗</a>
        <a href="EW40-Farm-96-100.xml" download>PoB XML ↓</a><a href="#upgrades">마법봉 · 장갑</a>
        <a href="#growth">97~100 패시브</a><a href="#pob">PoB 선택</a><a href="#skills">젬과 키</a>
        <a href="#done">완료한 세팅</a><a href="#later">절망 40 · 장기</a></div>"""
    intro += note('전환 완료 · 원소 약화 40으로 파밍한다. 150딥 중 마법봉에 약 40딥만 우선 검토하고, 조건이 맞지 않으면 저주난자를 유지한다. 절망은 단단한 적에게만 쓴다.')
    intro += table([
        ('12/24 닌자', '확인한 상태', '현재 기준'),
        (link('myNinja','몽탱이월드'), '**96레벨 · ES 7,370** · 생명력 1,492 · 마나 827', '힘 50 / 민첩 84 / 지능 171 · 저항 76 / 78 / 77 / 85% · 이동 속도 127%'),
        ('완료', '닥쳐오는 멸망 · 현실 찢기 4보조 · 영혼 반짝임 · 라비앙가 20퀄 · 페룰 룬', '잔류하는 공명 유지. 일반 무리에는 원소 약화를 한 번 깔고 이동한다. 패시브 공통 109점, Ⅰ·Ⅱ 각 10점 유지.'),
    ])
    upgrades = table([
        ('카카오 즉시 구입', '12/24 01시대 관찰가', '선택 기준'),
        (link('fitted','① 원소 약화 완성 마법봉'), '**천공인 직공 · 39딥** · 차디찬 마법봉 · 타락 · 지능 80', '냉기 주문 +4와 주문 +1·저주 +1 룬이 이미 있다. 주문 피해 증폭 19 + 46 = 65%, 시전 25%, 마나 재생 55%, 마나 +34. 추가 룬 불필요.'),
        (link('rareEW','대체 베이스 포함'), '화염·냉기·번개 주문 중 +4 한 줄 · 2홈 · 주문 증폭 60% 이상', '12딥 구울의 칼날은 시전·재생이 빠져 보류. 빈 홈은 룬 비용을 더한다. Ⅰ에서 레벨 합계 +6과 군주 효과를 확인하기 전에는 기존 무기를 팔지 않는다.'),
        (link('double','② 도이드리의 임기 · 룬 2개'), '**선택 · 46카** · ES 48, 지능 15, 타락', '페누무스의 고갈의 룬으로 위축 20%, 회전의 룬으로 시전 8%. 기존 ES 58에서 감소한다. 한 발 피해는 같으므로 시전 동작이 답답할 때만.'),
        (link('es1200','갑옷 · ES 1,200 이상'), '**보류 · 850딥부터** · 화염 22 / 냉기 15 이상', '현재 1,056과 우물의 심장을 유지한다. 새 갑옷은 지능 요구, 양쪽 저항, 생명력 재생을 별도로 대조한다.'),
    ])
    upgrades += note('마법봉은 저주난자의 원소 약화 +4를 원소 주문 +4로 바꾼다. 주문 피해 44% 증폭이 65%로 올라 한 발이 약 14.6% 강해진다. 처치 시 생명력 10 손실도 사라진다. 매물은 판매될 수 있고 검색은 특정 물건을 예약하지 않는다.')
    upgrades += table([
        ('96레벨 · 부위만 교체', '암울한 결과 평균 명중', 'PoB DPS 추정 · 실전 차이'),
        ('현재 저주난자', '44.78만', '259.7만 · 원소 약화 초당 2.50회'),
        ('희귀 봉 · 군주 3단계 유지', '**51.31만 · +14.6%**', '312.0만 · 초당 2.60회 · 마나 재생 136.6 → 145.5'),
        ('희귀 봉 · 군주 2단계 가정', '**49.53만 · +10.6%**', '301.1만 · 저주받은 적 모든 저항 −5% 제외'),
        ('장갑만', '44.78만 · 동일', '274.1만 · 초당 2.61회 · 로컬 ES 약 47 감소'),
        ('희귀 봉과 장갑', '49.53~51.31만', '317.0~328.4만 · 초당 2.71회 · 이동 중 한 번씩 쏘면 시전 속도의 이득은 작다.'),
    ])
    upgrades += note('중간 저주 친화는 저주 태그가 있는 장비 수에 따라 달라진다. 희귀 봉의 저주 룬이 인정되는지는 인게임에서 군주 주얼의 3단계 표시로 확인한다. 확인 전에는 낮은 수치를 쓴다. 보스 기준 위축 10, 보라색 화염 10, 절망 적용. 두꺼비가 모두 명중한다는 보장은 없다.')
    growth = table([
        ('레벨 · 공통 배분', '찍는 위치 · PoB 번호', '현재 장비로 비교'),
        ('**97 · 패기**', '발동 주문 피해 47614 끝에서 **3688** 한 점', '최근 4초 내 스킬 발동 시 피해 40% 증가. 연속 전투 평균 명중 44.78 → 47.06만, 약 +5.1%. 첫 타는 조건 미충족 가능.'),
        ('98~99 · 생존 추천', 'Patient Barrier 62230 옆 **37974** → Pure Energy 2254 옆 **15408**', '최대 ES +15%씩. 같은 장비의 로컬 ES 6,964 → 7,370, 약 +406. 닌자 현재 ES와 구분한다.'),
        ('99 · 딜 대안', '위 생존 2점 대신 지능 24165 → **9069 → 63668**', '발동 주문 피해 14%씩. 패기 포함 48.66만, 96 대비 약 +8.7%. 생존안과 동시 배분하지 않는다.'),
        ('100 · 균형', '패기와 생존 2점 후 **9069**', '무기별 분기와 민첩 84를 그대로 유지한다. 현재 트리에서 총 4점 추가.'),
        ('추가 소액 투자', '기존 반지 두 개에 차율라의 기폭제 20퀄 가정', '카오스 피해 35·36 → 42·43%, 한 발 약 +1.8%. 마나가 충분하고 두 반지를 오래 쓸 때만. 절망 19 → 20은 보스 약 +0.7%라 드롭으로 해결한다.'),
    ])
    growth += table([
        ('비교 근거', '원소 약화 주력 13명', '해석'),
        (link('topEW','도이드리 상위 20명') + ' · ' + link('rareExample','희귀 봉 사례'), '패기 10명 · 사건의 지평선 13명 · 저주난자의 유산 룬 10명', '도이드리가 연결된 주력 젬으로 분류했다. +3 유산 룬을 쓰는 고자본 조합은 다른 장비의 레벨 옵션까지 바꾸는 방식이다. 원소 약화에 합계 +6을 확보하면 유산 룬은 당장 필요 없다.'),
    ])
    growth += checklist()
    pob = table([
        ('새 PoB · 독립 선택', '설정', '사용법'),
        ('Tree', '96 현재 / 97 패기 / 98·99 ES / 99 피해 / 100 균형', '선택한 트리에 맞춰 상단 캐릭터 레벨을 직접 변경한다. 패기 조건은 Config에서 최근 발동 여부로 비교한다.'),
        ('Items', '1 현재 · 2 마법봉 · 3 장갑 · 4 둘 다', '현재 96을 기준으로 한 번에 하나만 바꾼다. Skills 번호와 맞출 필요가 없다.'),
        ('Skills', '1 보스 · 2 맵핑 · 3 즉시 맵핑 · 4 즉시 보스', '1·2는 현재 공명, 3·4는 잔류물 효력. 보스에만 절망을 켰다.'),
        ('Config', '보스 1 / 맵핑 6 · 희귀 봉 친화 하락 시 8 / 9', '화염 10 / 5, 위축 10. 화염 0은 7, 이동 Ⅱ는 5. 군주 친화 수동 반영. 플라스크 지속 회복은 게임에서 확인한다.'),
    ])
    pob += note('닌자와 장비 메모로 재구성한 PoB 0.26이다. 로컬 ES 6,964와 닌자 7,370의 차이가 있어 교체 전후 변화량을 본다. 암울한 결과 평균 명중과 지대 유지 시간을 먼저 비교하고 멸망 폭발을 단순 합산하지 않는다.')
    done = '<div id="swap"></div>' + table([
        ('완료 · 재구매 불필요', '적용 내용', '비교용 검색'),
        (link('sapphire','영혼 반짝임 사파이어'), '36130 · ES 14% · 위축 8% · 기절 한계 10% · 처치 마나 2%', '마나 827 기준 처치당 약 16.5. 기존 8카 매물은 종료됐고 동일 조건 10딥은 보류한다.'),
        (link('lavi','라비앙가의 혼백'), '회복량 감소 71% · 20퀄 · 상시 적용', '직접 사용할 수 없다. 보스에서 회복이 부족하면 보관한 수동 플라스크로 비교한다.'),
        (link('imminent','닥쳐오는 멸망'), '임박한 멸망에서 변경 · 마나 203 → 157', '저주 제거 시 발동. 자동 반복 매크로 없이 직접 한 번씩 시전한다.'),
        (link('potency','잔류물 효력 · 대안'), '현재는 잔류하는 공명 유지', '지연 5초가 불편할 때만 즉시 효과로 변경한다. 최대 중첩에서 보스 259.7 → 251.3만.'),
        (link('runes','페룰의 추격의 룬'), '장화 이동 19 → 24% 적용 완료', '룬은 게임 내 화폐 교환소에서 이름으로 검색한다.'),
        (link('bene','자애') + ' · ' + link('ard','아르듀라의 문양'), '세트 Ⅱ · 현실 찢기 4보조 완료', '방패 재사용 회복 48%와 번개 +22%. 보조 장착 전후 재사용 2.24 → 1.85초, 마나 29 → 48.'),
    ])
    runes = table([
        ('확인 완료', '장비', '인게임 기준'),
        ('원소 약화 **40**', '20/23 젬 + 최정점 4 + 저주난자 4 + 태양분열자 4 + 화염꽃 5 + 보강재 2 + 주입 1', '방패 화염 1·냉기 2·번개 1이 모두 적용된다. 세트 Ⅰ에서 원소 약화와 암울한 결과를 확인한다.'),
        ('저주난자 · 화염꽃', '주문 +1, 저주 +1 · 끝없는 눈보라 주입 완료', '화염꽃 상세 복사본의 화염 +4와 점화 시 100은 기본값이다. 화염 퀄리티 25% 적용 후 +5와 125로 계산했다. 기폭제나 주입을 반복하지 않는다.'),
        ('장갑 · 장화', '도이드리의 임기 20퀄 ES 58 · 위축 강도 20%', '바람의 괴성의 냉기 +24%는 타락 옵션이다. 이동 속도 +5%. 페룰 룬 적용 완료.'),
        ('유지할 보강재', '투구 소모 효율 15% · 갑옷 방어 수치 56% · 태양분열자 치명타 피해 보너스 감소 50%와 번개 +22%', 'Ⅰ에서 민첩 84로 착용된다. 이전 잔티피 트리의 민첩 54는 자애의 요구치 62도 충족하지 못한다. 이번에는 태양분열자를 그대로 쓴다.'),
    ])
    tree = table([
        ('순서', '게임에서 선택', '찍는 길 · 숫자는 PoB 노드 ID'),
        ('1 · 독활 보관', '기존 PoB·장비·주얼을 따로 저장', '마을에서 격노·전령·혼의 춤·바람의 무희를 끄고 세트별 독활 분기를 끝에서부터 회수한다. 위축시키는 분해는 지속 피해를 막으므로 독활 사용을 끝낸 다음 찍는다.'),
        ('2 · 전직 8점', '아콘 분기 회수 → 백일몽 → 힘의 선택과 넘실거리는 추위 · 별도 차율라의 선물', '힘의 선택은 보라색 화염. 균열 속으로 유지. 밤의 체화로 정신력 0이 되므로 신성 모독은 켜지 않는다.'),
        ('3 · 공통 109점', '**힘 6 · 민첩 10 · 지능 16** 포함', '지도 아래 몽크 시작점부터 공통 길을 잇는다. Pure Energy·Melding·Patient Barrier·Dampening Shield와 밤의 체화, 마나·저주 노드, 고사·위축시키는 분해, 주얼 세 홈까지 공통이다. 지도에서 색칠한 분기는 남겨 둔다. 두 무기 세트 모두 유지한다.'),
        ('4 · Ⅰ 전용 4점', '61403에서 **기원 효율**', '14231 → 47359 → 43281 → 51934. 발동 주문 피해와 소모 효율을 주력에만 배정한다.'),
        ('5 · Ⅰ 전용 6점', '26885까지 공통 → **사건의 지평선 → 국수 효과**', '59775 → 20782 → 52191 → 57724 → 54883 → 34473. 모든 능력치 +13이 여기 있다. 세트 Ⅰ을 활성화한 뒤 방패를 든다.'),
        ('6 · Ⅱ 전용 7점', '46554에서 왼쪽으로 **힘 → 힘 → 힘 → 지능** → 시간 지배', '62677 → 59362 → 45885 → 54521 → 22185 → 17796 → 12412. 국수 효과가 빠지므로 힘을 먼저 보충한다. 디버프 만료 가속과 재사용 회복 5% + 16%.'),
        ('7 · Ⅱ 전용 3점', '10131 위쪽으로 **박두**', '14127 → 44690 → 55568. 재사용 회복 +10%, 스킬 효과 지속시간 합계 32% 감소. 세트 Ⅰ에서 쓰는 저주와 분리한다.'),
    ])
    tree += note('이전 공통 119점 트리를 이미 찍었다면 Ⅰ의 두 갈래만 끝에서부터 총 10점 회수한다. 패시브 화면에서 무기 세트 Ⅰ 전용 배분으로 10점을 복구하고 Ⅱ 전용 배분으로 나머지 두 갈래를 찍는다. 전직 제외 각 세트 109 + 10 = 119점이다. 공통 119점에 20점을 더 쓰지 않는다.')
    tree += note('색상은 금색 선 Ⅰ, 하늘색 선 Ⅱ, 보라색 홈 주얼이다. 능력치 원은 빨강 힘, 초록 민첩, 파랑 지능이다. 기존 EW40-Ready-96 트리 01의 공통 능력치 선택은 그대로 유지한다.')
    tree += """<a href="EW40-Swap-Tree.svg" target="_blank" rel="noopener"><img src="EW40-Swap-Tree.svg" alt="96레벨 공통 109점과 무기별 10점, 주얼 세 홈" style="display:block;width:100%;max-width:900px;height:auto;margin:16px auto"></a>"""
    tree += table([
        ('홈 위치 · PoB 번호', '넣을 주얼', '구분 방법'),
        ('중앙 아래 · 32671', '**창백한 군주의 요구** · 28딥', 'Conservative Casting 바로 위. Lesser Aegis와 Moderate Bewitchment.'),
        ('왼쪽 위 · 36130', '**영혼 반짝임**', 'Celestial Concoction과 Remnant Attraction 사이. 최대 ES 14%, 위축 강도 8%, 처치 마나 2%.'),
        ('오른쪽 위 · 47055', '**우물의 심장** · 15딥', 'Pure Chaos 왼쪽 위. 독활용 대신 갑옷 ES 53%, 처치 시 생명력 2% 회복, 추가 카오스 12%인 새 주얼을 넣는다.'),
    ])
    tree += note('세 홈을 모두 쓴다. 반경 조건이 없어 세 주얼끼리는 위치를 바꿔도 된다. 군주는 투구·갑옷·장갑·장화로 Aegis 3/3, 투구·저주난자·장화로 Ⅰ에서 Bewitchment 3/5 예상. Ⅱ에서는 주 무기가 빠져 2/5로 가정했다. 착용 후 ES 12% 증가·최대 ES +50·재충전 시작 8% 가속과 저주 소모 효율 12%·시전 속도 12%·저주받은 적 모든 저항 −5%를 확인한다.')
    buy = table([
        ('착용 순서', '구매 장비', '인게임 복사본 기준'),
        ('1 · 투구와 목걸이', '최정점 50딥 · 화염꽃 기존 보유', '최정점은 모든 저주 +4, 카오스 저항 +17%. 스킬 젬의 능력치 요구를 없앤다. 원소 약화에 보이던 지능 157 미충족은 완성 시 해결된다. 방패·갑옷 요구치는 여전히 맞춰야 한다.'),
        ('2 · 반지와 허리띠', '맹공 손가락 3카 · 경악의 회전 20카 · 맹공 묶음 7딥', '두 반지의 마나 재생 합계 134%. 허리띠 저항은 증폭 후 화염 43 / 번개 48 / 카오스 28이다. 자체 호신부 2칸에 2막 보상 1칸을 더해 동결·기절·은 호신부를 유지한다.'),
        ('3 · 지능 확보', '도이드리의 임기 1엑 → 바람의 괴성 5카', '장갑 지능 +15, 장화 +14. 장화는 저주 시전 속도 18%와 냉기 저항 +24%.'),
        ('4 · 지능 121', '키메라의 외투 25딥', 'ES 1,056, 화염 +37%, 제작 냉기 +31%, 초당 생명력 재생 29.6. 타락 3홈 그대로 사용한다.'),
        ('5 · 주 무기 세트', '저주난자 15딥 → 태양분열자 4딥', '지능 60 / 민첩 83. 주문 피해 44% 증폭, 시전 속도 18%, 처치 시 생명력 10 손실. 새 우물의 처치 회복 2%로 보완한다.'),
        ('6 · 이동 세트만', 'Ⅱ에 자애 + 아르듀라의 문양', 'Ⅰ의 장비를 건드리지 말고 두 번째 무기 칸에 장착한다. Ⅱ 전용 힘 노드 세 개를 찍은 후 검을 든다. Ⅰ·Ⅱ 양쪽에서 갑옷과 장화가 활성화돼야 한다.'),
    ])
    buy += note('기존 거래 메모 13건 합계 147딥 + 33카 + 1엑. 이전 화염꽃 22딥과 별도 보강재·주입·보조젬 비용은 제외했다.')
    skills = table([
        ('권장 키 · 무기 지정', '연결 순서', '세팅과 운용'),
        ('우클릭 · **Ⅰ만**', '원소 약화 20/23 → 40 · 도이드리의 파멸 · 닥쳐오는 멸망 · 효율 II · 연속 주문 · 위축의 손길', '5홈 그대로. 파멸 보유 확인. 현재 5종 연결을 유지한다. 무리 앞이나 보스 발밑에 깐다.'),
        ('휠 클릭 · **Ⅰ만**', '절망 19/20 → 27 · 효율 II · 의식의 저주 · 고조된 저주 · 지속시간 연장 II · 카오스 숙련', '기존 독활의 절망을 재사용한다. 집중된 저주를 의식의 저주로 바꾸고 Ⅱ 전용 설정을 지운다. 효율 II는 두 저주에 한 개씩 필요하다. 저주 한도 2, 시간의 사슬은 제외한다.'),
        ('마우스 옆 Q · **Ⅱ만**', '현실 찢기 · 재사용 대기시간 회복 II → 빠른 공격 II → 범위 확대 II → 유예', '자애 부여 18레벨. 홈이 적으면 앞부터 연결한다. 범위와 유예는 주변 적을 견제한다. 이동 거리 증가로 계산하지 않는다. 검의 점화와 치명타는 주력 폭발에 더하지 않는다.'),
        ('R · **Ⅰ·Ⅱ 공통**', '균열 속으로 20 · 풍부한 잔류물 II · 조화로운 잔류물 II · **잔류하는 공명**', '보라색 화염을 회수한다. 잔류물 효력은 효과 +25%에 즉시 적용된다. 현재 잔류하는 공명은 +40%지만 5초 지연된다. 같은 계열이라 둘 중 하나만 쓴다.'),
    ])
    skills += note('G 스킬 창에서 각 스킬의 세부 설정을 열어 사용할 무기 세트만 체크한다. Q로 빈 방향에 돌진 → 우클릭으로 Ⅰ 복귀 → 지대가 유지되면 이동한다. 보스는 휠 절망 → 우클릭 두 번 → 회피. 수동 무기 교체 없이 돌아오는지 마을 밖에서 먼저 확인한다. Ⅱ에 머물면 태양분열자의 최대 저항과 치명타 방어가 빠진다.')
    skills += note('절망 152 + 원소 약화 157 × 2 = 마나 466. 돌진까지 쓰면 두 세트 합산 소모는 약 514다. 라비앙가로 유지한다. 수동 플라스크 사용 시 E로 배정한다. 사건의 지평선은 카오스 스킬 사용 시 생명력·ES를 각각 3% 잃게 하므로 Ⅱ에서는 뺐다. Ⅰ에서 절망을 불필요하게 연타하지 않는다.')
    test = table([
        ('세팅 확인', 'PoB 0.26 예상치', '기준'),
        ('Ⅰ · 저주', '힘 50 / 민첩 84 / 지능 171 · 생명력 1,492 · ES 6,964', '저항 화/냉/번/카 76 / 78 / 77 / 85%, 상한 전 92 / 95 / 78 / 122%. 밤의 수호 1,060 별도. 마나 827, 재생 136.6/초.'),
        ('Ⅱ · 이동', '힘 52 / 민첩 71 / 지능 176 · 생명력 1,496 · ES 약 7,120', '자애 요구 44/62 충족. 저항 75 / 75 / 75 / 85%. 태양분열자의 최대 저항 +1/+3/+2와 치명타 방어, 저주난자의 저주 보너스가 빠진다. Ⅱ는 이동 직후 복귀한다.'),
        ('현실 찢기', '**2.244초 → 1.848초** · 약 18% 단축', '같은 분기 트리에서 보조젬 교체 전후를 비교했다. 기본 4초에 회복 II 40%, 방패 48%, 전용 패시브 31% 적용. PoB 틱 반영값이며 실제 교체 시간은 별도다.'),
        ('잔류물 효력 비교 · Skills 4 · 절망 · 위축 10', '보라색 화염 0 / 5 / 10개 → **107.9 / 179.6 / 251.3만**', 'Config 7 / 6 / 1 순서. 암울한 결과만 계산한다. 현재 공명은 화염 10개에서 259.7만이다. 같은 보조라면 분기 전후 주력 딜은 같다.'),
        ('잔류물 효력 비교 · Skills 4 · 화염 10개', '위축 0 / 5 / 10 → 139.6 / 195.4 / 251.3만', 'Config 4 / 3 / 1. 군주 친화를 수동 적용했다. PoB가 자체 지원하면 Config 2로 중복을 피한다. 이동은 무기 Ⅱ·현실 찢기·Config 5로 본다.'),
    ])
    test += note('인게임 확인 순서 · 무기를 각각 꺼내 장비가 비활성화되지 않는지와 번개 저항 확인 → Q 후 우클릭 복귀 → 원소 약화 40과 두꺼비 지대 두 곳 → 보스 절망 병행. 장갑의 추가 시전 시간 0.1초, 적의 이동과 도약 빗나감, 중첩 유지율로 실제 딜은 달라진다. 기존 독활은 테스트가 끝날 때까지 보관한다.')
    titles = ('최정점 +4', '원소 약화 20', '저주난자', '태양분열자 · 지능 전환 40% · 2홈 · 원소 합계 4 이상',
              '갑옷', '우물의 심장', '허리띠 2칸', '냉기 반지', '모든 저항 반지', '바람의 괴성', '도이드리의 임기', '사파이어',
              '효율 투구', '21 젬', '대체 무기', '처치 회복', '군주 Aegis', '군주 Arcana', '화염꽃',
              '최정점 +5', '절망 21', '카오스 +4 · 주문 +1 · 2홈', '집중구', '주문 +4 목걸이', '분광기')
    links = dict(zip(ORDER, titles, strict=True))
    def buttons(keys):
        return '<div class="jumps">' + ''.join(external(URLS[k], links[k] + ' ↗') for k in keys) + '</div>'
    later = '<div id="shield"></div>' + note('아래는 주 무기 세트 Ⅰ의 교체용이다. 지능 전환 방패를 사도 현재 자애에 민첩 62가 필요하다. 보유 태양분열자로 진행한다.') + buttons(['shield'])
    later += '<details><summary>다른 부위 교체용 조건 검색 · 구매 완료</summary>' + buttons([k for k in ORDER[:19] if k != 'shield']) + '</details>'
    later += '<details><summary>장기 목표 · 절망 40 · 지금은 구매 보류</summary>' + buttons(ORDER[19:]) + note('원소 약화 40 파밍을 계속한다. 절망 21 + 투구 5 + 무기 7(기본 5와 룬 2) + 목걸이 4 + 집중구 1 + 주입 1 + 분광기 1은 후보 조합이다. 타락 젬 레벨의 발동 스킬 반영과 요구 능력치를 전환 직전에 다시 계산한다. 절망 주력 7명은 모두 사건의 지평선을 제외했다. 국수 효과와 방패 요구치까지 함께 재설계한다.') + '</details>'
    refs = [('https://poe2db.tw/kr/Dynamism', '패기'), ('https://poe2db.tw/kr/Legacy_of_Cursecarver', '저주난자의 유산'),
            ('https://poe2db.tw/kr/Imminent_Doom','닥쳐오는 멸망'), ('https://poe2db.tw/kr/Laviangas_Spirits','라비앙가'),
            ('https://poe2db.tw/kr/Farruls_Rune_of_the_Chase','페룰 룬'), ('https://poe2db.tw/kr/Chayulas_Catalyst','차율라의 기폭제'),
            ('https://poe2db.tw/kr/Fenumus_Rune_of_Spinning','회전의 룬'), ('https://poe2db.tw/kr/Fenumus_Rune_of_Draining','고갈의 룬'),
            ('https://poe2db.tw/kr/Tear_Through_Reality', '현실 찢기'), ('https://poe2db.tw/kr/Crest_of_Ardura', '아르듀라'),
            ('https://poe2db.tw/kr/Remnant_Potency', '잔류물 효력'), ('https://poe2db.tw/kr/Remnant_Resonance', '잔류하는 공명'),
            (URLS['ninja'], '96레벨 닌자'), (URLS['ref1'], 'malynamanana'), (URLS['ref2'], 'BDConquerorsMonk'),
            (URLS['currency'], '교환비'), ('https://poe2db.tw/kr/Soul_Core_of_Zantipi', '잔티피'),
            ('https://poe2db.tw/kr/Perfect_Storm_Rune', '완벽한 폭풍 룬'), ('https://poe2db.tw/kr/Doedres_Undoing', '파멸과 폭발'),
            ('https://poe2db.tw/kr/Endless_Blizzard', '주입 재료'), ('https://poe2db.tw/kr/Embrace_the_Night', '밤의 체화'),
            ('https://poe2db.tw/us/Pale_Sovereigns_Demand', '군주 주얼'),
            ('https://gall.dcinside.com/mgallery/board/view/?id=poe2&no=491678&exception_mode=recommend&page=1', '절망 40 공략'),
            ('https://claude.ai/artifact/2k1JtL99pttEHTVHbx2Yii#budget', '냥현이 가이드')]
    return layout('transition', panel('gem', '원소 약화 40 · 파밍 중', intro, more('#upgrades', '다음 장비'))
                  + panel('gear', '다음 장비 · 마법봉 우선', upgrades, more('#pob', 'PoB 비교'), anchor='upgrades')
                  + panel('target', '97~100레벨 · 패기와 에너지 보호막', growth, anchor='growth')
                  + panel('star', 'PoB 비교 방법', pob, more('EW40-Farm-96-100.txt', '코드 열기'), anchor='pob')
                  + panel('gem', '젬 연결과 보스 운용', skills, anchor='skills')
                  + panel('gear', '적용 완료 · 주얼과 플라스크', done, anchor='done')
                  + panel('star', '주력 세트 Ⅰ · 보강재와 주입', runes, anchor='runes')
                  + panel('target', '현재 96레벨 패시브와 주얼 위치', tree, anchor='tree')
                  + panel('target', '세트 전환과 잔류물 효력 비교', test, anchor='test')
                  + panel('gear', '초기 구매 기록', '<details><summary>장비 착용 순서와 구매가</summary>' + buy + '</details>', anchor='buy')
                  + panel('star', '예비 검색 · 절망 40은 장기 목표', later, anchor='later')
                  + '<div class="jumps">' + ''.join(external(url, label + ' ↗') for url, label in refs) + '</div>',
                  '원소 약화 40 · 2026.12.24 닌자와 카카오 거래소 기준', level=96)
