#!/usr/bin/env python3
"""Track a beginner's digital-human video coaching progress.

The progress file never stores passwords, cookies, API keys, or secret values.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


STAGES = [
    ("inventory", "现状体检"),
    ("route", "路线确定"),
    ("accounts", "账号就绪"),
    ("identity_materials", "素材就绪"),
    ("voice_pilot", "声音试片"),
    ("avatar_pilot", "数字人试片"),
    ("composite_pilot", "合成试片"),
    ("formal_video", "正式成片"),
    ("automation", "逐步自动化"),
]
VALID_STATUSES = {"not_started", "in_progress", "blocked", "completed"}
SENSITIVE = re.compile(
    r"(?:api[_ -]?key|token|password|secret)\s*[:=]\s*\S+"
    r"|(?:gh[opsu]_|sk-|AIza)[A-Za-z0-9_-]{12,}",
    re.IGNORECASE,
)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def state_path(project: Path) -> Path:
    return project / ".digital-human-coach" / "progress.json"


def reject_sensitive(value: str) -> None:
    if SENSITIVE.search(value):
        raise SystemExit("拒绝记录疑似密钥或密码；请只写“已配置”及非敏感证据。")


def initial_state(project: Path) -> dict[str, Any]:
    timestamp = now()
    return {
        "schema_version": 1,
        "project_root": str(project.resolve()),
        "created_at": timestamp,
        "updated_at": timestamp,
        "current_stage": "inventory",
        "goal": {
            "publish_platform": None,
            "topic": None,
            "identity_route": None,
            "budget_route": None,
        },
        "stages": {
            name: {
                "label": label,
                "status": "in_progress" if name == "inventory" else "not_started",
                "evidence": [],
                "note": None,
                "updated_at": timestamp if name == "inventory" else None,
            }
            for name, label in STAGES
        },
        "next_action": "完成自动体检并确定第一条测试片路线。",
    }


def load_state(project: Path) -> dict[str, Any]:
    path = state_path(project)
    if not path.is_file():
        raise SystemExit(f"未找到进度文件：{path}。请先运行 init。")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"无法读取进度文件：{type(exc).__name__}") from exc


def save_state(project: Path, state: dict[str, Any]) -> None:
    path = state_path(project)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def init_project(project: Path) -> dict[str, Any]:
    project.mkdir(parents=True, exist_ok=True)
    for rel in ("materials/voice", "materials/avatar", "work", "output"):
        (project / rel).mkdir(parents=True, exist_ok=True)

    path = state_path(project)
    if path.exists():
        return load_state(project)

    state = initial_state(project)
    save_state(project, state)

    brief = project / "brief.md"
    if not brief.exists():
        brief.write_text(
            "# 第一条数字人视频\n\n"
            "- 发布平台：待确认\n"
            "- 主题：待确认\n"
            "- 目标观众：待确认\n"
            "- 身份路线：公共数字人 / 本人数字人（待确认）\n"
            "- 预算路线：免费测试 / 低成本首片 / 稳定生产（待确认）\n",
            encoding="utf-8",
        )
    return state


def next_incomplete(state: dict[str, Any]) -> str:
    for name, _ in STAGES:
        if state["stages"][name]["status"] != "completed":
            return name
    return "automation"


def mark_stage(
    project: Path,
    stage: str,
    status: str,
    evidence: str | None,
    note: str | None,
    next_action: str | None,
) -> dict[str, Any]:
    if stage not in dict(STAGES):
        raise SystemExit(f"未知阶段：{stage}")
    if status not in VALID_STATUSES:
        raise SystemExit(f"未知状态：{status}")
    for value in (evidence, note, next_action):
        if value:
            reject_sensitive(value)

    state = load_state(project)
    item = state["stages"][stage]
    item["status"] = status
    item["updated_at"] = now()
    if evidence and evidence not in item["evidence"]:
        item["evidence"].append(evidence)
    if note:
        item["note"] = note

    if status in {"in_progress", "blocked"}:
        state["current_stage"] = stage
    elif status == "completed":
        state["current_stage"] = next_incomplete(state)

    if next_action:
        state["next_action"] = next_action
    state["updated_at"] = now()
    save_state(project, state)
    return state


def markdown(state: dict[str, Any]) -> str:
    lines = [
        "# 数字人视频陪跑进度",
        "",
        f"- 当前阶段：{state['current_stage']}",
        f"- 下一步：{state.get('next_action') or '待确定'}",
        f"- 更新时间：{state['updated_at']}",
        "",
        "| 阶段 | 状态 | 证据 |",
        "|---|---|---|",
    ]
    for name, label in STAGES:
        item = state["stages"][name]
        evidence = "；".join(item.get("evidence") or []) or "—"
        lines.append(f"| {label}（{name}） | {item['status']} | {evidence} |")
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track digital-human video coaching progress.")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Create a coaching project and progress file.")
    init.add_argument("--project", required=True)

    show = sub.add_parser("show", help="Show current coaching progress.")
    show.add_argument("--project", required=True)
    show.add_argument("--format", choices=("markdown", "json"), default="markdown")

    mark = sub.add_parser("mark", help="Update a coaching stage.")
    mark.add_argument("--project", required=True)
    mark.add_argument("--stage", required=True, choices=[name for name, _ in STAGES])
    mark.add_argument("--status", required=True, choices=sorted(VALID_STATUSES))
    mark.add_argument("--evidence")
    mark.add_argument("--note")
    mark.add_argument("--next-action")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    project = Path(args.project).expanduser().resolve()

    if args.command == "init":
        state = init_project(project)
        print(markdown(state), end="")
    elif args.command == "show":
        state = load_state(project)
        if args.format == "json":
            print(json.dumps(state, ensure_ascii=False, indent=2))
        else:
            print(markdown(state), end="")
    else:
        state = mark_stage(
            project,
            args.stage,
            args.status,
            args.evidence,
            args.note,
            args.next_action,
        )
        print(markdown(state), end="")


if __name__ == "__main__":
    main()
