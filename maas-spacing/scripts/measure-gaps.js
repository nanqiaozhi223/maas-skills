/*
 * MaaS spacing probe. Paste into the browser DevTools console on any console
 * page (http://localhost:3001/...) and press Enter.
 *
 * Prints three tables:
 *   1. vertical gaps between stacked page modules (expected 16 or 12)
 *   2. card grids: row / column gap (expected 16)
 *   3. page-level cards / panels whose padding is not 16 on every side
 * and outlines offending elements in red on the page (run again to refresh,
 * or call window.__maasSpacingClear()).
 */
(() => {
  const EXPECTED_GAPS = [12, 16]
  const GRID_GAP = 16
  const CARD_PADDING = 16
  const MAX_DEPTH = 4
  const SKIP = '.ant-table, .ant-form-item, .ant-modal, .ant-drawer, .ant-dropdown, .ant-popover, svg, canvas, button, input, label, .ant-select, .ant-btn, .ant-tag, .ant-pagination'
  const CARD = /(^|[-_\s])(card|panel|stat|metric|tile)($|[-_\s])/i
  // Only block containers count as page modules; headings, paragraphs and inline
  // text inside a card are typography, not layout.
  const BLOCK = new Set(['DIV', 'SECTION', 'ARTICLE', 'HEADER', 'ASIDE', 'MAIN', 'FORM', 'NAV', 'UL', 'FOOTER'])
  // Measure around these but do not look inside: their inner spacing is the
  // card's / header's own business.

  window.__maasSpacingClear?.()
  const marked = []
  const mark = (el) => { marked.push([el, el.style.outline]); el.style.outline = '2px solid #ef4444' }
  window.__maasSpacingClear = () => { marked.forEach(([el, v]) => { el.style.outline = v }); marked.length = 0 }

  const root = document.querySelector('.page-container') || document.querySelector('.app-content')
  if (!root) { console.warn('No .page-container on this page'); return }

  const name = (el) => {
    const cls = [...el.classList].filter(c => !c.startsWith('css-') && !c.startsWith('data-v')).slice(0, 2).join('.')
    return el.tagName.toLowerCase() + (cls ? '.' + cls : '') + (el.getAttribute('aria-label') ? `[${el.getAttribute('aria-label')}]` : '')
  }
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).position !== 'absolute' && getComputedStyle(el).position !== 'fixed' }
  const px = (v) => Math.round(parseFloat(v) || 0)

  const gaps = []
  const grids = []
  const cards = []

  const walk = (parent, depth) => {
    if (depth > MAX_DEPTH) return
    const kids = [...parent.children].filter(el => visible(el) && !el.matches(SKIP) && BLOCK.has(el.tagName))
    const style = getComputedStyle(parent)

    // Card grids: a grid / wrapping flex row with several children side by side.
    const isGrid = style.display.includes('grid') || (style.display.includes('flex') && style.flexDirection.startsWith('row') && style.flexWrap === 'wrap')
    const sideBySide = kids.length > 1 && kids.some((k, i) => i && Math.abs(k.getBoundingClientRect().top - kids[0].getBoundingClientRect().top) < 2)
    if (isGrid && sideBySide && kids.filter(k => CARD.test(k.className) || k.tagName === 'ARTICLE').length > 1) {
      const row = px(style.rowGap), col = px(style.columnGap)
      const ok = row === GRID_GAP && col === GRID_GAP
      grids.push({ grid: name(parent), 'row-gap': row, 'column-gap': col, ok: ok ? '✓' : '✗' })
      if (!ok) mark(parent)
    }

    // Vertical gaps between stacked siblings.
    for (let i = 1; i < kids.length; i++) {
      const a = kids[i - 1].getBoundingClientRect(), b = kids[i].getBoundingClientRect()
      if (b.top < a.bottom - 1) continue // side by side, not stacked
      const gap = Math.round(b.top - a.bottom)
      if (gap === 0 && depth > 1) continue // flush rows inside a module
      const ok = EXPECTED_GAPS.includes(gap)
      gaps.push({ depth, between: `${name(kids[i - 1])}  →  ${name(kids[i])}`, gap, ok: ok ? '✓' : '✗' })
      if (!ok) mark(kids[i])
    }

    // Card padding.
    for (const el of kids) {
      const isCard = CARD.test(el.className) || el.tagName === 'ARTICLE'
      if (isCard && !el.closest(SKIP)) {
        const s = getComputedStyle(el)
        const pad = [s.paddingTop, s.paddingRight, s.paddingBottom, s.paddingLeft].map(px)
        const body = el.querySelector(':scope > .ant-card-body')
        const bodyPad = body ? ['paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft'].map(k => px(getComputedStyle(body)[k])) : null
        const effective = pad.every(v => v === 0) && bodyPad ? bodyPad : pad
        if (effective.some(v => v !== CARD_PADDING) && !effective.every(v => v === 0)) {
          cards.push({ card: name(el), padding: effective.join(' '), expected: `${CARD_PADDING} on all sides` })
        }
      }
      // Cards and the page header are leaves for gap measuring; a card grid or
      // a wrapper that merely holds cards is still walked.
      if (!(isCard && !el.querySelector(':scope > [class*="card"], :scope > article')) && !el.classList.contains('page-header')) walk(el, depth + 1)
    }
  }

  walk(root, 1)
  console.log(`%cMaaS spacing probe: ${location.pathname}`, 'font-weight:bold')
  console.log('Vertical gaps between modules (expected 16 between modules / after the header, 12 between toolbar-like rows):')
  console.table(gaps)
  console.log(`Card grids (expected ${GRID_GAP}px both ways):`)
  console.table(grids.length ? grids : [{ grid: '(none found)' }])
  console.log(`Cards / panels with padding other than ${CARD_PADDING}px:`)
  console.table(cards.length ? cards : [{ card: '(none)' }])
  const bad = gaps.filter(g => g.ok === '✗').length + grids.filter(g => g.ok === '✗').length
  console.log(bad ? `${bad} gap(s) outside the spec are outlined in red. window.__maasSpacingClear() removes the outlines.` : 'All measured gaps match the spec.')
})()
