/*
 * MaaS text-colour probe. Paste into the browser DevTools console on any console
 * page (http://localhost:3001/...) and press Enter. Works in light and dark mode.
 *
 * Prints:
 *   1. every distinct text colour on the page, mapped to its token name; greys that
 *      are not one of the four text tokens are flagged (coloured text such as brand,
 *      status and tag palettes is listed but not flagged)
 *   2. role groups that must use one token everywhere (page title, subtitle, card
 *      titles, table head / cells, stat labels / values, form labels)
 * Off-ramp grey text is outlined in magenta (window.__maasColorClear() removes it).
 */
(() => {
  const root = document.querySelector('.page-container') || document.querySelector('.app-content')
  if (!root) { console.warn('No .page-container on this page'); return }

  const probe = document.createElement('span')
  root.appendChild(probe)
  const resolve = (v) => { probe.style.color = `var(${v})`; return getComputedStyle(probe).color }
  const TOKENS = {}
  for (const name of ['--maas-text', '--maas-text-secondary', '--maas-text-tertiary', '--maas-text-disabled',
    '--maas-text-success', '--maas-text-warning', '--maas-text-danger', '--maas-text-link']) {
    TOKENS[resolve(name)] ??= name.replace('--maas-', '')
  }
  probe.remove()

  const ROLES = {
    'page title': { sel: '.page-header h1', want: 'text' },
    'page subtitle': { sel: '.page-header p', want: 'text-tertiary' },
    'card / section title': { sel: '.page-container :is(section, article, .ant-card, [class*="card"], [class*="panel"]) :is(h2, h3, [class*="-title"]):not(.page-header *):not(.ant-table *)', want: 'text' },
    'table head': { sel: '.page-container .ant-table-thead th', want: 'text-tertiary' },
    'stat label': { sel: '.page-container :is(div, article, section) > :is([class*="label"], span:first-child, small:first-child)', want: 'text-secondary', box: true },
    'stat value': { sel: '.page-container :is(div, article, section) :is(strong, [class*="value"])', want: ['text', 'text-success', 'text-warning', 'text-danger'], box: true },
    'form field label': { sel: '.page-container .ant-form-item-label > label', want: 'text-secondary' },
  }

  window.__maasColorClear?.()
  const marked = []
  window.__maasColorClear = () => { marked.forEach(([el, v]) => { el.style.outline = v }); marked.length = 0 }
  const mark = (el) => { marked.push([el, el.style.outline]); el.style.outline = '1px dashed #d946ef' }

  // Text on coloured fills (buttons, selected segments, tags, avatars, icon letters) is out of scope.
  const SKIP = 'svg, .anticon, canvas, code, pre, button, .ant-btn, .ant-segmented-item-selected, [aria-pressed="true"], .ant-tag, .ant-select-selection-placeholder, input, textarea, ' +
    '[class*="avatar"], [class*="icon"], [class*="logo"], [class*="-mark"], [class*="tag"], [class*="badge"], [class*="chip"], [class*="pill"], .ant-tooltip, .ant-popover'
  const STAT_BOX = /(^|-)(stat|stats|metric|metrics|kpi)($|-)/
  const ownText = (el) => [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').trim()
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 }
  const isGrey = (rgb) => {
    const [r, g, b] = rgb.match(/\d+(\.\d+)?/g).slice(0, 3).map(Number)
    return Math.max(r, g, b) - Math.min(r, g, b) < 40
  }
  // True when the nearest painted background behind the text is a coloured fill or a
  // gradient (lime buttons, dark quota cards): that text is out of scope.
  const dark = document.documentElement.classList.contains('dark')
  const onFill = (el) => {
    for (let n = el; n && n !== root.parentElement; n = n.parentElement) {
      const cs = getComputedStyle(n)
      if (cs.backgroundImage !== 'none' && !cs.backgroundImage.includes('url(')) return true
      const parts = cs.backgroundColor.match(/[\d.]+/g)?.map(Number) || []
      if (parts.length >= 3 && (parts[3] ?? 1) > 0.5) {
        const [r, g, b] = parts
        const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        const box = n.getBoundingClientRect()
        const small = box.width < 220 && box.height < 48 // bubbles, pills, buttons
        return small || Math.max(r, g, b) - Math.min(r, g, b) > 40 || (dark ? lum > 0.5 : lum < 0.5)
      }
    }
    return false
  }
  const name = (rgb) => TOKENS[rgb] || (isGrey(rgb) ? `✗ off-ramp grey ${rgb}` : `coloured ${rgb}`)

  const colours = new Map()
  for (const el of root.querySelectorAll('*')) {
    if (el.closest(SKIP) || !visible(el)) continue
    const text = ownText(el)
    if (!text || onFill(el)) continue
    const rgb = getComputedStyle(el).color
    const key = name(rgb)
    if (!colours.has(key)) colours.set(key, { colour: key, count: 0, sample: text.slice(0, 40) })
    colours.get(key).count++
    if (key.startsWith('✗')) mark(el)
  }
  console.log(`%cMaaS text-colour probe: ${location.pathname}`, 'font-weight:bold')
  console.table([...colours.values()].sort((a, b) => b.count - a.count))

  const rows = []
  const inStatBox = (el) => { for (let n = el.parentElement, i = 0; n && i < 3; n = n.parentElement, i++) if ([...n.classList].some(c => STAT_BOX.test(c))) return true; return false }
  for (const [role, { sel, want, box }] of Object.entries(ROLES)) {
    const found = new Map()
    for (const el of document.querySelectorAll(sel)) {
      if ((box && !inStatBox(el)) || el.closest(SKIP) || el.closest('td') || el.closest('[class*="empty"]') || !visible(el) || !el.textContent.trim()) continue
      const got = name(getComputedStyle(el).color)
      if (!found.has(got)) found.set(got, { role, actual: got, expected: [].concat(want).join(' | '), count: 0, ok: [].concat(want).includes(got) ? '✓' : '✗', sample: el.textContent.trim().slice(0, 30) })
      found.get(got).count++
    }
    rows.push(...found.values())
  }
  console.log('Role check (each role should show a single ✓ line):')
  console.table(rows.length ? rows : [{ role: '(no known roles on this page)' }])
  const bad = [...colours.keys()].filter(k => k.startsWith('✗')).length + rows.filter(r => r.ok !== '✓').length
  console.log(bad ? `${bad} issue(s). Off-ramp greys are outlined in magenta; window.__maasColorClear() removes the outlines.` : 'All text on this page uses the colour tokens.')
})()
