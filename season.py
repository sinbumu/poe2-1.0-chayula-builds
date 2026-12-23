"""The immutable handoff provides historical tables and the original search URLs."""
import hashlib
import json
import re
from html import escape
from math import isfinite
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parent
NOTES = ROOT / 'notes'
GITHUB = 'https://github.com/sinbumu/poe2-1.0-chayula-builds'
LINK = re.compile(r'\[([^\]]+)\]\((https://[^)\s]+)\)')
raw = (NOTES / 'season.md').read_bytes()
if hashlib.sha256(raw).hexdigest() != '159c75673682cc8641ad28567c421e60ff9c0f326afbc26e065346d4bfed30a1':
    raise ValueError('이관 원문이 변경되었습니다. 갱신은 notes/*.json에 기록하세요.')
intro, plan, level61, old_trade, level60, builds, log = raw.decode().split('\n## ')
references = dict(LINK.findall(raw.decode()))


def read(name):
    return json.loads((NOTES / f'{name}.json').read_text('utf-8'))


character = read('current')
bow = read('bow')
journal = read('journal')
trades = read('trades')


def tables(section):
    """Extract pipe tables from this fixed note, dropping the alignment row."""
    for block in section.split('\n\n'):
        if block.startswith('|'):
            header, _, *rows = block.strip().splitlines()
            yield [[cell.strip() for cell in row.strip('|').split('|')]
                   for row in [header, *rows]]


stats, _, forecasts, _ = tables(level61)
old_rings, old_armour = tables(old_trade)
old_stats, old_items, old_gems = tables(level60)
comparisons, = tables(builds)
changes, _ = tables(log)
for entry in journal['changes']:
    changes.append([entry[k] for k in ['date', 'stage', 'change', 'reason']])

original = [url for _, url in LINK.findall(level61) if '/trade2/' in url]
historical = [url for _, url in LINK.findall(old_trade) if '/trade2/' in url]
STAT_NAMES = {
    'explicit.stat_3981240776': '정신력',
    'pseudo.pseudo_total_intelligence': '총 지능',
    'explicit.stat_328541901': '자체 지능',
    'explicit.stat_1671376347': '자체 번개',
    'rune.stat_1381474422': '룬 강도',
    'explicit.stat_1202301673': '투사체 스킬 +',
    'implicit.stat_2487305362': '고정 중독 강도',
    'pseudo.pseudo_total_chaos_resistance': '총 카오스',
    'explicit.stat_2250533757': '이동 속도',
    'pseudo.pseudo_total_life': '총 생명력',
    'pseudo.pseudo_total_strength': '총 힘',
    'pseudo.pseudo_total_dexterity': '총 민첩',
    'pseudo.pseudo_total_fire_resistance': '총 화염',
    'pseudo.pseudo_total_cold_resistance': '총 냉기',
    'pseudo.pseudo_total_lightning_resistance': '총 번개',
    'implicit.stat_3372524247': '고정 화염',
    'explicit.stat_3372524247': '자체 화염',
    'explicit.stat_4220027924': '자체 냉기',
    'explicit.stat_3032590688': '물리 평균',
    'explicit.stat_707457662': '마나 흡수',
    'explicit.stat_2487305362': '중독 강도',
    'explicit.stat_1839076647': '투사체 피해',
    'explicit.stat_538241406': '상태 이상 피해 가속',
    'explicit.stat_4188894176': '활 피해',
    'explicit.stat_1509134228': '물리 증가',
    'explicit.stat_1940865751': '추가 물리 평균',
    'explicit.stat_681332047': '공격 속도',
    'explicit.stat_700317374': '회복량 증가',
}


def decode(url, max_level):
    uri = urlsplit(url)
    if (uri.scheme != 'https' or uri.netloc != 'poe.kakaogames.com'
            or unquote(uri.path) != '/trade2/search/poe2/Conquerors of Wraeclast'):
        raise ValueError('카카오 정복자 리그 검색 주소를 확인하세요.')
    data = json.loads(parse_qs(uri.query)['q'][0])
    query = data['query']
    filters = query.get('filters', {})
    craft = query.get('type') == '부족장 활' and 'misc_filters' in filters
    glove = filters.get('type_filters', {}).get('filters', {}).get('category', {}).get('option') == 'armour.gloves' and not query.get('name')
    helmet = filters.get('type_filters', {}).get('filters', {}).get('category', {}).get('option') == 'armour.helmet'
    chest = filters.get('type_filters', {}).get('filters', {}).get('category', {}).get('option') == 'armour.chest'
    if craft or helmet or (glove and 'misc_filters' in filters):
        misc = filters.pop('misc_filters')
        if misc != {'filters': {k: {'option': 'false'} for k in ('corrupted', 'mirrored')}}:
            raise ValueError('제작용 장비 타락·복제 필터 오류')
    if (query['status']['option'] != 'securable' or data['sort'] != {'price': 'asc'}
            or set(filters) - {'req_filters', 'type_filters', 'equipment_filters'}):
        raise ValueError('즉시 구입, 가격순, 통화·가격 제한 없음 조건을 확인하세요.')
    kind = query.get('type', '')
    if not kind.endswith(('룬','영혼 핵','우상')):
        level = filters['req_filters']['filters']['lvl']['max']
        req = {'lvl': {'max': level}}
        if chest:
            req.update({k: {'max': v} for k, v in {'dex': 123, 'int': 129, 'str': 39}.items()})
        if helmet or (glove and max_level >= 84):
            req['int'] = {'max': 87}
        if filters['req_filters']['filters'] != req or not 1 <= level <= max_level:
            raise ValueError('요구 레벨을 확인하세요.')
    if not kind:
        item = filters['type_filters']['filters']
        if item['rarity']['option'] != 'rare':
            raise ValueError('희귀 장비 필터가 필요합니다.')
        kind = item['category']['option']
    group, = query['stats']
    if group['type'] != 'and':
        raise ValueError('검색 조건을 모두 충족하는지 확인하세요.')
    conditions = []
    if glove and max_level >= 84:
        mods = {m['id']: m['value']['min'] for m in group['filters']}
        needs = {'explicit.stat_707457662':5, 'explicit.stat_1671376347':13}
        if any(mods.get(k, 0) < v for k,v in needs.items()):
            raise ValueError('장갑 흡수·자체 저항 조건 누락')
    if kind in ('맹독성 화살통', 'armour.quiver'):
        item = filters['type_filters']['filters']
        if item != {'category': {'option':'armour.quiver'}, 'rarity': {'option':'rare'}}:
            raise ValueError('희귀 화살통 필터 오류')
        if not any(m['id'] == 'pseudo.pseudo_total_dexterity' and m['value']['min'] >= 32 for m in group['filters']):
            raise ValueError('화살통 민첩 기준 확인')
    if kind == '거즈 싸개':
        if query.get('name') != '역병손가락' or filters['type_filters']['filters']['rarity']['option'] != 'unique':
            raise ValueError('고유 장갑 조건 오류')
        conditions.append('역병손가락 · 거즈 싸개')
    if kind == '에메랄드':
        if filters['type_filters']['filters'] != {'category': {'option':'jewel'}, 'rarity': {'option':'rare'}}:
            raise ValueError('희귀 에메랄드 조건 오류')
        if not any(x['id'] == 'explicit.stat_2487305362' for x in group['filters']):
            raise ValueError('중독 강도 조건 누락')
    if craft:
        item = filters['type_filters']['filters']
        if item['category']['option'] != 'weapon.bow':
            raise ValueError('제작용 활 분류 오류')
        conditions.append({'rare':'희귀', 'magic':'마법', 'normal':'일반'}[item['rarity']['option']] + ' · 타락·복제 제외')
    for stat in group['filters']:
        if set(stat['value']) != {'min'} or stat.get('disabled'):
            raise ValueError('활성 최소값 조건만 지원합니다.')
        label = STAT_NAMES[stat['id']]
        unit = '%' if label.endswith(('화염', '냉기', '번개', '증가', '카오스', '속도', '강도', '피해', '가속', '흡수')) else ''
        if label.endswith('+'):
            conditions.append(label + str(stat['value']['min']))
            continue
        conditions.append(f"{label} {stat['value']['min']}{unit}")
    if chest:
        eq = filters['equipment_filters']['filters']
        mods = {m['id']: m['value']['min'] for m in group['filters']}
        if eq['ev']['min'] <= 0 or mods.get('pseudo.pseudo_total_fire_resistance', 0) < 21 or mods.get('pseudo.pseudo_total_cold_resistance', 0) < 5:
            raise ValueError('갑옷 회피 또는 저항 부족')
        if 'es' in eq:
            conditions.insert(0, f"보호막 {eq['es']['min']}")
        conditions.insert(0, f"회피 {eq['ev']['min']}")
    elif helmet:
        shield = filters['equipment_filters']['filters']['es']['min']
        conditions.insert(0, f'보호막 {shield}')
    elif 'equipment_filters' in filters:
        equipment = filters['equipment_filters']['filters']
        pdps = equipment['pdps']['min']
        if kind != '부족장 활' or equipment != {'pdps': {'min': pdps}} or pdps <= 0:
            raise ValueError('부족장 활 물리 DPS 조건을 확인하세요.')
        conditions.append(f'물리 DPS {pdps} 이상')
    if '플라스크' in kind:
        conditions.insert(0, kind)
    if kind.endswith(('룬','영혼 핵','우상')):
        conditions.append({'범위의 룬':'투구 · 생성하는 잔류물 효과 15% 증가',
                           '타카티의 수난의 영혼 핵':'투구 · 저주한 적의 카오스 저항 −5%',
                           '에그린의 우상':'투구 · 저주한 적이 받는 피해 6% 증가',
                           '상위 폭풍 룬':'번개 저항 18%', '완벽한 폭풍 룬':'번개 저항 22%', '매춘부 마난의 잔혹의 룬':'피해 상태 이상 강도 20%', '사막 룬': '사막 룬 14%', '상위 사막 룬': '상위 사막 룬 18%'}[kind])
    return kind, ' · '.join(conditions)


def searches(group):
    for label, ref in group['searches']:
        url = original[ref - 1] if isinstance(ref, int) and ref > 0 else ref
        limit = group.get('maxLevel', bow['level'])
        kind, detail = decode(url, limit)
        if not kind.endswith(('룬','영혼 핵','우상')):
            query = json.loads(parse_qs(urlsplit(url).query)['q'][0])['query']
            if query['filters']['req_filters']['filters']['lvl']['max'] != limit:
                raise ValueError('그룹의 요구 레벨 상한이 일치하지 않습니다.')
        yield label, url, detail


def check_sources():
    kinds = [decode(url, 61)[0] for url in original]
    expected = (['accessory.ring'] * 3 + ['accessory.amulet'] * 2 +
                ['accessory.belt'] * 2 + ['accessory.ring'] * 2 +
                ['극한의 마나 플라스크', '극한의 생명력 플라스크', '사막 룬', '상위 사막 룬'])
    if kinds != expected or len(set(original)) != 13 or len(set(historical)) != 16:
        raise ValueError('원본 검색 링크를 확인하세요.')
    for url in historical:
        query = json.loads(parse_qs(urlsplit(url).query)['q'][0])['query']
        if query['filters']['req_filters']['filters']['lvl'] != {'max': 60}:
            raise ValueError('과거 검색 레벨 오류')
    if len(set(g['id'] for g in trades)) != len(trades):
        raise ValueError('거래 그룹 ID 중복')
    for group in trades:
        if not list(searches(group)):
            raise ValueError('빈 거래 그룹')
    for run in journal['runs']:
        values = [run[key] for key in ('minutes', 'maps', 'cost', 'revenue')]
        if (not all(isfinite(v) for v in values) or run['minutes'] <= 0
                or run['maps'] < 1 or min(run['cost'], run['revenue']) < 0):
            raise ValueError('파밍 수량, 시간과 화폐를 확인하세요.')


def external(url, label, css=''):
    if urlsplit(url).scheme != 'https':
        raise ValueError('HTTPS 링크만 지원합니다.')
    return (f'<a href="{escape(url)}" class="{css}" target="_blank" '
            f'rel="noopener noreferrer">{escape(label)}</a>')


def inline(text):
    """Small, escaped subset for the archived links and emphasis."""
    chunks, start = [], 0
    for link in LINK.finditer(text):
        chunks.extend([escape(text[start:link.start()]), external(link[2], link[1])])
        start = link.end()
    chunks.append(escape(text[start:]))
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', ''.join(chunks))
