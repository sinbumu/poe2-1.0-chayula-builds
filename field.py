"""Field notes for the 94 post-Rage snapshot. All filters run locally."""
import json
from urllib.parse import quote

from pages import external, layout, note, panel, table

# Short, literal alternatives taken from Korean waystone modifiers.
MODS = [
    ('저항 최대치', '최대 저항 감소'),
    ('저항 관통', '원소 저항 관통'),
    ('보호막 회복', '생명력·ES 회복 감폭'),
    ('감전 지대', '감전 지대'),
    ('치명타 피해', '치명타 피해 증가'),
    ('투사체', '추가 투사체'),
    ('정확도', '몬스터 정확도'),
    ('충전량', '플라스크 충전 감소'),
    ('출혈', '지혈 미착용 · 출혈'),
]

# Trade expresses reduced charge cost as negative increased cost.
COST = (388617051, 'max', -27)
RECOVERY = (700317374, 'min', 65)
FLASKS = [
    ('생명력', (886931978, 'min', 90), COST, '생명력 · 기본', '낮은 생명력에서 회복 90% 이상 증폭 · 소모 27% 이상 감소',
     '1카', '95% / 27%도 1카. 겁쟁이의 유물을 유지하면 같은 가격에서 증폭 수치가 큰 것부터.'),
    ('마나', RECOVERY, (3196823591, 'min', 60), '마나 · 맵핑', '회복량 65% 이상 증가 · 충전량 60% 이상 증가',
     '1카', '67% / 60% 확인. 몬스터를 계속 처치하며 독 폭발 화살을 연사할 때.'),
    ('마나', RECOVERY, COST, '마나 · 보스', '회복량 65% 이상 증가 · 소모 27% 이상 감소',
     '5~7엑', '66% / 27% 확인. 추가 몬스터가 적어 충전을 얻기 힘든 장기전에서 교체.'),
    ('생명력', (1526933524, None, None), COST, '생명력 · 응급', '즉시 회복 · 소모 27% 이상 감소',
     '20연금 또는 3카', '회복량 50% 감소로 기본 회복량이 460이 됩니다. 연속 피격 때 회복이 늦어 죽는다면 선택.'),
]


def trade_url(resource, prefix, suffix):
    filters = []
    for stat, bound, value in (prefix, suffix):
        mod = {'id': f'explicit.stat_{stat}'}
        if bound:
            mod['value'] = {bound: value}
        filters.append(mod)
    query = {'status': {'option': 'securable'}, 'stats': [{'type': 'and', 'filters': filters}],
             'type': f'극한의 {resource} 플라스크'}
    return market_url(query)


def market_url(query):
    data = json.dumps({'query': query, 'sort': {'price': 'asc'}}, ensure_ascii=False, separators=(',', ':'))
    return 'https://poe.kakaogames.com/trade2/search/poe2/Conquerors%20of%20Wraeclast?q=' + quote(data)


def waystones(*, curse=False):
    mods = MODS if not curse else MODS[:7] + [('저주 효과', '저주 효과 변화'), ('출혈', '출혈')]
    boxes = ''.join(f'<label><input type="checkbox" value="{word}"{" checked" if i < 3 else ""}>{title}</label>'
                    for i, (word, title) in enumerate(mods))
    base = '|'.join(word for word, _ in mods[:3])
    body = f"""
    <p>식별한 한글 경로석 탭에서 Ctrl+F로 검색하세요. 기본 설정에서는 <strong>밝게 뜬 경로석을 빼세요.</strong></p>
    <div id="waystone-tool">
      <div class="presets" hidden>
        <button type="button" data-count="3">일반 파밍</button>
        <button type="button" data-count="7">레벨업</button>
        <button type="button" data-count="8">레벨업 + 충전 감소</button>
      </div>
      <div class="mod-list" hidden>{boxes}</div>
      <label for="way-pattern" id="way-label">위험 옵션이 하나라도 있는 경로석 강조</label>
      <div class="way-line">
        <textarea id="way-pattern" rows="2" readonly spellcheck="false">"{base}"</textarea>
        <button type="button" class="cta" id="way-copy" hidden>정규식 복사</button>
      </div>
      <div class="way-actions" hidden>
        <label><input type="checkbox" id="way-invert">선택한 옵션이 없는 경로석만 강조</label>
        <span role="status" id="way-status"></span>
      </div>
      <details hidden><summary>경로석 문구로 미리 검사하기</summary>
        <p>게임에서 경로석 하나를 Ctrl+C로 복사한 뒤 붙여넣으세요. 선택한 문구만 이 브라우저에서 비교합니다.</p>
        <textarea id="way-item" aria-label="경로석 아이템 문구" rows="4" placeholder="플레이어 저항 최대치 -7%"></textarea>
        <p id="way-result" aria-live="polite"></p>
      </details>
    </div>
    <p><strong>일반 파밍</strong> · 최대 저항 75%가 68%가 되면 동일 원소 피해를 28% 더 받습니다. 관통과 겹치면 특히 위험합니다. ‘보호막 회복’은 생명력·ES 동시 감폭만 잡고 재사용 대기시간 감폭은 통과시킵니다.</p>
    <p><strong>레벨업</strong> · 감전 지대, 치명타 피해, 추가 투사체, 정확도까지 보수적으로 거릅니다. 회피가 뚫릴 때의 연속 피격을 줄이는 선택입니다. 마나가 자주 바닥나면 플라스크 항목도 켜세요. 지혈을 빼면 프리셋을 고른 후 출혈을 추가하세요.</p>
    """
    if curse:
        body = body.split('<p><strong>일반 파밍')[0].replace('레벨업 + 충전 감소', '레벨업 + 저주')
        body += note('저주 효과가 바뀌는 지도와 마나·ES 회복 감폭을 확인한다. 라비앙가를 쓰는 동안에는 충전량 감소보다 회복 감폭을 우선한다. 검색 문구는 부분 일치이므로 서판과 미식별 속성도 직접 확인한다.')
    else:
        body += note('저주 효과 감소 100% 유지 기준으로 지역 저주는 기본 통과. 몬스터에게 적용되는 저주 효과 감폭은 절망을 약화시킵니다. 미식별 옵션과 서판 효과는 별도로 확인하세요.')
    return panel('map', '경로석 정규식', body, external('https://poe2db.tw/kr/Waystones', '한글 속성 ↗'), 'maps')


def gems():
    body = note('94레벨 닌자에서 가스와 절망 5홈, 독 폭발과 종양 모두 타락 포함 21/20, 종양의 범위 집중 적용을 확인했습니다. 남은 후보는 덩굴과 바람의 무희입니다.')
    body += table([
        ['스킬 · 진행', '다섯 번째 보조 젬', 'PoB 변화', '투자 판단'],
        ['완료 · 가스 화살 Ⅰ', '**지속시간 연장 II**', '구름 5.97초 · 마나 133',
         '구름이 남아 있는 동안 재설치 횟수를 줄입니다. 이동이 잦은 보스나 마나 부족 시 효율 II로 133 → 67.'],
        ['완료 · 절망 Ⅱ', '**지속시간 연장 II**', '저주 9.21 → 12.44초 · 마나 189 → 228',
         '지팡이 21레벨 기준. 재시전과 무기 전환을 줄입니다. 한 번에 끝나는 전투가 많다면 보류.'],
        ['선택 · 덩굴 화살 Ⅰ', '**효율 II**', '마나 85 → 51 · 지속 14.52초 유지',
         '세 스킬을 연달아 쓸 때 34 절약. 덩굴을 가끔만 쓴다면 네 개 유지.'],
        ['선택 · 바람의 무희', '**범위 확대 II**', '반격 반경 2.0 → 2.4m · 활 세트 정신력 잔여 5',
         '회피 수치는 그대로. 밀어내기 범위가 필요하면 꿰뚫기를 먼저 교체해 시험.'],
    ])
    body += """<p><strong>보스 시작</strong> · 절망 Ⅱ → 가스 Ⅰ → 구름 위에 종양 1~2회 → 독 폭발 연사. 덩굴은 여유가 있을 때 추가합니다. 덩굴에 효율 II를 넣으면 절망·가스·덩굴 각 1회의 합산 마나는 446 → 412입니다. 가스도 효율 II로 바꾸면 346입니다.</p>
    <details><summary>현재 0~3개인 스킬과 이미 완료된 스킬</summary>"""
    body += table([
        ['스킬', '장착 수', '현재 계획'],
        ['균열 속으로', '3', '잔류물 효력 · 조화로운 잔류물 II · 풍부한 잔류물 II 유지. 전직 스킬이라 오브 구매 대상에서 제외.'],
        ['혼의 춤', '2', '재사용 대기시간 회복 II · 극한타격 I 유지. 이미 정신력 42 점유.'],
        ['역병의 전령', '1', '카오스 숙련 유지. 확산이 원활해 추가 홈 투자 보류.'],
        ['영원한 격노', '0', '단독 유지. 활 세트 202/207이라 점유가 5를 넘게 늘면 다른 버프가 꺼질 수 있습니다.'],
        ['독 폭발 화살 · 맹독성 종양 · 아콘 오브 차율라', '각 5', '보조 젬 구성 유지. 다음 딜 투자는 첫장의 주력 젬·장비 계획을 따릅니다.'],
    ])
    body += """</details><p>12월 20일 우물 교체 전 <a href="Charms-94.xml" download>Lv.94 PoB ↓</a>에서 한 항목씩 비교한 예상치입니다. 지속시간 증가는 중독 DPS 배율에 포함하지 않았습니다.</p>"""
    return panel('gem', '보조 젬 5홈 순서', body, external('https://poe2db.tw/kr/Perfect_Jewellers_Orb', '오브 설명 ↗'), 'gems')


def flasks():
    body = note('두 플라스크 모두 교체 완료. 생명력은 20퀄 유지, 마나는 11%에서 20%까지 유리직공의 방울로 마무리하세요. 아래는 대체품과 보스용 검색입니다.')
    rows = [['카카오 즉시 구입 ↗', '극한의 플라스크 검색 조건', '확인 호가', '선택 기준']]
    for resource, prefix, suffix, label, stats, price, advice in FLASKS:
        rows.append([f'[{label} ↗]({trade_url(resource, prefix, suffix)})', stats, price, advice])
    body += table(rows)
    body += """<p><strong>생명력</strong> · 현재 퀄리티 20%, 낮은 생명력에서 회복 100% 증폭, 소모 31% 감소. 겁쟁이의 유물로 낮은 생명력 조건을 충족합니다.</p>
    <p><strong>마나</strong> · 현재 퀄리티 11%, 회복량 +69%, 충전량 +61%. 맵핑용으로 유지합니다. 독 폭발 화살 연사 시 초당 약 127를 소모하고 자연 재생은 약 46이라 흡수·잔류물 없이 계속 쏘면 부족합니다.</p>
    <p>2026.12.19 저녁 · 레이클라스트의 정복자들 · 가격은 조회 시점의 매물입니다. 충전 소모량은 거래소에서 증가 최대 −27로 검색합니다. 타락한 저퀄리티 매물은 피하세요.</p>"""
    return panel('life', '생명력과 마나 플라스크', body, external('https://poe2db.tw/kr/Cowards_Legacy', '벨트 조건 ↗'), 'flasks')


COHORT = ('https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula'
          '&skills=Poisonburst+Arrow%2CToxic+Growth&items=Voltaxic+Rift%2CCoward%27s+Legacy'
          '&spiritgems=Eternal+Rage&min-level=90&sort=dps')
RITES = COHORT.replace('Legacy&', 'Legacy%2CRite+of+Passage&')
PROFILE = 'https://poe.ninja/poe2/builds/conquerorsofwraeclast/character/'
CHARMS = [
    ('해동', '태동하는 희망', [(828533480, 24)], '태동하는 희망', '4~5카', '처치 충전 확률 24% 이상. 동결 시 면역과 ES 재충전 시작.'),
    ('은', '도끼의 추락', [], '도끼의 추락', '134~136카', '감속을 받을 때 발동. 기본 3초 동안 감속 무시와 맹공.'),
    ('은', '', [(2541588185, 35), (388617051, -27)], '마법 은 호신부', '30카 · 1딥', '지속시간 +35% 이상, 소모 27% 이상 감소. 감속이 잦은지 먼저 시험. 맹공 없음.'),
    ('소화', '베이라의 비통', [], '베이라의 비통', '3~5엑', '점화 시 면역과 점화 지대 생성. 점화가 잦은 지도에서만 교체.'),
    ('돌', '', [(2676834156, 370), (388617051, -27)], '가호 돌 호신부', '30~35카', '가호 370 이상, 소모 27% 이상 감소. 연속 기절 대응용. 현재 돌도 충분.'),
    ('황금', '통과의례', [(3181677174, 13)], '통과의례 · 독사', '15초 133딥 · 17초 136딥 · 20초 140딥', '13초 이상 검색. 20초와 15초의 차이가 7딥이면 20초 우선.'),
    ('황금', '통과의례', [(3685424517, 16)], '통과의례 · 수사슴', '18초 169딥 · 20초 171딥', '16초 이상 검색. 원소 저항 최대치와 이동 속도를 함께 원할 때.'),
    ('황금', '통과의례', [(3463873033, 16)], '통과의례 · 소', '17초 132딥 · 19초 134딥', '16초 이상 검색. 받는 피해 8% 감소, 둔화 효과 감소. 보스용 상시 방어로 계산하지 않음.'),
]


def charm_url(base, name, stats):
    filters = [{'id': f'explicit.stat_{stat}', 'value': {'max' if n < 0 else 'min': n}}
               for stat, n in stats]
    query = {'status': {'option': 'securable'}, 'stats': [{'type': 'and', 'filters': filters}],
             'type': base + ' 호신부'}
    if name:
        query['name'] = name
    return market_url(query)


def charms():
    body = note('12월 20일 · Lv.94 격노 독활. 첫 구매는 태동하는 희망. 돌은 유지하고, 일반 지도에서 지혈 자리에 도끼의 추락을 시험하세요. 통과의례는 독사 20초가 장기 목표입니다.')
    body += """<p>현재 생명력 2,158 · 에너지 보호막 1,485 · 닌자 회피 57%. 겁쟁이의 유물 2칸과 액트 2 보상 1칸으로 총 3칸입니다. 벨트의 소모 감소는 플라스크에만 적용됩니다.</p>"""
    body += table([
        ['상황', '해동 자리', '돌 자리', '은 / 지혈 자리'],
        ['현재 장착', '태동하는 희망 · 처치 충전 25%', '가호 313 · 초당 충전 0.15', '도끼의 추락 · 감속 시 맹공'],
        ['레벨업 · 출혈 지역', '**태동하는 희망**', '현재 돌 유지', '지혈로 교체'],
        ['일반 맵핑', '**태동하는 희망**', '현재 돌 유지', '**도끼의 추락** · 감속이 드물면 지혈 복귀'],
        ['고밀도 파밍', '**태동하는 희망**', '기절이 적으면 도끼의 추락, 잦으면 돌', '**통과의례 · 독사**'],
        ['단독 보스', '태동하는 희망 또는 기존 해동', '돌 유지', '출혈이면 지혈 · 점화면 베이라의 비통'],
    ])
    body += """<p><strong>돌은 유지하고 출혈 맵용 지혈을 보관하세요.</strong> 태동하는 희망은 동결될 때 재충전을 시작합니다. 즉시 ES가 차지는 않고 다시 맞으면 끊길 수 있습니다. 기존 해동보다 기본 지속시간이 짧고 사용 시 충전 40을 모두 씁니다. 지혈을 뺀 상태에서 출혈 맵을 돌 때는 상단 경로석 필터에서 출혈도 선택하세요.</p>"""
    body += '<h3>같은 격노 독활에서 무엇을 썼나</h3>'
    body += """<p>90레벨 이상 차율라 · 전도성 균열 · 겁쟁이의 유물 · 영원한 격노 · 독 폭발 화살과 맹독성 종양. 12월 20일 닌자 214명과 표시 DPS 순 상위 20명의 공개 PoB를 비교했습니다. 한 캐릭터가 여러 항목에 포함됩니다.</p>"""
    body += table([
        ['호신부', '214명 중 닌자 표시', '상위 20명 실착', '해석'],
        ['태동하는 희망', '52%', '13명', '나머지 7명도 일반·마법 해동을 장착. 동결 대응은 20명 전원 유지.'],
        ['도끼의 추락', '17%', '9명', '감속 시 맹공으로 스킬 속도 +20%, 이동 속도 +10%. 감속이 없으면 발동하지 않음.'],
        ['베이라의 비통', '36%', '6명', '점화 대응용. 독 화살의 상시 피해 증가로 계산하지 않음.'],
        ['통과의례', '8명 · 약 4%', '**5명 모두 독사**', '전체 8명은 독사 7명과 소 1명. 상위 5명의 독사는 13·15·16·18·18초.'],
    ])
    body += '<p>착용 예시 · ' + external(PROFILE + 'D3Leonidas-0607/Max_chonk', 'Max_chonk') + '는 희망·베이라·독사 15초, ' + external(PROFILE + 'Mausie27-7620/NoosafeWord', 'NoosafeWord') + '는 희망·도끼·독사 16초. 표본은 조회 당시 착용 상태이며 순위와 호신부 효과의 인과관계는 알 수 없습니다.</p>'
    body += '<div class="jumps">' + external(COHORT, '동일 세팅 닌자 ↗') + external(RITES, '통과의례 착용자 ↗') + '</div>'
    body += '<h3>통과의례 140딥 · 우물 교체 전 비교 기록</h3>'
    body += """<p>희귀·고유 적 처치 시 충전 80을 소모합니다. 황금 호신부의 희귀도 15% 효과는 기본 1초이고, 별도 혼백 시간은 매물의 ‘사용 시 ○초 동안’으로 확인합니다. 첫 희귀를 잡기 전이나 추가 몬스터 없는 보스에선 새로 발동하지 않습니다.</p>"""
    body += table([
        ['PoB 설정', '독 폭발 중독 DPS', '기본 대비', '발동 중 효과'],
        ['01 · 교체 전 가정', '126.17만', '기준', '기만의 가면 · 독 폭발 20/20 · 격노 30 · 위축 10'],
        ['02 · 독사', '**163.80만**', '**+29.8%**', '추가 카오스 피해 20% · 중독 강도 50% 증가 · 피해 30% 증가'],
        ['03 · 수사슴', '129.39만', '+2.5%', '추가 번개 피해 20% · 최대 원소 저항 75 → 78% · 스킬 속도 +10% · 이동 속도 +5%'],
        ['04 · 도끼의 추락', '132.38만', '+4.9%', '맹공 중 초당 공격 2.06 → 2.33회. 장시간 상시 유지 전제 금지.'],
    ])
    body += """<p>위 수치는 버프가 켜진 순간의 PoB 비교입니다. 소환된 혼백의 별도 공격은 제외했습니다. 닌자 표시 DPS나 실제 맵 평균과 다릅니다. 독사 가동률이 50%라면 단순 시간 가중 상승폭은 약 14.9%입니다.</p>
    <p><strong>구매 기준</strong> · 독 폭발과 종양 21/20은 이미 장착했습니다. 일반 무리가 이미 한 발에 정리된다면 통과의례 구입은 미루세요. 희귀가 연속으로 나오는 구간에서 딜이 부족하고 기절·출혈 대응 한 칸을 내줄 수 있을 때 독사를 권합니다.</p>
    <div class="jumps"><a href="Charms-94.xml" download>94 PoB 비교 파일 ↓</a><a href="Charms-94.txt">가져오기 코드</a></div>
    <p>12월 19일 PoB에 우물 교체 전 닌자의 패시브와 젬, 플라스크 변경을 반영한 재구성본입니다. Configuration에서 01~04 중 하나만 선택하세요. 실제 호신부는 그대로 두고 발동 효과만 모의 적용했습니다.</p>"""
    body += '<h3>호신부 거래소 · 즉시 구입</h3>'
    rows = [['카카오 검색 ↗', '12월 20일 확인 호가', '매물 선택 시 확인']]
    for base, name, stats, label, price, advice in CHARMS:
        rows.append([f'[{label} ↗]({charm_url(base, name, stats)})', price, advice])
    body += table(rows)
    body += '<p>호가는 조회 당시의 매물입니다. 통과의례는 이름만 보고 구매하지 말고 혼백과 초 수를 대조하세요. ' + external('https://poe2db.tw/kr/Rite_of_Passage', '통과의례 속성 ↗') + ' · ' + external('https://poe2dictionary.com/ko/patch-notes/release/683/', '1.0 혼백 변경 ↗') + ' · ' + external('https://poe2db.tw/kr/Charms', '호신부 효과 ↗') + '</p>'
    return panel('star', '호신부 3칸과 통과의례', body, anchor='charms')


def guide():
    jumps = """<div class="jumps"><a href="#maps">경로석 필터</a><a href="#charms">호신부 · 통과의례</a><a href="#gems">보조 젬 5홈</a><a href="#flasks">플라스크 거래</a></div>"""
    return layout('bow-field', jumps + waystones() + charms() + gems() + flasks(), '전도성 균열 · 겁쟁이의 유물 · 격노 독활의 맵핑과 보스 준비', level=94)
