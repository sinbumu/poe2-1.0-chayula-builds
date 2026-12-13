const calculator = document.querySelector('#calculator')
if (calculator) {
  const base = calculator.dataset.base.split(',').map(Number)
  const render = () => {
    const inputs = calculator.querySelectorAll('.fields input')
    const cold = calculator.querySelector('#cold-base').value
    base[1] = Number(cold || calculator.dataset.base.split(',')[1])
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
