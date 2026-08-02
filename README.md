# Digital Human Video Coach

一个面向零基础创作者的 AI 数字人短视频教练 Skill。

它不会先丢给用户一张长问卷，而是先自动盘点对话附件、本机工具、已安装 Skill、项目素材和配置状态，再告诉用户：现在拥有什么、目前能做到哪一步、还缺什么，以及下一步具体怎么操作。

## 一键复制提示词

点击下面代码块右上角的复制按钮，粘贴给 Codex 或其他支持 Skill 的 Agent：

```text
请使用 $digital-human-video-coach 带我从零制作第一条 AI 数字人视频。不要先让我罗列自己有什么；请先自动检查我已经发来的链接和素材、本机工具、已安装 Skill、项目文件及配置状态，只追问机器无法判断的关键信息。每轮请明确告诉我：当前拥有什么、现有条件能做什么、缺少或待核验什么、下一步具体点哪里或做什么，以及看到什么结果才算完成。我是零基础，请用普通人的语言解释，并先带我做 20～30 秒测试片，再逐步做到正式成片和自动化。
```

## 一行安装

```bash
npx skills@latest add Piloting06/digital-human-video-coach
```

也可以下载本仓库，把 `skills/digital-human-video-coach` 文件夹复制到 `~/.codex/skills/`，然后重启 Agent。

## 它会自动识别什么

- 对话中已有的链接、视频、音频、图片、截图和文案；
- Node.js、Python、FFmpeg、Codex、Claude 等本机工具；
- 数字人、配音、浏览器控制、剪辑和渲染相关 Skill；
- 项目里的口播稿、声音样本、人物素材、字幕、品牌资料和成片；
- Fish Audio、HeyGen 等配置项是否存在，但绝不显示密钥值；
- 当前条件能够完成的阶段，以及硬阻塞、可替代项和后续优化项。

账号套餐、余额、数字人和克隆声音等无法从本机可靠判断的信息，会优先在用户已登录的官方后台做只读核验；仍无法核验时，才会请用户登录或提供截图。

## 教学路线

1. 自动体检并解释现状；
2. 确定首条视频的观众、平台和用途；
3. 准备已授权的人脸与声音素材；
4. 分别验证 20～30 秒声音和数字人样片；
5. 完成字幕、资料卡、动画和 MP4 合成；
6. 单点验证成功后，再逐步接成自动化工作流。

## 安全边界

- 只制作本人或已经明确授权的人脸和声音；
- 不读取、打印或提交密钥值；
- 付费生成、上传生物特征素材和公开发布前必须获得用户确认；
- 建议成片明确标注 AI 数字分身或 AI 生成内容。

## 仓库结构

```text
skills/digital-human-video-coach/
├── SKILL.md
├── agents/openai.yaml
├── scripts/audit_readiness.py
└── references/
```

## 相关资源

- [ttfake92-lab/skills](https://github.com/ttfake92-lab/skills)
- [ttfake92-lab/ai-video-agent-prompts](https://github.com/ttfake92-lab/ai-video-agent-prompts)

## 开源许可

本项目采用 [MIT License](LICENSE)。你可以使用、修改和再发布，但需要保留原版权与许可声明。
