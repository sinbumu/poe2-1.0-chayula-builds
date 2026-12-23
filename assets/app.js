const chestCheck = document.querySelector('#chest-check')
if (chestCheck) {
  const render = () => {
    const output = chestCheck.querySelector('output')
    if (!chestCheck.checkValidity()) {
      output.textContent = '모든 항목에 0 이상 정수를 입력하세요.'
      return
    }
    const [ev, es, life, spirit, fire, cold] = Array.from(chestCheck.querySelectorAll('input'), field => Number(field.value))
    const signed = n => (n > 0 ? '+' : '') + n
    const shield = Math.round(es - 122 + (ev - 392) / 12)
    output.textContent = [
      '회피 ' + signed(ev - 392), '기초 보호막 약 ' + signed(shield),
      '생명력 ' + signed(life - 153), '정신력 ' + signed(spirit - 31),
      '상한 전 화염 ' + (54 + fire) + '% / 냉기 ' + (70 + cold) + '%',
      fire < 21 || cold < 5 ? '저항 보완 필요' : '화염·냉기 상한 충족',
      spirit < 31 ? '점유 확인 필요' : '정신력 유지 가능'
    ].join(' · ')
  }
  chestCheck.hidden = false
  chestCheck.addEventListener('input', render)
  chestCheck.addEventListener('reset', () => setTimeout(render, 0))
  chestCheck.addEventListener('submit', event => event.preventDefault())
  render()
}

const calculator = document.querySelector('#calculator')
if (calculator) {
  const base = calculator.dataset.base.split(',').map(Number)
  const render = () => {
    const inputs = calculator.querySelectorAll('.fields input')
    calculator.querySelectorAll('output b').forEach((node, i) => {
      const raw = base[i] + Number(inputs[i].value)
      node.textContent = Math.min(calculator.dataset.cap, raw) + '%'
    })
  }
  calculator.hidden = false
  calculator.addEventListener('input', render)
  calculator.addEventListener('reset', () => requestAnimationFrame(render))
  render()
}

const farm = document.querySelector('#farm')
if (farm) {
  const fields = farm.elements
  const output = farm.querySelector('output')
  const status = farm.querySelector('[role=status]')
  const copy = farm.querySelector('textarea')
  fields.date.value = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Asia/Seoul'}).format(new Date())
  farm.hidden = false
  farm.addEventListener('input', () => {
    copy.hidden = true
    status.textContent = ''
    const {minutes, cost, revenue} = fields
    const ready = [minutes, cost, revenue].every(field => field.value && field.validity.valid)
    output.textContent = ready
      ? '시간당 순수익 ' + ((revenue.value - cost.value) * 60 / minutes.value).toFixed(2) + '엑잘'
      : '시간당 순수익 미측정'
  })
  farm.addEventListener('submit', async event => {
    event.preventDefault()
    const entry = {}
    for (const input of farm.querySelectorAll('input')) {
      if (input.required && !input.value.trim()) {
        input.focus()
        status.textContent = '필수 항목을 확인하세요.'
        return
      }
      entry[input.name] = !input.value.trim() ? null :
        input.type === 'number' ? input.valueAsNumber : input.value.trim()
    }
    copy.value = JSON.stringify(entry, null, 2)
    try {
      await navigator.clipboard.writeText(copy.value)
      status.textContent = '기록을 복사했습니다. 프로젝트 대화에 붙여 넣어 주세요.'
    } catch {
      copy.hidden = false
      copy.select()
      status.textContent = '위에 표시된 기록을 직접 복사해 주세요.'
    }
  })
}

const bow = document.querySelector('#bow-calc')
if (bow) {
  const output = bow.querySelector('output')
  function renderBow() {
    const {price, finish, target, phys, low, high, speed} =
      Object.fromEntries([...bow.querySelectorAll('input')].map(i => [i.name, i.valueAsNumber]))
    if (!bow.checkValidity() || low > high) {
      output.textContent = '입력값과 최소·최대 순서를 확인하세요.'
      return
    }
    const average = (117 + low + high) / 2 * (1.36 + phys / 100) * 1.2
    const dps = average * 1.15 * (1 + speed / 100)
    const cost = price + finish
    const delta = target - cost
    output.textContent = '총 ' + cost.toFixed(2) + '딥 · 평균 물리 ' + average.toFixed(1)
      + ' · 물리 DPS ' + dps.toFixed(1) + ' · 비교 매물보다 ' + Math.abs(delta).toFixed(2)
      + (delta >= 0 ? '딥 저렴' : '딥 비쌈')
  }
  bow.hidden = false
  bow.addEventListener('input', renderBow)
  bow.addEventListener('submit', e => e.preventDefault())
  bow.addEventListener('reset', () => requestAnimationFrame(renderBow))
  renderBow()
}

const wayTool = document.querySelector('#waystone-tool')
if (wayTool) {
  const mods = [...wayTool.querySelectorAll('.mod-list input')]
  const pattern = wayTool.querySelector('#way-pattern')
  const invert = wayTool.querySelector('#way-invert')
  const item = wayTool.querySelector('#way-item')
  const result = wayTool.querySelector('#way-result')
  const status = wayTool.querySelector('#way-status')
  const copy = wayTool.querySelector('#way-copy')
  const presets = wayTool.querySelectorAll('button[data-count]')

  function renderWaystones() {
    const active = mods.filter(mod => mod.checked)
    const words = active.map(mod => mod.value)
    copy.disabled = !words.length
    pattern.value = words.length ? '"' + (invert.checked ? '!' : '') + words.join('|') + '"' : ''
    wayTool.querySelector('#way-label').textContent = invert.checked
      ? '선택한 위험 옵션이 없는 경로석 강조' : '위험 옵션이 하나라도 있는 경로석 강조'
    status.textContent = words.length ? words.length + '개 선택 · ' + pattern.value.length + '자' : '조건을 선택하세요.'
    for (const preset of presets) {
      const selected = mods.every((mod, i) => mod.checked === (i < Number(preset.dataset.count)))
      preset.setAttribute('aria-pressed', String(selected))
    }
    const text = item.value.trim()
    result.textContent = ''
    if (!text || !words.length) return
    if (/미식별|감정되지 않|미확인/.test(text) || !/[가-힣]/.test(text)) {
      result.textContent = '식별한 경로석의 한글 옵션 문구가 필요합니다.'
      return
    }
    const matches = words.filter(word => text.includes(word))
    const bright = Boolean(matches.length) !== invert.checked
    result.textContent = (bright ? '강조됨' : '흐리게 표시됨') + ' · ' +
      (matches.length ? '주의 — ' + matches.join(', ') : '선택한 문구와 일치 없음')
  }

  for (const preset of presets) {
    preset.addEventListener('click', () => {
      mods.forEach((mod, i) => { mod.checked = i < Number(preset.dataset.count) })
      renderWaystones()
    })
  }
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(pattern.value)
      status.textContent = invert.checked ? '통과할 경로석 강조식 복사 완료' : '거를 경로석 강조식 복사 완료'
    } catch {
      pattern.focus()
      pattern.select()
      status.textContent = '선택된 문구를 직접 복사하세요.'
    }
  })
  wayTool.querySelectorAll('[hidden]').forEach(el => { el.hidden = false })
  wayTool.addEventListener('input', renderWaystones)
  renderWaystones()
}

const transition = document.querySelector('#do-ready')
if (transition) {
  const key = 'doedre-farm-96-v2'
  const steps = [...transition.querySelectorAll('input[type=checkbox]')]
  const status = transition.querySelector('[role=status]')
  function updateSteps() {
    const done = steps.filter(step => step.checked).map(step => step.name)
    status.textContent = done.length + ' / ' + steps.length + ' 완료 · '
    try {
      localStorage.setItem(key, JSON.stringify(done))
      status.textContent += '이 브라우저에 저장됨'
    } catch {
      status.textContent += '현재 화면에서만 표시됨'
    }
  }
  try {
    const saved = JSON.parse(localStorage.getItem(key) || '[]')
    for (const step of steps) step.checked = Array.isArray(saved) && saved.includes(step.name)
  } catch {
    status.textContent = '저장된 상태를 읽을 수 없습니다.'
  }
  transition.addEventListener('change', updateSteps)
  updateSteps()
}

const rings = document.querySelector('#rings')
if (rings) {
  const presets = JSON.parse(rings.dataset.presets)
  const base = rings.dataset.base.split(',').map(Number)
  const caps = rings.dataset.caps.split(',').map(Number)
  const choice = rings.querySelector('select')
  const reflect = rings.querySelector('[type=checkbox]')
  const fields = [...rings.querySelectorAll('input[type=number]')]
  const result = rings.querySelector('output')
  function calculateRings() {
    const values = fields.map(e => e.valueAsNumber)
    fields.slice(3).forEach(e => { e.disabled = reflect.checked })
    if (!rings.checkValidity()) {
      result.textContent = '각 반지의 저항을 정수로 입력하세요.'
      return
    }
    const totals = base.map((n,i) => n + values[i] + values[i + (reflect.checked ? 0 : 3)])
    result.textContent = totals.map((n,i) => {
      const diff = n - caps[i]
      return ['화염','냉기','번개'][i] + ' ' + n + '% · ' + (diff < 0 ? -diff+'%p 부족' : diff+'%p 여유')
    }).join('  /  ')
    result.classList.toggle('shortfall', totals.some((v,i) => v < caps[i]))
  }
  function chooseRings() {
    const [,a,b] = presets[Number(choice.value)]
    fields.forEach((e,i) => {e.value = [...a,...b][i]})
    reflect.checked = choice.value === '5' || choice.value === '6'
    calculateRings()
  }
  choice.addEventListener('change',chooseRings)
  rings.addEventListener('input',calculateRings)
  rings.addEventListener('reset',() => requestAnimationFrame(chooseRings))
  rings.addEventListener('submit',ev => ev.preventDefault())
  rings.hidden = false
  chooseRings()
}
