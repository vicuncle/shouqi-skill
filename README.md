# 收齐 · 客户资料缺口清单与催办（Agent Skill）

给会计所、律所等专业服务机构的 Agent Skill：**一句话说明缺哪些资料，自动补齐客户、月份、资料项和截止日**，输出：

1. 内部缺口看板
2. 客户填写指引
3. 三档催办消息（今天 / 临近 / 到期）
4. 下一步建议
5. （可选）一个「收齐」任务草稿短链：经办人点开、用 WorkBuddy 账号登录并确认后，任务才真正创建

不装收齐、不联网、脚本跑不起来，也能用：会自动退回**纯文案模式**，四段照常输出，不报错、不编造链接。

## 一句话安装（把下面这段发给你的 AI 工具）

> 适用于 WorkBuddy、豆包、Claude Code、Cursor 等任何能装技能的 AI 工具。

```text
帮我安装这个 Skill：https://github.com/vicuncle/shouqi-skill
把仓库克隆或下载到你的 skills 目录，目录名用 shouqi-gap-checklist，确保目录里直接有 SKILL.md、references/、scripts/。
如果你的环境不能访问 GitHub 或不能安装技能，就告诉我应该把哪些文件放到哪里。
装好后回复我：已安装「客户资料缺口清单与催办」。
```

装好后直接说：「明远建材 12 月的资料还缺银行回单、销项发票汇总，截止 1 月 10 号，帮我列个缺口清单和催办消息」。

## 支持平台

| 平台 | 状态 |
|---|---|
| WorkBuddy | 已支持（导入 zip 或复制目录即可） |
| 豆包（豆包工作 / 豆包开放平台） | 已确认可用（上传技能 zip） |
| Claude Code / Cursor / Codex / Gemini CLI 等兼容 Agent Skills 的工具 | 未实测；使用同一 `SKILL.md` + `scripts/` 结构，可自行复制目录尝试 |

## 其他安装方式

### 上传 zip（WorkBuddy / 豆包）

1. 下载打包好的 [`dist/shouqi-gap-checklist-1.2.1.zip`](dist/shouqi-gap-checklist-1.2.1.zip)（解压后是 `shouqi-gap-checklist/` 目录，直接上传这个 zip 即可；不要用 GitHub 的 Download ZIP，那个多套一层目录，平台可能识别不到 `SKILL.md`）；
2. WorkBuddy：技能管理里导入/上传技能；
3. 豆包工作：**插件·技能·伙伴 → 技能 → 添加 → 上传技能**；
4. 上传后新建对话，说一句「XX 会计所给 XX 公司收 12 月的银行回单和发票」即可触发。

### 命令行（Claude Code 等）

```bash
git clone https://github.com/vicuncle/shouqi-skill.git ~/.claude/skills/shouqi-gap-checklist
```

如果你是让 AI 帮你 clone，原样复制上面第一段提示词即可。

## 使用示例

> 明远建材 12 月的资料还缺银行回单、销项发票汇总、进项发票，截止 1 月 10 号，帮我列个缺口清单和催办消息。

Skill 会先给四段文案，并问你要不要生成收齐任务草稿短链。

## 目录结构

```text
SKILL.md                 技能说明（入口）
_meta.json               平台元数据
icon.svg                 图标
CHANGELOG.md             版本记录
references/
  output-template.md     四段输出固定格式
  link-rules.md          链接处理规则
  template-map.md        常见资料清单参考
  example-monthly.md     完整示例（虚构数据）
scripts/
  save_draft.py          保存草稿并返回短链（Python 3 标准库）
  save_draft.js          同上（Node 18+，二选一）
```

## 边界与注意

- 不代账、不报税、不提供财税/法律结论；需要判断处写「请经办人确认」。
- 不编造资料项、日期、链接；短链只来自脚本返回值。
- 草稿短链**只给经办人**，不要放进客户指引和催办消息；客户表单链接在任务确认后从工作台复制。
- 脚本内嵌的 `ACCESS_KEY` 是收齐 Web 应用的公开访问密钥（与分发的 zip 内一致），用于匿名保存草稿；接口有按 IP 限流。如需更换，改 `scripts/save_draft.py` 和 `scripts/save_draft.js` 里的 `ACCESS_KEY`。
- 任务确认环节需要 WorkBuddy 账号登录；没有账号时只能用四段纯文案。

## 版本

当前 1.2.1，详见 [CHANGELOG.md](CHANGELOG.md)。

## License

MIT
