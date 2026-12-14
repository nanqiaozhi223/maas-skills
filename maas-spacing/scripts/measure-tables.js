/*
 * MaaS table density probe. Paste into the DevTools console on any console page.
 * For each visible ant-design table prints header height and padding, first row
 * height and cell padding, and horizontal overflow in px.
 * Expected: headH 43, headPad and cellPad "12 / 16".
 */
(() => {
  const px = (v) => Math.round(parseFloat(v) * 10) / 10
  const rows = []
  document.querySelectorAll('.page-container .ant-table-wrapper').forEach((w, i) => {
    const th = w.querySelector('.ant-table-thead > tr > th:not(.ant-table-selection-column)')
    const tr = w.querySelector('.ant-table-tbody > tr.ant-table-row')
    const td = tr && tr.querySelector('td:not(.ant-table-selection-column)')
    if (!th || !th.getBoundingClientRect().height) return
    const ts = getComputedStyle(th)
    const ds = td && getComputedStyle(td)
    rows.push({
      table: (w.parentElement.className || w.className).toString().split(' ').filter(c => !c.startsWith('css-')).slice(0, 2).join('.') || `#${i}`,
      headH: px(th.getBoundingClientRect().height),
      headPad: `${px(ts.paddingTop)} / ${px(ts.paddingLeft)}`,
      rowH: tr ? px(tr.getBoundingClientRect().height) : '-',
      cellPad: ds ? `${px(ds.paddingTop)} / ${px(ds.paddingLeft)}` : '-',
      overflowX: (() => { const c = w.querySelector('.ant-table-content, .ant-table-body'); return c ? c.scrollWidth - c.clientWidth : '-' })(),
    })
  })
  console.log(`%cMaaS table probe: ${location.pathname}`, 'font-weight:bold')
  console.table(rows.length ? rows : [{ table: '(no tables)' }])
})()
