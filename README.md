# Digital Human Video Coach

简体中文 | [English](README.en.md)

一个面向零基础创作者的 AI 数字人视频陪跑教练 Skill。

即使用户只有 Codex 和配置好的模型，它也会从自动体检开始，陪用户选择路线、打开并注册网页平台、准备授权素材、完成声音和数字人短测试、排查失败，再逐步做到合成试片、正式成片和自动化。它不会冒充 HeyGen 或 Fish Audio，而是负责让小白知道每一步去哪里、点什么、看到什么才算成功。

## 一键复制安装提示词

点击下面代码块右上角的复制按钮，粘贴给 Codex 或其他支持 Skill 的 Agent：

```text
请帮我安装这个 Skill：https://github.com/Piloting06/digital-human-video-coach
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

## 陪跑路线

1. 自动体检并解释现状；
2. 确定公共数字人/本人数字人及免费/低成本路线；
3. 陪同打开官网、注册并核验平台后台；
4. 准备和检查已授权的人脸与声音素材；
5. 分别完成 10～20 秒声音与数字人测试；
6. 完成带字幕的 20～30 秒合成试片；
7. 完成 60～90 秒正式片并真实播放质检；
8. 单点成功后，再逐步接成自动化工作流。

每个阶段都会记录完成证据和唯一的下一步，换一轮对话也能从断点继续。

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
├── scripts/
│   ├── audit_readiness.py
│   └── coach_progress.py
└── references/
```

## 相关资源

- [ttfake92-lab/skills](https://github.com/ttfake92-lab/skills)
- [ttfake92-lab/ai-video-agent-prompts](https://github.com/ttfake92-lab/ai-video-agent-prompts)

## 开源许可

本项目采用 [MIT License](LICENSE)。你可以使用、修改和再发布，但需要保留原版权与许可声明。
