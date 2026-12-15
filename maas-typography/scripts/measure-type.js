/*
 * MaaS typography probe. Paste into the browser DevTools console on any console
 * page (http://localhost:3001/...) and press Enter.
 *
 * Prints:
 *   1. every distinct font-size / font-weight combination of visible text on the
 *      page, with a count and sample text; off-scale combinations are flagged
 *   2. role groups that must be identical everywhere (page title, card titles,
 *      table heads, stat numbers): one line per distinct style found
 * Off-scale text is outlined in orange (window.__maasTypeClear() removes it).
 */
(() => {
  const SIZES = [12, 13, 14, 16, 20, 24]
  const WEIGHTS = [400, 500, 600]
  const ROLES = {
    'page title (20/600)': { sel: '.page-header h1', size: 20, weight: 600 },
    'page subtitle (13/400)': { sel: '.page-header p', size: 13, weight: 400 },
    'item card title (14/600)': { sel: '.page-container :is(.square-model-head h3, .capacity-card-name strong)', size: 14, weight: 600 },
    'card / section title (16/600)': { sel: '.page-container :is(section, article, .ant-card, [class*="card"], [class*="panel"]) :is(h2, h3, [class*="-title"]):not(.page-header *):not(th *):not(th):not(.ant-table *):not(.square-model-head h3):not(.capacity-card-name *)', size: 16, weight: 600 },
    'table head (12/500)': { sel: '.page-container .ant-table-thead th', size: 12, weight: 500 },
    'table cell (14/400)': { sel: '.page-container .ant-table-tbody td', size: 14, weight: 400 },
    'stat label (14/500)': { sel: '.page-container :is(div, article, section):is([class*="stat"], [class*="metric"]) > :is([class*="label"], span:first-child, small:first-child)', size: 14, weight: 500 },
    'form field label (13/500)': { sel: '.page-container .ant-form-item-label > label', size: 13, weight: 500 },
    'stat number (24/600)': { sel: '.page-container :is(div, article, section):is([class*="stat"], [class*="metric"], [class*="kpi"]) :is(strong, b, [class*="value"])', size: 24, weight: 600 },
  }

  window.__maasTypeClear?.()
  const marked = []
  window.__maasTypeClear = () => { marked.forEach(([el, v]) => { el.style.outline = v }); marked.length = 0 }
  const mark = (el) => { marked.push([el, el.style.outline]); el.style.outline = '1px dashed #f97316' }

  const root = document.querySelector('.page-container') || document.querySelector('.app-content')
  if (!root) { console.warn('No .page-container on this page'); return }
  const SKIP = 'svg, .anticon, [class*="icon"], [class*="avatar"], [class*="logo"], canvas, code, pre, .ant-select-selection-search'

  const ownText = (el) => [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').trim()
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 }
  const style = (el) => { const s = getComputedStyle(el); return { size: Math.round(parseFloat(s.fontSize) * 10) / 10, weight: Number(s.fontWeight) || 400 } }

  const combos = new Map()
  for (const el of root.querySelectorAll('*')) {
    if (el.closest(SKIP) || !visible(el)) continue
    const text = ownText(el)
    if (!text) continue
    const { size, weight } = style(el)
    const key = `${size}px / ${weight}`
    const ok = SIZES.includes(size) && WEIGHTS.includes(weight)
    if (!combos.has(key)) combos.set(key, { 'size / weight': key, count: 0, ok: ok ? '✓' : '✗ off-scale', sample: text.slice(0, 40) })
    combos.get(key).count++
    if (!ok) mark(el)
  }
  console.log(`%cMaaS typography probe: ${location.pathname}`, 'font-weight:bold')
  console.log(`Text styles on this page (scale: ${SIZES.join(' / ')}px, weights ${WEIGHTS.join(' / ')}):`)
  console.table([...combos.values()].sort((a, b) => parseFloat(b['size / weight']) - parseFloat(a['size / weight'])))

  const roleRows = []
  for (const [role, { sel, size, weight }] of Object.entries(ROLES)) {
    const found = new Map()
    for (const el of document.querySelectorAll(sel)) {
      if (el.closest(SKIP) || el.closest('[class*="empty"]') || !visible(el) || !(ownText(el) || (el.children.length === 0 && el.textContent.trim()))) continue
      const s = style(el)
      const key = `${s.size}/${s.weight}`
      if (!found.has(key)) found.set(key, { role, actual: key, expected: `${size}/${weight}`, count: 0, ok: s.size === size && s.weight === weight ? '✓' : '✗', sample: el.textContent.trim().slice(0, 30) })
      found.get(key).count++
    }
    roleRows.push(...found.values())
  }
  console.log('Role check (each role should show a single ✓ line):')
  console.table(roleRows.length ? roleRows : [{ role: '(no known roles on this page)' }])
  const bad = [...combos.values()].filter(c => c.ok !== '✓').length + roleRows.filter(r => r.ok !== '✓').length
  console.log(bad ? `${bad} issue(s). Off-scale text is outlined in orange; window.__maasTypeClear() removes the outlines.` : 'All text on this page is on the type scale.')
})()
