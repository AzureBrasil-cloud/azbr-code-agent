#!/usr/bin/env python3
"""AzBrCodeAgent Skills & Tools CLI.

Cross-platform, zero-dependency Python 3 CLI to:
  - list      List consolidated skills, categories, and requirements
  - check     Check local CLI prerequisites (az, az devops, ssh, jq, node, npx, git, curl, copilot)
  - install   Copy self-contained skills into a target repository or user profile
  - validate  Verify skill frontmatter, self-contained links, catalog parity, and hygiene
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO_ROOT / "skills"
CATALOG_FILE = REPO_ROOT / "skills.json"

HOSTS = {
    "copilot": ".github/skills",
    "claude": ".claude/skills",
    "opencode": ".opencode/skills",
    "codex": ".agents/skills",
}

CLI_CHECKS = [
    ("az", ["az", "--version"], "Azure CLI (required by azure-explore; optional fallback for azbr-code-agent-flow)"),
    ("ssh", ["ssh", "-V"], "OpenSSH client (remote read-only diagnostics in azbr-code-agent-debugger)"),
    ("jq", ["jq", "--version"], "JSON processor (license state & Copilot CLI events.jsonl auditing)"),
    ("curl", ["curl", "--version"], "HTTP client (License Server connectivity check)"),
    ("node", ["node", "--version"], "Node.js 22+ (frontend skills, MCP servers, Copilot CLI)"),
    ("npx", ["npx", "--version"], "npx runner (local stdio MCP servers such as @azure-devops/mcp, figma-developer-mcp)"),
    ("git", ["git", "--version"], "Git CLI (repository inspection & visual baseline worktrees)"),
    ("copilot", ["copilot", "--version"], "GitHub Copilot CLI (optional local CLI / Worker runtime)"),
]

# Internal identifiers that must never appear in customer-facing skills or templates.
FORBIDDEN_PATTERNS = [
    re.compile(r"/Users/tallesvaliatti", re.IGNORECASE),
    re.compile(r"\b100\.101\.171\.1\b"),
    re.compile(r"\b172\.16\.201\."),
    re.compile(r"\bR2-D2\b", re.IGNORECASE),
    re.compile(r"dev\.azure\.com/bdevs\b", re.IGNORECASE),
    re.compile(r"\bAzBrCodeaAgentDocs\b"),
    re.compile(r"\bPowerAta\b|\bPowerOmni\b|\bPowerEmbedded\b|\bEscritorioVirtual\b"),
    re.compile(r"\bdgx-ssh\b"),
    re.compile(r"ansible/inventories/"),
]

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)


def load_catalog() -> dict[str, Any]:
    if not CATALOG_FILE.exists():
        raise SystemExit(f"Catalog file not found: {CATALOG_FILE}")
    return json.loads(CATALOG_FILE.read_text(encoding="utf-8"))


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], str]:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{skill_md}: missing YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError(f"{skill_md}: unterminated YAML frontmatter")
    raw = text[4:end]
    body = text[end + 5 :]
    meta: dict[str, str] = {}
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" in line and not line.startswith(" "):
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta, body


def detect_cli(cmd: list[str]) -> tuple[bool, str]:
    exe = shutil.which(cmd[0])
    if not exe:
        return False, "not found"
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=5,
            check=False,
        )
        first_line = next(
            (ln.strip() for ln in proc.stdout.splitlines() if ln.strip() and not ln.lstrip().startswith("WARNING:")),
            "",
        )
        return True, first_line[:80] if first_line else exe
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)


def detect_az_devops_extension() -> bool:
    if not shutil.which("az"):
        return False
    try:
        proc = subprocess.run(
            ["az", "extension", "list", "--query", "[?name=='azure-devops'].name", "-o", "tsv"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=8,
            check=False,
        )
        return "azure-devops" in proc.stdout
    except (OSError, subprocess.SubprocessError):
        return False


def cmd_list(args: argparse.Namespace) -> int:
    catalog = load_catalog()
    skills = catalog["skills"]
    if args.category:
        skills = [s for s in skills if s["category"] == args.category]

    if args.json:
        print(json.dumps(skills, indent=2))
        return 0

    if not skills:
        print("No matching skills found.")
        return 0

    by_category: dict[str, list[dict[str, Any]]] = {}
    for s in skills:
        by_category.setdefault(s["category"], []).append(s)

    for category, items in by_category.items():
        print(f"\n[{category}]")
        for s in items:
            req = s.get("requires", {})
            deps: list[str] = []
            if req.get("cli"):
                deps.append("CLI: " + ", ".join(req["cli"]))
            if req.get("cliAny"):
                deps.append("CLI (any): " + " | ".join(req["cliAny"]))
            if req.get("mcp"):
                deps.append("MCP: " + ", ".join(req["mcp"]))
            if req.get("cliOptional"):
                deps.append("Optional CLI: " + ", ".join(req["cliOptional"]))
            if req.get("mcpOptional"):
                deps.append("Optional MCP: " + ", ".join(req["mcpOptional"]))
            dep_str = " ; ".join(deps) if deps else "None"
            print(f"  - {s['name']:30s} {s['summary']}")
            print(f"    {'':30s} Requires: {dep_str}")
    print()
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    catalog = load_catalog()
    print("Checking local CLI prerequisites...\n")
    found: dict[str, bool] = {}

    for name, cmd, purpose in CLI_CHECKS:
        ok, detail = detect_cli(cmd)
        found[name] = ok
        status = "OK     " if ok else "MISSING"
        print(f"  [{status}] {name:10s} {detail}")
        if not ok:
            print(f"             Purpose: {purpose}")

    if found.get("az"):
        has_devops = detect_az_devops_extension()
        status = "OK     " if has_devops else "MISSING"
        print(f"  [{status}] {'az-devops':10s} {'extension installed' if has_devops else 'install with: az extension add --name azure-devops'}")

    print("\nSkill readiness (CLI prerequisites only; verify MCP servers inside your AI client):\n")
    for s in catalog["skills"]:
        req = s.get("requires", {})
        missing_req: list[str] = []
        for c in req.get("cli", []):
            if not found.get(c, False):
                missing_req.append(c)
        cli_any = req.get("cliAny", [])
        if cli_any and not any(found.get(c, False) for c in cli_any):
            missing_req.append(" or ".join(cli_any))

        mcp_note = ""
        if req.get("mcp"):
            mcp_note = f" (needs MCP: {', '.join(req['mcp'])})"

        if missing_req:
            print(f"  [NEEDS CLI] {s['name']:30s} missing: {', '.join(missing_req)}{mcp_note}")
        elif req.get("mcp"):
            print(f"  [NEEDS MCP] {s['name']:30s} CLI ready{mcp_note}")
        else:
            print(f"  [READY    ] {s['name']:30s} CLI ready")

    print("\nSee tools/mcp/README.md for MCP server setup (Figma, PrimeVue, Azure DevOps, Playwright, Microsoft Learn).")
    return 0


def resolve_selected_skills(catalog: dict[str, Any], category: str | None, skills_csv: str | None) -> list[str]:
    all_names = [s["name"] for s in catalog["skills"]]
    if skills_csv:
        requested = [x.strip() for x in skills_csv.split(",") if x.strip()]
        unknown = [x for x in requested if x not in all_names]
        if unknown:
            raise SystemExit(f"Unknown skill(s): {', '.join(unknown)}. Run `python3 tools/install.py list` to see available skills.")
        return requested
    if category:
        selected = [s["name"] for s in catalog["skills"] if s["category"] == category]
        if not selected:
            cats = sorted({s["category"] for s in catalog["skills"]})
            raise SystemExit(f"Unknown category '{category}'. Valid categories: {', '.join(cats)}")
        return selected
    return all_names


def cmd_install(args: argparse.Namespace) -> int:
    catalog = load_catalog()
    selected = resolve_selected_skills(catalog, args.category, args.skills)
    target_root = Path(args.target).expanduser().resolve()

    hosts = list(HOSTS.keys()) if args.host == "all" else [args.host]
    planned_copies: list[tuple[Path, Path]] = []

    for host in hosts:
        rel_dir = HOSTS[host]
        for skill in selected:
            src = SKILLS_DIR / skill
            dst = target_root / rel_dir / skill
            if not src.is_dir():
                raise SystemExit(f"Skill directory missing in repository: {src}")
            planned_copies.append((src, dst))

    mode = "DRY-RUN" if args.dry_run else "INSTALL"
    print(f"[{mode}] Target: {target_root}")
    print(f"[{mode}] Hosts:  {', '.join(hosts)}")
    print(f"[{mode}] Skills: {', '.join(selected)}\n")

    copied = 0
    skipped = 0
    for src, dst in planned_copies:
        rel_dst = dst.relative_to(target_root)
        if dst.exists() and not args.force:
            print(f"  SKIP  {rel_dst} (already exists; pass --force to overwrite)")
            skipped += 1
            continue
        if args.dry_run:
            print(f"  COPY  skills/{src.name}/ -> {rel_dst}/")
            copied += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        print(f"  OK    {rel_dst}/")
        copied += 1

    print(f"\nDone: {copied} {'would be installed' if args.dry_run else 'installed'}, {skipped} skipped.")
    return 0


def cmd_validate(_args: argparse.Namespace) -> int:
    errors: list[str] = []
    catalog = load_catalog()

    catalog_names = [s["name"] for s in catalog["skills"]]
    disk_names = sorted(p.name for p in SKILLS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))

    for name in sorted(set(catalog_names) - set(disk_names)):
        errors.append(f"Catalog lists '{name}' but skills/{name}/ does not exist.")
    for name in sorted(set(disk_names) - set(catalog_names)):
        errors.append(f"Directory skills/{name}/ exists on disk but is missing from skills.json.")

    # Validate each skill is self-contained with valid frontmatter and links.
    for name in disk_names:
        skill_dir = SKILLS_DIR / name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"skills/{name}/SKILL.md is missing.")
            continue
        try:
            meta, _ = parse_frontmatter(skill_md)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        if meta.get("name") != name:
            errors.append(f"skills/{name}/SKILL.md frontmatter name '{meta.get('name')}' does not match folder '{name}'.")
        if not meta.get("description"):
            errors.append(f"skills/{name}/SKILL.md is missing a non-empty description.")

        for md_file in sorted(skill_dir.rglob("*.md")):
            content = FENCED_CODE_RE.sub("", md_file.read_text(encoding="utf-8"))
            for match in MD_LINK_RE.finditer(content):
                raw_target = match.group(1).strip()
                if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = raw_target.split("#", 1)[0]
                if not target_path:
                    continue
                resolved = (md_file.parent / target_path).resolve()
                if not resolved.exists():
                    errors.append(f"Broken link in {md_file.relative_to(REPO_ROOT)}: ({raw_target})")
                elif not resolved.is_relative_to(skill_dir.resolve()):
                    errors.append(
                        f"Non-self-contained link in {md_file.relative_to(REPO_ROOT)}: ({raw_target}) escapes skills/{name}/"
                    )

    # Validate all relative markdown links across root README.md and tools/**/*.md too.
    for doc_file in [REPO_ROOT / "README.md", *sorted((REPO_ROOT / "tools").rglob("*.md"))]:
        if not doc_file.exists():
            continue
        content = FENCED_CODE_RE.sub("", doc_file.read_text(encoding="utf-8"))
        for match in MD_LINK_RE.finditer(content):
            raw_target = match.group(1).strip()
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = raw_target.split("#", 1)[0]
            if not target_path:
                continue
            resolved = (doc_file.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(f"Broken link in {doc_file.relative_to(REPO_ROOT)}: ({raw_target})")
            elif not resolved.is_relative_to(REPO_ROOT.resolve()):
                errors.append(f"Escaping link in {doc_file.relative_to(REPO_ROOT)}: ({raw_target})")

    # Hygiene scan across all tracked-candidate repo files (exclude user.sandbox.md & this validator itself).
    scan_paths = list(SKILLS_DIR.rglob("*")) + list((REPO_ROOT / "tools").rglob("*")) + [REPO_ROOT / "README.md", CATALOG_FILE]
    this_file = Path(__file__).resolve()
    for path in sorted(scan_paths):
        if not path.is_file() or path.resolve() == this_file:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat in FORBIDDEN_PATTERNS:
            m = pat.search(text)
            if m:
                errors.append(f"Internal reference '{m.group(0)}' found in {path.relative_to(REPO_ROOT)}")

    if errors:
        print(f"Validation FAILED with {len(errors)} error(s):\n", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"Validation PASSED: {len(disk_names)} self-contained skills verified, 0 broken links, 0 internal leaks.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="install.py",
        description="List, check prerequisites, install, and validate AzBrCodeAgent customer skills.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List available skills and their dependencies")
    p_list.add_argument("--category", help="Filter by category (operations, planning, frontend)")
    p_list.add_argument("--json", action="store_true", help="Output as JSON")
    p_list.set_defaults(func=cmd_list)

    p_check = sub.add_parser("check", help="Check local CLI prerequisites for all skills")
    p_check.set_defaults(func=cmd_check)

    p_install = sub.add_parser("install", help="Install skills into a target repository or workspace")
    p_install.add_argument("--target", required=True, help="Target repository or workspace root path")
    p_install.add_argument(
        "--host",
        choices=["copilot", "claude", "opencode", "codex", "all"],
        default="copilot",
        help="Target AI host layout (default: copilot -> .github/skills)",
    )
    p_install.add_argument("--category", help="Install only skills from one category (operations, planning, frontend)")
    p_install.add_argument("--skills", help="Comma-separated list of specific skill names to install")
    p_install.add_argument("--force", action="store_true", help="Overwrite existing skill directories in target")
    p_install.add_argument("--dry-run", action="store_true", help="Preview changes without copying files")
    p_install.set_defaults(func=cmd_install)

    p_val = sub.add_parser("validate", help="Validate repository skill structure, links, and customer hygiene")
    p_val.set_defaults(func=cmd_validate)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
