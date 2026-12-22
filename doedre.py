"""Chayula's Doedre transition, separate from the equipped poison bow."""
import base64
import gzip
import json

from pages import external, layout, more, note, panel, table
from season import ROOT

URLS = json.loads((ROOT / 'notes/doedre.json').read_text(encoding='utf-8'))
ORDER = ('entropy', 'aegis', 'flower', 'jewel', 'arcana', 'wand', 'shield', 'plus3', 'plus4', 'plus5')
PRICES = {'jewel': 19, 'flower': 18}


def search_links():
    links = []
    for key in ORDER:
        url = URLS[key]
        query = json.loads(gzip.decompress(base64.urlsafe_b64decode(url.rsplit('/', 1)[1] + '==')))
        if not url.startswith('https://poe.kakaogames.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/') or (
                query['status']['option'] != 'securable' or not query['type']):
            raise ValueError(f'거래 검색 조건 오류 {key}')
        links.append(url)
    if len(set(links)) != len(links):
        raise ValueError('빠구리 수첩 검색 중복')
    return links


def purchase(key, title, target, advice, searches):
    price = PRICES[key]
    link = ' '.join(external(URLS[k], label + ' ↗', 'do-search') for k, label in searches)
    return f"""<article class="do-item">
      <div class="do-title"><h3>{title}</h3><b>{price}딥</b></div>
      <strong>{target}</strong><p>{advice}</p>
      <div class="do-actions">{link}
      <label hidden><input type="checkbox" name="{key}Bought" aria-label="{title} 구매 완료"> 구매 완료</label></div>
    </article>"""


def shopping():
    jewel = purchase('jewel', '창백한 군주의 요구',
                     'Moderate Bewitchment + Lesser Entropy 또는 Lesser Aegis',
                     '두 조합 모두 18딥 매물은 사라졌다. 카오스 저항이 필요하면 Entropy 미타락 19딥 2건, 다음은 20딥 3건이다. ES를 우선하면 Aegis는 타락 22딥(냉기 저항 +10%), 미타락 25딥부터다. 급하지 않으면 Aegis 18딥 이하를 기다린다. 둘 중 하나만 산다.',
                     [('entropy', 'Entropy 검색'), ('aegis', 'Aegis 검색')])
    flower = purchase('flower', '화염꽃 · 태양의 목걸이',
                      '미타락 · 화염 스킬 +5 · 20딥 이하',
                      '정신력 10 이상, 마나 재생 35% 이상을 우선한다. 18딥에 정신력 12, 마나 재생 38%, 희귀도 15% 매물을 확인했다. 절망으로 바로 전환하면 건너뛴다.',
                      [('flower', '화염꽃 검색')])
    body = f"""<div id="do-plan">
      <div class="do-items">{jewel}{flower}</div>
      <div class="do-budget" hidden>
        <div class="fields">
          <label>구매 전 자본 (딥)<input name="funds" type="number" value="80" min="0" step="any"></label>
          <label>군주 주얼 (딥)<input name="jewel" type="number" value="{PRICES['jewel']}" min="0" step="any"></label>
          <label>화염꽃 (딥)<input name="flower" type="number" value="{PRICES['flower']}" min="0" step="any"></label>
          <label>최정점 견적<select name="helmet">
            <option value="0">보류</option><option value="21">+3 · 21딥</option>
            <option value="40">+4 · 40딥</option><option value="105">+5 · 105딥</option>
          </select></label>
        </div>
        <output aria-live="polite"></output>
        <p>보류하는 품목은 0을 입력한다. 구매 완료를 체크하면 입력한 금액을 지출로 옮긴다. 무기·방패·젬·저항 보완과 파밍에 30딥 이상을 남긴다.</p>
        <button type="button" class="do-search" data-quote>미구매 품목에 위 가격 적용</button>
        <small role="status">구매 체크와 예산은 이 브라우저에만 저장된다.</small>
      </div>
    </div>"""
    return panel('gem', '먼저 살 두 품목', body, more('#route', '전환 순서'))


def guide():
    def link(key, title):
        return f'[{title} ↗]({URLS[key]})'

    affinity = table([
        ('주얼 옵션', '장비 속성', '활성화 효과'),
        (link('jewel', 'Moderate Bewitchment 전체'), '저주', '보조 옵션 무관 시 타락 11딥부터. 1부위 마나 소모 효율 +12% · 2부위 시전 속도 +12% · 3부위 적 모든 저항 −5% · 4부위 저주 강도 +12% · 5부위 추가 저주 1개'),
        ('Lesser Aegis', '에너지 보호막', '1부위 최대 ES 12% 증가 · 2부위 최대 ES +50 · 3부위 재충전 시작 8% 가속'),
        ('Lesser Entropy', '카오스', '1부위 카오스 저항 +11% · 2부위 최대 카오스 저항 +1% · 3부위 ES 재충전 시작 8% 가속'),
        (link('arcana', 'Arcana + Bewitchment'), '시전·저주', '40딥 매물은 Lesser Arcana + Moderate Bewitchment 두 줄이다. 절망 공략의 세 줄 조합과 구분한다.'),
    ])
    affinity += note('같은 속성은 장비 한 부위당 한 번만 센다. Greater Entropy 6부위는 주변 적의 카오스 저항을 0으로 고정하므로 절망으로 음수 저항을 노릴 때 주의한다.')
    gear = table([
        ('카카오 거래소', '확인 가격', '구매 조건'),
        (link('wand', '저주난자 2홈'), '53카부터', '원소 약화 +4, 주문 피해 38% 이상 증폭, 시전 속도 13% 이상. 아산드라의 지혜 룬과 지콰니의 악담 영혼핵으로 +2. 처치 시 생명력 10 상실은 회복 주얼로 보완한다.'),
        (link('shield', '태양분열자 2홈'), '3딥', '검색은 홈 수만 제한한다. 화염·냉기·번개 스킬 레벨 합계 +4를 직접 확인한다.'),
        (link('plus3', '최정점 저주 +3'), '20~21딥', '39레벨 경로. 21딥에 카오스 저항 +17%, 회피 185, ES 64를 확인했다.'),
        (link('plus4', '최정점 저주 +4'), '40딥', '40레벨 목표. 카오스 저항 +16% 매물은 ES 30이었다. 기존 투구에서 빠지는 ES와 번개 저항을 먼저 보완한다.'),
        (link('plus5', '최정점 +5 · 카저'), '105딥부터', '절망 전환 시 희귀 집중구와 함께 검토한다. 타락 후 남은 소모 효율과 장비·젬 능력치 조건을 각각 확인한다.'),
    ])
    gear += note('최정점 세 검색은 1홈 이상, 회피 87 이상, ES 30 이상이다. 투구는 한 단계만 선택한다. 반지·허리띠·희귀 ES 갑옷은 남는 저항과 장비 속성에 맞춰 마지막에 산다.')
    route = table([
        ('단계', '목표', '확인할 내용'),
        ('01 · 독활 유지', '50~80딥', '50딥이면 군주 주얼 한 개, 70~80딥이면 화염꽃까지 준비한다. 기존 우물의 심장과 절망 젬을 보관한다.'),
        ('02 · 원소 약화', '39~40레벨', '젬 20 + 저주난자 4 + 보강재 2 + 화염꽃 5 + 태양분열자 4 + 끝없는 눈보라 1 = 36. 최정점 +3 또는 +4를 더하고 암울한 결과 레벨을 확인한다.'),
        ('03 · 방어 보강', 'ES 7,000 이상', '바람의 괴성으로 추가 저주를 확보한다. 원소 저항 상한과 카오스 저항 85%를 맞춘 뒤 신성 모독과 시간의 사슬을 검토한다.'),
        ('04 · 절망', '40레벨', '젬 20 + 무기 7 + 최정점 5 + 목걸이 5 + 집중구 1 + 어둠의 등장 1 + 분광기 1. 목걸이 +4와 분광기 +2의 총액도 비교한다.'),
    ])
    route += """<h3>장비가 준비되면</h3>
    <p>아콘을 넘실거리는 추위로 바꾼다. 위축되는 분해는 지속 피해를 막으므로 독활 파밍이 끝난 뒤 찍는다.</p>
    <p>무기 1은 주력 저주에 도이드리의 파멸 · 위축의 손길 · 효율 II · 닥쳐오는 멸망 · 연속 주문을 연결한다. 원소 약화 단계에서는 보스에게 절망을 추가한다. 무기 2는 자애와 아르듀라의 문양으로 현실 찢기를 쓴다.</p>
    <p>양쪽 무기의 능력치 요구량과 마나 유지, 처치 시 회복을 점검한다. 같은 지도에서 소요 시간과 사망 횟수를 비교한 뒤 기존 독활 장비의 처분을 결정한다.</p>"""
    sources = [
        ('https://gall.dcinside.com/mgallery/board/view/?id=poe2&no=491678&exception_mode=recommend&page=1', '절망 40 공략'),
        ('https://claude.ai/artifact/2k1JtL99pttEHTVHbx2Yii#budget', '냥현이 가이드'),
        ('https://poe2db.tw/us/Pale_Sovereigns_Demand', '군주 주얼 효과'),
        ('https://poe2db.tw/us/Doedres_Undoing', '두꺼비 레벨별 피해'),
        ('https://poe.ninja/poe2/builds/conquerorsofwraeclast?class=Acolyte+of+Chayula&allskills=Doedre%27s+Undoing&sort=dps', '닌자 차율라'),
    ]
    refs = '<div class="jumps">' + ''.join(external(url, name + ' ↗') for url, name in sources) + '</div>'
    return layout('doedre', shopping() + panel('star', '군주 주얼 활성화 조건', affinity)
                  + panel('gear', '전환 직전 장비 검색', gear) + panel('target', '독활에서 절망까지', route, anchor='route')
                  + refs, '독활 → 원소 약화 39~40레벨 → 절망 40레벨 · 주얼과 화염꽃은 2026.12.22 20시 30분 카카오 거래소 기준')
