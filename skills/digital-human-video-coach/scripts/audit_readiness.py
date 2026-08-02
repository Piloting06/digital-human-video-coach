#!/usr/bin/env python3
"""Read-only readiness audit for an AI digital-human video project.

The script never prints secret values and only scans the requested project root
plus standard skill directories.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any


TOOLS: dict[str, list[str]] = {
    "node": ["node", "--version"],
    "npm": ["npm", "--version"],
    "npx": ["npx", "--version"],
    "python3": ["python3", "--version"],
    "ffmpeg": ["ffmpeg", "-version"],
    "ffprobe": ["ffprobe", "-version"],
    "git": ["git", "--version"],
    "codex": ["codex", "--version"],
    "claude": ["claude", "--version"],
}

RELEVANT_VARS = {
    "DEEPSEEK_API_KEY",
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "FISH_API_KEY",
    "FISH_VOICE_ID",
    "FISH_MODEL",
    "HEYGEN_API_KEY",
    "HEYGEN_AVATAR_ID",
    "TAVILY_API_KEY",
}

MEDIA_EXTENSIONS = {
    ".mp3": "audio",
    ".wav": "audio",
    ".m4a": "audio",
    ".aac": "audio",
    ".flac": "audio",
    ".mp4": "video",
    ".mov": "video",
    ".webm": "video",
    ".mkv": "video",
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".webp": "image",
    ".srt": "subtitle",
    ".vtt": "subtitle",
    ".ass": "subtitle",
    ".md": "document",
    ".txt": "document",
    ".docx": "document",
    ".pdf": "document",
}

PROJECT_MARKERS = [
    "brand",
    "references",
    "assets",
    "output",
    "hyperframes",
    "video-spec.md",
    "design.md",
    "script.md",
    "subtitles.srt",
]


def safe_version(command: list[str]) -> dict[str, Any]:
    executable = shutil.which(command[0])
    if not executable:
        return {"installed": False, "path": None, "version": None}
    try:
        proc = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
        first_line = (proc.stdout or proc.stderr).strip().splitlines()
        version = first_line[0][:240] if first_line else "installed"
    except (OSError, subprocess.SubprocessError) as exc:
        version = f"installed; version check failed: {type(exc).__name__}"
    return {"installed": True, "path": executable, "version": version}


def parse_env_names(path: Path) -> dict[str, bool]:
    result: dict[str, bool] = {}
    try:
        for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            match = re.match(r"(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", line)
            if not match:
                continue
            name, raw_value = match.groups()
            if name in RELEVANT_VARS:
                value = raw_value.strip().strip("\"'")
                result[name] = bool(value and not re.search(r"placeholder|your[_ -]?|xxx|changeme", value, re.I))
    except OSError:
        pass
    return result


def discover_config(project: Path) -> dict[str, Any]:
    sources: dict[str, list[str]] = {name: [] for name in RELEVANT_VARS}
    configured: dict[str, bool] = {name: False for name in RELEVANT_VARS}

    for name in RELEVANT_VARS:
        if os.environ.get(name):
            configured[name] = True
            sources[name].append("process environment")

    for filename in (".env", ".env.local", ".env.development", ".env.production"):
        env_path = project / filename
        if not env_path.is_file():
            continue
        for name, present in parse_env_names(env_path).items():
            configured[name] = configured[name] or present
            sources[name].append(filename)

    return {
        name: {"configured": configured[name], "sources": sources[name]}
        for name in sorted(RELEVANT_VARS)
    }


def skill_roots(project: Path) -> list[Path]:
    home = Path.home()
    candidates = [
        home / ".codex" / "skills",
        home / ".agents" / "skills",
        project / ".codex" / "skills",
        project / ".agents" / "skills",
        project / ".claude" / "skills",
    ]
    unique: list[Path] = []
    seen: set[str] = set()
    for candidate in candidates:
        resolved = str(candidate.expanduser().resolve(strict=False))
        if resolved not in seen:
            seen.add(resolved)
            unique.append(candidate)
    return unique


def skill_name_from_file(skill_file: Path) -> str:
    try:
        head = skill_file.read_text(encoding="utf-8", errors="ignore")[:2000]
        match = re.search(r"^name:\s*[\"']?([^\n\"']+)", head, re.MULTILINE)
        if match:
            return match.group(1).strip()
    except OSError:
        pass
    return skill_file.parent.name


def discover_skills(project: Path) -> dict[str, Any]:
    keywords = ("hyperframes", "video", "remotion", "browser", "computer-use", "imagegen", "voice", "audio")
    found: dict[str, list[str]] = {}
    checked: list[str] = []
    for root in skill_roots(project):
        checked.append(str(root))
        if not root.is_dir():
            continue
        try:
            children = list(root.iterdir())
        except OSError:
            continue
        for child in children:
            if not child.is_dir() and not child.is_symlink():
                continue
            name = child.name.lower()
            if any(keyword in name for keyword in keywords):
                found.setdefault(child.name, []).append(str(child))

    plugin_cache = Path.home() / ".codex" / "plugins" / "cache"
    checked.append(str(plugin_cache))
    if plugin_cache.is_dir():
        inspected = 0
        try:
            for skill_file in plugin_cache.rglob("SKILL.md"):
                inspected += 1
                if inspected > 600:
                    break
                name = skill_name_from_file(skill_file)
                if any(keyword in name.lower() for keyword in keywords):
                    found.setdefault(name, []).append(str(skill_file.parent))
        except OSError:
            pass
    return {"checked_roots": checked, "relevant": dict(sorted(found.items()))}


def ffprobe(path: Path) -> dict[str, Any] | None:
    if not shutil.which("ffprobe"):
        return None
    command = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,sample_rate,channels",
        "-of",
        "json",
        str(path),
    ]
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=8, check=False)
        if proc.returncode != 0:
            return {"error": "ffprobe could not read this file"}
        payload = json.loads(proc.stdout)
        duration = payload.get("format", {}).get("duration")
        return {
            "duration_seconds": round(float(duration), 2) if duration else None,
            "streams": payload.get("streams", []),
        }
    except (OSError, ValueError, json.JSONDecodeError, subprocess.SubprocessError):
        return {"error": "ffprobe check failed"}


def discover_assets(project: Path, max_files: int = 2000) -> dict[str, Any]:
    counts: Counter[str] = Counter()
    examples: dict[str, list[str]] = {}
    probed: list[dict[str, Any]] = []
    scanned = 0
    skipped_dirs = {".git", "node_modules", ".next", "dist", "build", "__pycache__"}

    try:
        iterator = project.rglob("*")
        for path in iterator:
            if scanned >= max_files:
                break
            if any(part in skipped_dirs for part in path.parts):
                continue
            if not path.is_file():
                continue
            scanned += 1
            kind = MEDIA_EXTENSIONS.get(path.suffix.lower())
            if not kind:
                continue
            counts[kind] += 1
            rel = str(path.relative_to(project))
            examples.setdefault(kind, [])
            if len(examples[kind]) < 8:
                examples[kind].append(rel)
            if kind in {"audio", "video"} and len(probed) < 30:
                info = ffprobe(path)
                probed.append({"path": rel, "kind": kind, "size_bytes": path.stat().st_size, "media": info})
    except OSError:
        pass

    return {
        "scanned_files": scanned,
        "scan_limit": max_files,
        "counts": dict(counts),
        "examples": examples,
        "media_details": probed,
    }


def detect_markers(project: Path) -> dict[str, bool]:
    return {marker: (project / marker).exists() for marker in PROJECT_MARKERS}


def capability_summary(report: dict[str, Any]) -> dict[str, list[str]]:
    tools = report["tools"]
    config = report["configuration"]
    skills = report["skills"]["relevant"]
    assets = report["assets"]["counts"]

    can_do: list[str] = []
    missing: list[str] = []
    verify: list[str] = []

    if tools["codex"]["installed"] or tools["claude"]["installed"]:
        can_do.append("本机存在 Agent CLI，可承担研究、写稿、分镜和项目编排。")
    else:
        missing.append("未检测到 Codex 或 Claude CLI；仍可手动使用网页 Agent，但本地自动化尚未就绪。")

    if assets.get("document", 0):
        can_do.append("检测到文档素材，可用于口播、品牌风格或资料研究。")
    if assets.get("audio", 0):
        can_do.append("检测到音频，可评估或用作授权声音样本；是否合格仍需试听。")
    if assets.get("video", 0):
        can_do.append("检测到视频，可评估是否为数字人训练素材或现有片段。")

    if config["FISH_API_KEY"]["configured"]:
        verify.append("Fish API Key 已配置，但有效性、余额和使用权尚未核验。")
    else:
        missing.append("未检测到 Fish API Key；可先走网页免费测试，API 自动配音暂不可用。")
    if config["FISH_VOICE_ID"]["configured"]:
        verify.append("Fish Voice ID 已配置，但是否为本人授权声音尚未核验。")
    else:
        missing.append("未检测到 Fish Voice ID；还不能自动使用本人的克隆声音。")

    if config["HEYGEN_API_KEY"]["configured"]:
        verify.append("HeyGen API Key 已配置，但有效性、API 钱包和权限尚未核验。")
    else:
        missing.append("未检测到 HeyGen API Key；可先走网页测试，API 自动数字人暂不可用。")
    if config["HEYGEN_AVATAR_ID"]["configured"]:
        verify.append("HeyGen Avatar ID 已配置，但数字人质量和授权尚未核验。")
    else:
        missing.append("未检测到 HeyGen Avatar ID；还不能自动生成本人的数字人片段。")

    has_render_skill = any("hyperframes" in name.lower() or "remotion" in name.lower() for name in skills)
    if has_render_skill:
        verify.append("检测到相关渲染 Skill；仍需用真实项目验证预览和 MP4 导出。")
    elif tools["ffmpeg"]["installed"]:
        can_do.append("FFmpeg 已安装，可转码、抽帧和基础拼接；参考视频式动态包装仍缺渲染方案。")
    else:
        missing.append("未检测到视频渲染 Skill 或 FFmpeg；当前不能完成稳定合成与检查。")

    return {"can_do_now": can_do, "missing_or_blocked": missing, "needs_verification": verify}


def build_report(project: Path) -> dict[str, Any]:
    tools = {name: safe_version(command) for name, command in TOOLS.items()}
    report: dict[str, Any] = {
        "scope": str(project),
        "tools": tools,
        "skills": discover_skills(project),
        "configuration": discover_config(project),
        "project_markers": detect_markers(project),
        "assets": discover_assets(project),
    }
    report["assessment"] = capability_summary(report)
    return report


def markdown(report: dict[str, Any]) -> str:
    lines = [
        "# 数字人视频生产条件体检",
        "",
        f"- 检查范围：`{report['scope']}`",
        "- 安全说明：只报告配置项是否存在，不显示任何密钥值。",
        "",
        "## 已检测到的本机工具",
        "",
        "| 工具 | 状态 | 版本/说明 |",
        "|---|---|---|",
    ]
    for name, info in report["tools"].items():
        status = "已安装" if info["installed"] else "未检测到"
        detail = (info["version"] or "—").replace("|", "\\|")
        lines.append(f"| {name} | {status} | {detail} |")

    lines.extend(["", "## 相关 Skill", ""])
    relevant = report["skills"]["relevant"]
    if relevant:
        for name, paths in relevant.items():
            lines.append(f"- `{name}`：{', '.join(paths)}")
    else:
        lines.append("- 未在标准目录中检测到数字人视频相关 Skill。")

    lines.extend(["", "## 配置状态", "", "| 配置项 | 状态 | 来源 |", "|---|---|---|"])
    for name, info in report["configuration"].items():
        status = "已配置，待核验" if info["configured"] else "未检测到"
        sources = ", ".join(info["sources"]) or "—"
        lines.append(f"| {name} | {status} | {sources} |")

    counts = report["assets"]["counts"]
    lines.extend(["", "## 项目素材", ""])
    if counts:
        lines.append("- " + "；".join(f"{kind}：{count}" for kind, count in sorted(counts.items())))
    else:
        lines.append("- 检查范围内未检测到常见音视频、图片、字幕或文档素材。")

    assessment = report["assessment"]
    lines.extend(["", "## 现在能做", ""])
    lines.extend(f"- {item}" for item in assessment["can_do_now"] or ["尚无足够证据判断可执行能力。"])
    lines.extend(["", "## 还缺或被阻塞", ""])
    lines.extend(f"- {item}" for item in assessment["missing_or_blocked"] or ["未发现明确硬阻塞。"])
    lines.extend(["", "## 仍需核验", ""])
    lines.extend(f"- {item}" for item in assessment["needs_verification"] or ["暂无。"])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit AI digital-human video readiness without exposing secrets.")
    parser.add_argument("--project", default=".", help="Project directory to inspect; defaults to the current directory.")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args()

    project = Path(args.project).expanduser().resolve()
    if not project.exists() or not project.is_dir():
        parser.error(f"project directory does not exist: {project}")

    report = build_report(project)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(markdown(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
