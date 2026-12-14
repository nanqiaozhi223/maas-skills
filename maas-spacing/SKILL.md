---
name: maas-spacing
description: |
  MaaS 控制台（maas-ui，Vue 3 + ant-design-vue）的页面间距规范：五个间距变量、各自的使用场景、改动范围、常见坑，以及检查和实测间距的脚本。新建页面、改页面布局、排查"这页间距和别的页不一样"时使用。

  Triggers when user mentions:
  - "间距规范" / "统一间距" / "间距不一致"
  - "maas-space" / "模块之间的距离" / "卡片内边距"
  - "spacing tokens" / "page spacing" in maas-ui
---

# MaaS 控制台间距规范

所有登录后的控制台页面按 **16 / 12 / 16** 排布。页面级间距只能引用下面五个 CSS 变量，不在页面里写死数字。整体调间距只改 `src/styles/tokens.css` 这一处。

## 安装

把整个 `maas-spacing` 文件夹放到下面任一位置（文件夹名必须是 `maas-spacing`）：

- 只给 maas-ui 项目用：`maas-ui/.opencode/skills/maas-spacing/`（Claude Code 用 `maas-ui/.claude/skills/maas-spacing/`）
- 所有项目都能用：`~/.config/opencode/skills/maas-spacing/`（Claude Code 用 `~/.claude/skills/maas-spacing/`）

不用 AI 工具的同事直接读这份文档、跑 `scripts/` 里的两个脚本即可。`check_spacing.py` 需要 [uv](https://docs.astral.sh/uv/)，没有外部依赖；`measure-gaps.js` 只需浏览器。

## 五个变量

定义在 `src/styles/tokens.css` 的 `:root`。

| 变量 | 值 | 用在哪 |
|---|---|---|
| `--maas-space-header` | 16px | 页面标题（PageHeader）到第一块内容 |
| `--maas-space-section` | 16px | 页面里的大模块之间：统计卡区、图表面板、表格卡片、设置分区 |
| `--maas-space-block` | 12px | 同一模块内的小块之间：Tab / 分段切换、筛选栏、工具栏、搜索行、提示条，以及它们和所控制内容之间（如筛选栏 → 表格） |
| `--maas-space-grid` | 16px | 卡片网格的横向和纵向间距（统计卡、图表卡、套餐卡、模型卡） |
| `--maas-space-card` | 16px | 页面级卡片 / 面板的内边距，四边一致 |

判断用 section 还是 block：去掉这一块后，下面那块还能独立成立 → section；它只是在控制或说明下面那块 → block。

## 一个典型页面

```
PageHeader（标题 + 副标题 + 右侧操作按钮）
        ↕ header 16
分段切换 / Tab
        ↕ block 12
筛选栏 / 工具栏
        ↕ block 12
表格卡片（内边距 card 16）
        ↕ section 16
统计卡网格（卡片之间 grid 16，卡片内边距 card 16）
```

## 怎么写

- PageHeader 的下边距已在 `src/styles/global.css` 的 `.page-header` 统一设置，页面**不要**再给第一块内容加 `margin-top`。不用 PageHeader 的自绘标题，下边距用 `var(--maas-space-header)`。
- 父元素已经是 flex 列或 grid 时，优先用父元素的 `gap`；否则用子元素的 `margin-bottom`。两者不要叠加。
- 模块之间不要写内联 `style="margin-..."`，改成 class。
- 父元素改成 flex 列时，`a-segmented`、`a-radio-group` 这类行内控件会被拉满宽，要加 `align-self: flex-start`。
- `v-if` / `v-show` 隐藏的元素不能留下双倍间距。

```css
/* 好 */
.xxx-page { display: flex; flex-direction: column; gap: var(--maas-space-section); }
.xxx-toolbar { margin-bottom: var(--maas-space-block); }
.xxx-stats { display: grid; gap: var(--maas-space-grid); }
.xxx-stat { padding: var(--maas-space-card); }

/* 不好 */
.xxx-toolbar { margin-bottom: 10px; }
.xxx-stat { padding: 18px 24px; }
```

## 表格内边距

所有页面上的列表表格（ant-design `a-table`）统一 **上下 12px、左右 16px**，表头高度固定 43px（12 + 18 行高 + 12 + 1px 底边）。数据行高度随内容变化（一行或两行），不硬定。

| 变量 | 值 | 用途 |
|---|---|---|
| `--maas-table-pad-y` | 12px | 表头、单元格上下内边距 |
| `--maas-table-pad-x` | 16px | 表头、单元格左右内边距，首列 / 末列贴边距离 |
| `--maas-table-cell-pad-x` | 不设置时等于 `pad-x` | 列很多的日志表可以只缩小内部单元格的左右内边距 |

- 规则写在 `src/styles/global.css`（`.app-content .page-container .ant-table-wrapper .ant-table ...`），优先级高于 ant-design 的 `size="small"` / `"middle"`，页面里**不要**再给 `th` / `td` 写 `padding` 或 `height`。
- 用量日志和用量记录列很多，用 `--maas-table-cell-pad-x` 把内部单元格缩到 6px 以内（随屏宽变化），首列和末列仍是 16px。
- 表头文字不换行，表头里的勾选框、排序箭头、帮助图标都收在 18px 行高里。
- 弹窗、抽屉里的小表格和手写的 `<table>` 不在这条规则里，各自保持紧凑。

**表格在卡片里贴边**：放表格的 `.table-card` 卡片内边距为 0，表头紧贴卡片顶部，文字离卡片边 16px（由单元格内边距提供，不要再给卡片加 16px，否则会变成 32px）。卡片里的搜索栏 `.table-toolbar` 自己留 16px 边距、离表头 12px；分页上下 12px、左右 16px；表头不显示列分隔线。这些都在 `global.css`，页面里不要再写 `.table-card .ant-card-body { padding }`。卡片里不是表格的内容（比如定价页的工具价格面板）由内容自己加 `padding: var(--maas-space-card)`。

## 规范管什么、不管什么

**管**：页面级布局，即模块之间的外边距 / gap、卡片网格间距、页面级卡片和面板的内边距。

**不管**（保持组件自身或 ant-design 的默认值，不要套变量）：
- 表单项、按钮、标签、图标和文字之间的间距
- 表格单元格、列表行
- 弹窗、抽屉、气泡卡片、下拉菜单内部
- 文字排版（行高、段间距）
- 登录 / 注册等认证页

## 常见坑

- **`<a-space wrap>` 吃掉间距**：ant-design 会给它加一个内联的负 `margin-bottom`（默认 -8px），工具栏下方 12px 实际只剩 4px。`global.css` 已用 `.ant-space[style*="margin-bottom: -"] { margin-bottom: 0 !important; }` 统一抵消，不要删这条。
- **`a-row :gutter` 不能用 CSS 变量**：只能写数字，统一写 `16` 或 `[16, 16]`。`a-space` 放在模块之间时 `size` 写 12 或 16。
- **模型广场的卡片网格有 JS 镜像值**：`ModelSquareView.vue` 里的 `CARD_GAP` 常量要和 CSS 的 `--maas-space-grid` 保持一致，改 grid 值时两边一起改。搜索框固定 320px 宽（窄屏占满整行）。
- **我的用量 / 数据看板**：`.usage-page` 用 flex 列 + `gap: section`，筛选栏用 `margin-bottom: calc(var(--maas-space-block) - var(--maas-space-section))` 把筛选栏到汇总卡之间收成 12px。改 section 值时这里会自动跟着算。
- **旧的 `.table-card { margin-top: 4px }` 共享规则已删除**：表格卡片前面的间距由页面自己的工具栏 / 筛选栏 `margin-bottom: var(--maas-space-block)` 提供。
- **全局类名撞车**：`global.css` 里不带前缀的类（如侧边栏 logo 曾用的 `.brand`）会命中页面里同名的修饰类（`.log-metric.brand`），把一行文字撑成 56px 高。代码看不出来，实测时某个模块"莫名很高"先查这个。全局样式里的类要带组件前缀或组合选择器（现在是 `.brand.brand-reference`），页面修饰类也别用 `brand`、`card`、`active` 这类通用词单独做选择器。

## 检查脚本

### 1. 代码扫描：找出还在写死数字的页面级间距

```bash
uv run scripts/check_spacing.py /path/to/maas-ui
# 只看某些文件
uv run scripts/check_spacing.py /path/to/maas-ui --path src/views/KeysView.vue
```

扫描 `src/views`、`src/components`、`src/styles` 下的 `.vue` / `.css`（跳过登录页、静态页、`*Modal/Dialog/Drawer.vue`），按类型列出：
- `[margin]` 页面模块（工具栏、筛选栏、Tab、卡片、网格、分区）上写死的上下外边距
- `[grid]` 卡片网格 / 页面列容器上写死的 `gap`
- `[card]` 页面级卡片、面板上写死的内边距
- `[inline]` 页面模板顶层元素上的内联 `style="margin..."`
- `[gutter]` `:gutter` 不是 16 的 `a-row`

结果是**候选项**，需要逐条判断：命中的可能是卡片内部的小间距，规范不管。退出码 0 表示没有候选项，1 表示有。

目前的基线约 96 条，大多是卡片内部标题、设置面板里的行间距这类规范不管的地方，也有少量真正遗漏的。适合按文件分给不同的人逐个过。

### 2. 浏览器实测：量页面模块之间的实际像素

在 http://localhost:3001 打开任意页面，把 `scripts/measure-gaps.js` 的全部内容粘到浏览器开发者工具（Console）里回车，会打印三张表：

1. 页面上下堆叠的模块之间的垂直间距，应为 16（模块之间 / 标题之后）或 12（工具栏类小块之间）
2. 卡片网格的行 / 列间距，应为 16
3. 内边距不是四边 16 的页面级卡片和面板

不符合的元素会在页面上标红框，`window.__maasSpacingClear()` 清除红框。代码扫描看不出叠加的 margin、负 margin 和 ant-design 的默认值，**最终以实测为准**。

已知会误报、可以忽略的情况：
- 页面标题区、卡片里的文字行（如头像旁的名字和说明）之间 2–8px 的间距
- 模型广场的厂商分组用了紧凑排布（`grid-auto-flow: dense`），DOM 顺序和视觉顺序不同，会算出几百 px 的“间距”
- 模型广场顶部可用性条里的指标块，用分隔线排布，不按卡片内边距算

### 3. 浏览器实测：比较各页表格的表头和行

把 `scripts/measure-tables.js` 粘到浏览器 Console 回车，会列出页面上每个表格的表头高度、表头内边距、首行高度、单元格内边距和横向溢出像素。表头高度应该都是 43，内边距都是 `12 / 16`。

## 协作流程

1. 发现某页间距不对：先用 `measure-gaps.js` 实测，把页面路径和测量结果发给对方。
2. 按上面的"判断用 section 还是 block"确定该用哪个变量。
3. 改页面自己的 scoped style；共享样式（`global.css`、`usage.css` 等）改动前先确认影响到哪些页面。
4. 改完再实测一遍，并在 maas-ui 目录跑 `npx vue-tsc --noEmit` 和 `npx vitest run`。
5. 需要整体调松或调紧：只改 `tokens.css` 里的五个值，不要逐页改。
