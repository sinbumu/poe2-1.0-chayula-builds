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
