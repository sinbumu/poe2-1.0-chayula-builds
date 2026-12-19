"""Field notes for the 93 post-Rage snapshot. All filters run locally."""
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
    ('플라스크', '플라스크 충전 감소'),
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
    data = json.dumps({'query': query, 'sort': {'price': 'asc'}}, ensure_ascii=False, separators=(',', ':'))
    return 'https://poe.kakaogames.com/trade2/search/poe2/Conquerors%20of%20Wraeclast?q=' + quote(data)


def waystones():
    boxes = ''.join(f'<label><input type="checkbox" value="{word}"{" checked" if i < 3 else ""}>{title}</label>'
                    for i, (word, title) in enumerate(MODS))
    base = '|'.join(word for word, _ in MODS[:3])
    body = f"""
    <p>식별한 한글 경로석 탭에서 Ctrl+F로 검색하세요. 기본 설정에서는 <strong>밝게 뜬 경로석을 빼세요.</strong></p>
    <div id="waystone-tool">
      <div class="presets" hidden>
        <button type="button" data-count="3">일반 파밍</button>
        <button type="button" data-count="7">레벨업</button>
        <button type="button" data-count="8">충전 감소까지 제외</button>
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
    <p><strong>레벨업</strong> · 감전 지대, 치명타 피해, 추가 투사체, 정확도까지 보수적으로 거릅니다. 회피가 뚫릴 때의 연속 피격을 줄이는 선택입니다. 마나가 자주 바닥나면 플라스크 항목도 켜세요.</p>
    """
    body += note('저주 효과 감소 100% 유지 기준으로 지역 저주는 기본 통과. 몬스터에게 적용되는 저주 효과 감폭은 절망을 약화시킵니다. 미식별 옵션과 서판 효과는 별도로 확인하세요.')
    return panel('map', '경로석 정규식', body, external('https://poe2db.tw/kr/Waystones', '한글 속성 ↗'), 'maps')


def gems():
    body = note('완벽한 쥬얼러 오브가 하나면 가스 화살부터. 보스가 오래 살아 절망을 자주 다시 건다면 절망부터. 닌자에는 장착한 보조 젬만 보여서 게임에서 빈 홈을 먼저 확인하세요.')
    body += table([
        ['스킬 · 현재 보조 4개', '다섯 번째 보조 젬', 'PoB 변화', '투자 판단'],
        ['1 · 가스 화살 Ⅰ', '**지속시간 연장 II**', '구름 4.42 → 5.97초 · 마나 102 → 123',
         '구름이 남아 있는 동안 재설치 횟수를 줄입니다. 이동이 잦은 보스나 마나 부족 시 효율 II로 102 → 62.'],
        ['2 · 절망 Ⅱ', '**지속시간 연장 II**', '저주 9.21 → 12.44초 · 마나 189 → 228',
         '지팡이 21레벨 기준. 재시전과 무기 전환을 줄입니다. 한 번에 끝나는 전투가 많다면 보류.'],
        ['3 · 덩굴 화살 Ⅰ', '**효율 II**', '마나 85 → 51 · 지속 14.52초 유지',
         '세 스킬을 연달아 쓸 때 34 절약. 덩굴을 가끔만 쓴다면 네 개 유지.'],
        ['4 · 바람의 무희', '**범위 확대 II**', '반격 반경 2.0 → 2.4m · 활 세트 정신력 잔여 5',
         '회피 수치는 그대로. 밀어내기 범위가 필요하면 꿰뚫기를 먼저 교체해 시험.'],
    ])
    body += """<p><strong>보스 시작</strong> · 절망 Ⅱ → 가스 Ⅰ → 구름 위에 종양 1~2회 → 독 폭발 연사. 덩굴은 여유가 있을 때 추가합니다. 추천 세 가지를 모두 넣으면 절망·가스·덩굴 각 1회의 합산 마나는 376 → 402입니다. 가스를 효율 II로 바꾸면 341입니다.</p>
    <details><summary>현재 0~3개인 스킬과 이미 완료된 스킬</summary>"""
    body += table([
        ['스킬', '장착 수', '현재 계획'],
        ['균열 속으로', '3', '잔류물 효력 · 조화로운 잔류물 II · 풍부한 잔류물 II 유지. 전직 스킬이라 오브 구매 대상에서 제외.'],
        ['혼의 춤', '2', '재사용 대기시간 회복 II · 극한타격 I 유지. 이미 정신력 42 점유.'],
        ['역병의 전령', '1', '카오스 숙련 유지. 확산이 원활해 추가 홈 투자 보류.'],
        ['영원한 격노', '0', '단독 유지. 활 세트 202/207이라 점유가 5를 넘게 늘면 다른 버프가 꺼질 수 있습니다.'],
        ['독 폭발 화살 · 맹독성 종양 · 아콘 오브 차율라', '각 5', '보조 젬 구성 유지. 다음 딜 투자는 첫장의 주력 젬·장비 계획을 따릅니다.'],
    ])
    body += """</details><p>12월 19일 <a href="Farm-93.xml" download>Lv.93 PoB 원본 ↓</a>에서 한 항목씩 비교한 예상치입니다. 지속시간 증가는 중독 DPS 배율에 포함하지 않았습니다.</p>"""
    return panel('gem', '보조 젬 5홈 순서', body, external('https://poe2db.tw/kr/Perfect_Jewellers_Orb', '오브 설명 ↗'), 'gems')


def flasks():
    body = note('맵핑은 생명력 기본형과 마나 맵핑형 두 개로 시작하세요. 확인한 호가 합계 2카오스. 교체할 마법 플라스크를 고른 뒤 유리직공의 방울로 퀄리티 20%를 맞추세요.')
    rows = [['카카오 즉시 구입 ↗', '극한의 플라스크 검색 조건', '확인 호가', '선택 기준']]
    for resource, prefix, suffix, label, stats, price, advice in FLASKS:
        rows.append([f'[{label} ↗]({trade_url(resource, prefix, suffix)})', stats, price, advice])
    body += table(rows)
    body += """<p><strong>생명력</strong> · 현재 퀄리티 0%, 회복 속도 +50%, 소모 15% 감소. 겁쟁이의 유물로 낮은 생명력으로 간주되면 증폭 95%가 적용됩니다. 퀄리티 0%에 공통 보정 제외 시 920/2초 → 1,794/3초로 초당 약 30% 증가합니다. 최대 생명력에 도달하면 남은 회복은 사라집니다.</p>
    <p><strong>마나</strong> · 현재 퀄리티 10%, 회복량 +50%, 충전량 +46%. 맵핑형은 두 수치를 함께 올립니다. 독 폭발 화살 연사 시 초당 약 119를 소모하고 자연 재생은 약 46이라 흡수·잔류물 없이 계속 쏘면 부족합니다.</p>
    <p>2026.12.19 저녁 · 레이클라스트의 정복자들 · 가격은 조회 시점의 매물입니다. 충전 소모량은 거래소에서 증가 최대 −27로 검색합니다. 타락한 저퀄리티 매물은 피하세요.</p>"""
    return panel('life', '생명력과 마나 플라스크', body, external('https://poe2db.tw/kr/Cowards_Legacy', '벨트 조건 ↗'), 'flasks')


def guide():
    jumps = """<div class="jumps"><a href="#maps">경로석 필터</a><a href="#gems">보조 젬 5홈</a><a href="#flasks">플라스크 거래</a></div>"""
    return layout('field', jumps + waystones() + gems() + flasks(), '전도성 균열 · 겁쟁이의 유물 · 격노 독활의 맵핑과 보스 준비')
