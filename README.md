# maas-skills

MaaS 控制台（maas-ui）的 AI 编码助手 skill 合集。

| Skill | 说明 |
|---|---|
| [maas-spacing](maas-spacing/SKILL.md) | 页面间距规范（16 / 12 / 16）、使用场景、常见坑，以及代码扫描和浏览器实测脚本 |

## 安装

```bash
git clone https://github.com/nanqiaozhi223/maas-skills.git
```

把需要的 skill 文件夹（如 `maas-spacing`）整个复制到下面任一位置，文件夹名保持不变：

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
