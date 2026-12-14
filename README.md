# maas-skills

MaaS 控制台（maas-ui）的 AI 编码助手 skill 合集。

| Skill | 说明 |
|---|---|
| [maas-spacing](maas-spacing/SKILL.md) | 页面间距规范（16 / 12 / 16）、使用场景、常见坑，以及代码扫描和浏览器实测脚本 |
| [maas-typography](maas-typography/SKILL.md) | 文字规范（六档字号 20 / 16 / 14 / 13 / 12 / 24、三档字重 400 / 500 / 600）、角色对照、常见坑，以及代码扫描和浏览器实测脚本 |
| [maas-colors](maas-colors/SKILL.md) | 文字颜色规范（四档灰 + 成功 / 警告 / 错误 + 链接色，支持深色模式和主题预设）、角色对照、旧变量名对照、常见坑，以及代码扫描和浏览器实测脚本 |

## 安装

```bash
git clone https://github.com/nanqiaozhi223/maas-skills.git
```

把需要的 skill 文件夹（如 `maas-spacing`、`maas-typography`、`maas-colors`）整个复制到下面任一位置，文件夹名保持不变：

| 工具 | 只给 maas-ui 用 | 所有项目都能用 |
|---|---|---|
| OpenCode | `maas-ui/.opencode/skills/` | `~/.config/opencode/skills/` |
| Claude Code | `maas-ui/.claude/skills/` | `~/.claude/skills/` |

不用 AI 工具也可以直接读 `SKILL.md`，运行 `scripts/` 里的脚本。

## 更新

```bash
cd maas-skills && git pull
```

然后重新复制一遍对应的 skill 文件夹。
