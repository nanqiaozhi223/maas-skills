---
name: maas-typography
description: |
  MaaS 控制台（maas-ui，Vue 3 + ant-design-vue）的文字规范：六档字号、三档字重、每类模块该用哪一档、改动范围、常见坑，以及检查和实测文字样式的脚本。新建页面、改文字样式、排查"这页标题 / 数字 / 表头和别的页不一样大"时使用。

  Triggers when user mentions:
  - "文字规范" / "字号不一致" / "字重不统一" / "字体大小"
  - "maas-type" / "maas-weight" / "标题字号" / "统计数字字号"
  - "typography tokens" / "font size" in maas-ui
---

# MaaS 控制台文字规范

所有登录后的控制台页面只用 **六档字号、三档字重**。字号和字重一律引用 CSS 变量，不在页面里写死数字。整体调字号只改 `src/styles/tokens.css`。

## 安装

把整个 `maas-typography` 文件夹放到下面任一位置（文件夹名必须是 `maas-typography`）：

- 只给 maas-ui 项目用：`maas-ui/.opencode/skills/maas-typography/`（Claude Code 用 `maas-ui/.claude/skills/maas-typography/`）
- 所有项目都能用：`~/.config/opencode/skills/maas-typography/`（Claude Code 用 `~/.claude/skills/maas-typography/`）

不用 AI 工具的同事直接读这份文档、跑 `scripts/` 里的两个脚本即可。

## 变量

定义在 `src/styles/tokens.css` 的 `:root`。

| 字号变量 | 值 | 字重变量 | 值 |
|---|---|---|---|
| `--maas-type-title` | 20px | `--maas-weight-regular` | 400 |
| `--maas-type-section` | 16px | `--maas-weight-medium` | 500 |
| `--maas-type-body` | 14px | `--maas-weight-semibold` | 600 |
| `--maas-type-caption` | 13px | | |
| `--maas-type-meta` | 12px | | |
| `--maas-type-nav-group` | 11px | | 唯一例外：侧边栏分组标题（控制台、接入与日志…），500 字重 |
| `--maas-type-stat` | 24px | | |

## 每类模块用哪一档

| 角色 | 字号 | 字重 | 例子 |
|---|---|---|---|
| 页面标题 | title 20 | semibold 600 | PageHeader 的 h1、详情页顶部的主标题 |
| 卡片 / 分区标题 | section 16 | semibold 600 | 页面里单独的卡片、面板、图表、设置分组、弹窗里的分组标题 |
| 条目卡片标题 | body 14 | semibold 600 | 网格或列表里重复出现的同类卡片的名称：模型广场的模型名、资源池的容量池卡片名 |
| 正文 | body 14 | regular 400 | 段落、表格单元格、列表行、表单值、卡片主文字 |
| 正文里的强调 | body 14 | medium 500 | 列表里的名称、设置行的标签 |
| 统计卡指标名 | body 14 | medium 500 | 大号数字上方的名称，如"近 24 小时消费" |
| 辅助说明 | caption 13 | regular 400 | 页面副标题、卡片说明、提示、帮助文字、空状态文字 |
| 字段名 | caption 13 | medium 500 | 表单项标签、筛选项标签、详情里的 dt |
| 标签级文字 | meta 12 | medium 500 | 表头、Tag / 徽标 / 胶囊、小号分组标签 |
| 元信息 | meta 12 | regular 400 | 时间戳、ID、单位、脚注、计数、HTML 图例 |
| 统计数字 | stat 24 | semibold 600 | 统计卡、汇总卡里的大号 KPI 数字 |

几条硬规则：

- **没有 12px 以下的文字**（唯一例外是侧边栏分组标题 11px，用 `--maas-type-nav-group`，别的地方不要借用），也没有 12.5、13.5、15、17 这类零散字号。
- **字重只有 400 / 500 / 600**。650、700、800、`bold` 一律算 600；标题之外不用 600，正文强调用 500。
- **12px 只给贴着数据的小字**：表头、标签、时间戳、ID、单位。给人读的名称不要用 12，统计卡指标名用 14，字段名用 13（最初版本把它们都归成 12，实际看太小，已调整）。
- **按角色选档，不按"离哪个数字近"选**。比如一个 15px 的东西，是卡片标题就用 16，是正文就用 14。
- **卡片标题分两档，按"是否重复出现"判断**：
  - 一个区块只有一张、用来给这块内容起名字的卡片（如"调用趋势""模型用量分布""计费配置"），标题用 section 16 / 600。
  - 用 `v-for` 渲染、一屏会出现很多张的同类卡片（如模型卡片、容量池卡片），标题用 body 14 / 600。16px 在网格里太抢眼，卡片一多页面会很重。
  - 拿不准时看模板：标题所在的卡片在 `v-for` 里，就是条目卡片。
- **同类模块必须完全一致**：所有区块卡片标题一样大，所有条目卡片标题一样大，所有表头一样，所有统计数字一样。

## 怎么写

```css
/* 好 */
.xxx-card-title { font-size: var(--maas-type-section); font-weight: var(--maas-weight-semibold); }
.xxx-item-card-name { font-size: var(--maas-type-body); font-weight: var(--maas-weight-semibold); }  /* v-for 里的条目卡片 */
.xxx-stat-label { font-size: var(--maas-type-body); font-weight: var(--maas-weight-medium); }
.xxx-stat-value { font-size: var(--maas-type-stat); font-weight: var(--maas-weight-semibold); }
.xxx-amount { font: var(--maas-weight-medium) var(--maas-type-meta)/18px var(--maas-font-mono); }

/* 不好 */
.xxx-card-title { font-size: 15px; font-weight: 650; }
.xxx-stat-value { font-size: clamp(22px, 2vw, 28px); font-weight: 700; }
.xxx-note { font-size: 11px; }
```

- PageHeader 的标题和副标题、表头已经在 `src/styles/global.css` 统一设置，页面里**不要**再覆盖。
- 移动端媒体查询里的覆盖也要用变量；和桌面一样的覆盖直接删掉。
- 改字号时只动 `font-size` / `font-weight`，行高、颜色、字间距不顺手改。除非固定的 px 行高把文字切掉了，才最小幅度调行高。

## 规范管什么、不管什么

**管**：控制台页面和它们的组件、弹窗、抽屉里的所有文字。

**不管**（保持原样）：
- 用 `font-size` 控制大小的图标、SVG、emoji、头像、logo、加载动画
- ECharts 等图表的配置对象（TypeScript 里的 `fontSize: 11`）
- ant-design 组件上的内联 `:style` 对象（如 `a-badge` 的 `number-style`）
- 代码块 / 代码编辑器的字号（≥ 12px 即可，字重照规范）
- 登录 / 注册等认证页、关于页、法律条款页、错误页、初始化页

## 常见坑

- **字号写在 `font:` 简写里**：`font: 500 12px/18px var(--maas-font-mono)` 这种光搜 `font-size` 搜不到。改成 `font: var(--maas-weight-medium) var(--maas-type-meta)/18px var(--maas-font-mono)`。
- **模板里的内联样式**：`style="font-size: 12px"` 在 `<template>` 里，样式扫描看不到。检查脚本会单独列成 `[inline]`，改成 class。
- **ant-design 的默认值**：表格、Tag、Tabs 等组件自带字号和字重，页面不写样式也可能不合规。最终以浏览器实测为准。
- **全局类名撞车**：`global.css` 里不带前缀的类会命中页面里同名的修饰类，字号莫名其妙变了先查这个（间距规范里 `.brand` 就出过这事）。
- **ant-design 表头默认 600**：ant 自带的 `.ant-table-wrapper th` 规则比一般的 `.ant-table-thead th` 优先级高。`global.css` 里用 `.app-content .ant-table-wrapper .ant-table-thead > tr > th` 压住它，页面里不要再写表头的字号字重。
- **`<strong>` / `<b>` 默认是 700**：浏览器默认加粗不在规范里。`global.css` 用 `.app-content :where(strong, b)` 统一成 600，任何带 class 的规则都能覆盖它。
- **密集表格也用 body 14**：用量日志、审计日志这类列很多的表格以前用 13px。现在单元格统一 14，时间戳、ID、Token 数这类数据用 meta 12（多为等宽字体），这样列宽基本不变。
- **`clamp()` 和 `vw` 字号**：统计数字以前用过 `clamp(22px, 2vw, 28px)`，不同屏宽下大小不同，统一成 `var(--maas-type-stat)`。

## 检查脚本

### 1. 代码扫描：找出写死的字号和字重

```bash
uv run scripts/check_typography.py /path/to/maas-ui
# 只看某些文件
uv run scripts/check_typography.py /path/to/maas-ui --path src/views/KeysView.vue
```

扫描 `src/views`、`src/components`、`src/layouts`、`src/styles` 下的 `.vue` / `.css`（跳过认证页、静态页和图标选择器），按类型列出：
- `[small]` 小于 12px 的字号，一定要改
- `[size]` 写死的字号（含 `font:` 简写）
- `[weight]` 写死的字重
- `[inline]` 模板里的内联 `style="font-size / font-weight..."`

退出码 0 表示所有字号字重都用了变量，1 表示还有。

### 2. 浏览器实测：看页面上实际渲染的字号字重

在 http://localhost:3001 打开任意页面，把 `scripts/measure-type.js` 的全部内容粘到浏览器开发者工具（Console）里回车，会打印两张表：

1. 页面上所有可见文字的"字号 / 字重"组合、数量和示例文字，不在规范里的标 ✗
2. 角色检查：页面标题、页面副标题、卡片标题、表头、表格单元格、统计数字，每个角色应该只有一行 ✓

不合规的文字会在页面上用橙色虚线框出来，`window.__maasTypeClear()` 清除。ant-design 的默认值和继承来的字号只有实测才看得到，**最终以实测为准**。

## 协作流程

1. 发现某页文字不对：先用 `measure-type.js` 实测，把页面路径和角色检查表发给对方。
2. 按"每类模块用哪一档"确定角色，再选变量。拿不准是"辅助说明"还是"元信息"时：给人读的一句话用 caption 13，数据旁边的小字用 meta 12。
3. 改页面自己的 scoped style；`global.css` 等共享样式改动前先确认影响到哪些页面。
4. 改完再实测一遍，并在 maas-ui 目录跑 `npx vue-tsc --noEmit` 和 `npx vitest run`。
5. 需要整体调大或调小：只改 `tokens.css` 里的变量值，不要逐页改。
