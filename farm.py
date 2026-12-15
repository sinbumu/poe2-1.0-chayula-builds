from html import escape as e
from pages import layout, panel, note

FIELDS = [
    ('date', '날짜 (KST)', 'date', ''),
    ('area', '지역 · 지도', 'text', ''),
    ('tier', '등급', 'text', ''),
    ('maps', '지도 수', 'number', 'min="1"'),
    ('minutes', '총 소요 (분)', 'number', 'min="0.01" step="any"'),
    ('boss', '보스 시간 (초)', 'number', 'min="0" step="any"'),
    ('combos', '희귀 추가 연계 (회)', 'number', 'min="0"'),
    ('deaths', '사망 (회)', 'number', 'min="0"'),
    ('cost', '투입 (엑잘)', 'number', 'min="0" step="any"'),
    ('revenue', '회수 (엑잘)', 'number', 'min="0" step="any"'),
    ('fatigue', '피로도와 원인', 'text', ''),
    ('memo', '미판매품 · 단발 드롭 · 비고', 'text', ''),
]


def farm(runs):
    def show(value, unit=''):
        return e(str(value)) + unit if value is not None else '미측정'

    records = ''
    for r in reversed(runs):
        rate = (r['revenue'] - r['cost']) * 60 / r['minutes']
        records += f'''<article class="run"><h3>{show(r["date"])} · {show(r["area"])} · {show(r.get("tier"))} · {r["maps"]}장</h3>
        <p>{r["minutes"]}분 · 투입 {r["cost"]} / 회수 {r["revenue"]}엑잘 · 시간당 순수익 <strong>{rate:.2f}엑잘</strong></p>
        <p>보스 {show(r.get("boss"), "초")} · 희귀 추가 연계 {show(r.get("combos"), "회")} · 사망 {show(r.get("deaths"), "회")}</p>
        <p>피로도와 원인 &nbsp; {show(r.get("fatigue"))}</p><p>{e(r.get("memo") or "")}</p></article>'''
    if not records:
        records = '<p>아직 기록된 지도가 없습니다. 시간당 순수익과 피로도는 미측정입니다.</p>'
    rows = ''
    for key, label, kind, attrs in FIELDS:
        required = key in ('date', 'area', 'maps', 'minutes', 'cost', 'revenue')
        rows += f'''<label>{label}{" *" if required else ""}
        <input name="{key}" type="{kind}" {attrs} {"required" if required else ""}></label>'''
    form = f'''<form id="farm" hidden autocomplete="off">
    <p>준비와 정리까지 총 시간에 포함하세요. 회수에는 획득 화폐와 판매 완료 금액을 적고, 미판매품과 고가 단발 드롭은 비고에 남겨 주세요.</p>
    <div class="fields">{rows}</div>
    <div class="calc-bottom"><output aria-live="polite">시간당 순수익 미측정</output>
    <button class="cta" type="submit">기록 복사</button></div>
    <textarea hidden aria-label="복사용 기록" readonly rows="6"></textarea>
    <p role="status"></p></form>'''
    body = panel('target', '91레벨 · 룬과 활 비교', note('저주 지도에서 철 룬 2개와 크라칸 1개를 각각 5장씩 비교합니다. 활은 룬을 고정하고 같은 보스에서 비교합니다. 연속 피격과 한 방 사망을 구분하고 보스 시간과 마나 플라스크 사용 횟수를 기록하세요. 장비 구매비는 지도 비용에서 제외합니다.'))
    body += panel('chart', '파밍 결과', records)
    body += panel('book', '파밍 기록 작성', note('별표는 필수 항목입니다. 입력값은 저장되지 않습니다. 기록을 복사해 프로젝트 대화에 붙여 넣으면 일지에 반영할 수 있습니다.') +
                  '<noscript>기록 계산에는 자바스크립트가 필요합니다.</noscript>' + form)
    return layout('farm', body, '같은 등급과 비슷한 옵션의 지도를 5장씩 돌며 수익과 피로도를 비교합니다.')
