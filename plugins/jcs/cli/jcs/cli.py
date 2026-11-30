"""jcs: Juniora Course Studio command line.

Usage (from anywhere):
    python "${CLAUDE_PLUGIN_ROOT}/cli/run.py" <command> [...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__


def _client(args):
    from .mcp_client import McpClient
    cache = Path(args.cache) if getattr(args, "cache", None) else None
    return McpClient(cache_dir=cache)


def _print(obj, as_json: bool) -> None:
    if as_json:
        print(json.dumps(obj, ensure_ascii=False, indent=2))
    elif isinstance(obj, str):
        print(obj)
    else:
        print(json.dumps(obj, ensure_ascii=False, indent=2))


def cmd_init(args) -> int:
    from .workspace import init_workspace
    ws = init_workspace(Path(args.path), mode=args.mode, title=args.title,
                        course_id=args.course_id, git=not args.no_git)
    print(f"workspace ready: {ws}")
    return 0


def cmd_state(args) -> int:
    from .workspace import load_state, set_stage, approve_gate, reopen_gate, find_or_die
    ws = find_or_die(Path(args.path))
    if args.action == "show":
        _print(load_state(ws), True)
    elif args.action == "set-stage":
        _print(set_stage(ws, args.value), True)
    elif args.action == "approve":
        _print(approve_gate(ws, args.value, note=args.note or ""), True)
    elif args.action == "reopen":
        state, built_on = reopen_gate(ws, args.value, reason=args.note or "")
        print(f"Gate {args.value} reopened; course is back at stage '{state['stage']}'.")
        revoked = [g for g, v in state["gates"].items() if v.get("reopened_at") and not v["approved"]]
        print("Revoked: " + ", ".join(revoked))
        print("Built on the old decision: " + (", ".join(built_on) or "nothing yet"))
    elif args.action == "production":
        from .workspace import DEFAULT_PRODUCTION, production_text, set_production
        if args.by or args.order or args.reset:
            state = set_production(ws, by=args.by, order=args.order, reset=args.reset)
        else:
            state = load_state(ws)
        prod = state.get("production") or DEFAULT_PRODUCTION
        print(production_text(prod))
        print(json.dumps(prod, ensure_ascii=False))
    return 0


def cmd_status(args) -> int:
    from .workspace import find_or_die, status_text
    print(status_text(find_or_die(Path(args.path))))
    return 0


def cmd_blueprint(args) -> int:
    import yaml
    from . import blueprint
    from .spec_lint import format_report
    bp_path = Path(args.blueprint)
    spec_path = Path(args.spec) if args.spec else bp_path.with_name("spec.yaml")
    findings = blueprint.lint_file(bp_path, spec_path)
    if args.action == "render":
        bp = blueprint.load(bp_path)
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path.exists() else None
        out = bp_path.with_suffix(".md")
        out.write_text(blueprint.render_markdown(bp, spec, findings), encoding="utf-8")
        print(f"wrote {out}")
    elif args.json:
        _print([f.as_dict() for f in findings], True)
    else:
        print(format_report(findings, bp_path))
    return 1 if any(f.severity == "error" for f in findings) else 0


def cmd_inputs(args) -> int:
    from . import inputs
    if args.action == "init":
        if not args.target:
            raise SystemExit("inputs init <folder>")
        made = inputs.init_dir(Path(args.target))
        print(f"inputs folder ready: {Path(args.target).resolve()}"
              + (f" (added {', '.join(p.name for p in made)})" if made else ""))
        return 0
    ws = _ws(args)
    if args.action == "add":
        if not args.target:
            raise SystemExit("inputs add <file-or-folder>")
        src = Path(args.target)
        if not src.exists():
            raise SystemExit(f"not found: {src}")
        copied = inputs.import_into(src, ws)
        print(f"copied {len(copied)} file(s) into inputs/")
        for c in copied:
            print(f"  {c}")
        return 0
    items = inputs.scan(ws / "inputs", rel_to=ws)
    if args.json:
        _print(items, True)
    else:
        print(inputs.format_table(items))
    return 0


def _ws(args):
    from .workspace import find_or_die
    return find_or_die(Path(args.path))


def _report(findings, label, as_json):
    from .spec_lint import format_report
    if as_json:
        _print([f.as_dict() for f in findings], True)
    else:
        print(format_report(findings, Path(label)))
    return 1 if any(f.severity == "error" for f in findings) else 0


def cmd_scaffold(args) -> int:
    import yaml
    from .content import scaffold_lesson
    ws = _ws(args)
    bp = yaml.safe_load((ws / "blueprint.yaml").read_text(encoding="utf-8"))
    chapter, lesson = args.lesson.split("/")
    written = scaffold_lesson(ws, bp, chapter, lesson, overwrite=args.overwrite)
    print(f"{len(written)} file(s) written under content/{args.lesson}" + ("" if written else " (all existed)"))
    return 0


def cmd_lint(args) -> int:
    from .lint import lint_workspace
    ws = _ws(args)
    return _report(lint_workspace(ws, args.lesson, set(args.ignore or [])), args.lesson or "content", args.json)


def cmd_test(args) -> int:
    from .testrun import test_workspace
    ws = _ws(args)
    return _report(test_workspace(ws, args.lesson), args.lesson or "content", args.json)


def cmd_report(args) -> int:
    from .report import pilot_report, qa_report
    if args.kind == "qa":
        print(f"wrote {qa_report(_ws(args))}")
    else:
        print(f"wrote {pilot_report(_ws(args), args.lessons or None)}")
    return 0


def cmd_review(args) -> int:
    from . import review
    from .content import load_lessons
    from .report import lesson_statuses
    ws = _ws(args)
    if args.action == "new-round":
        if not args.lesson:
            raise SystemExit("review new-round <c01/l02>")
        lessons = load_lessons(ws, args.lesson)
        if not lessons:
            raise SystemExit(f"{args.lesson}: no such lesson")
        types = {c.get("type") for c in lessons[0].components.values()}
        n, d, critics = review.new_round(ws, args.lesson, types)
        if n > review.MAX_ROUNDS:
            print(f"warning: round {n} is beyond the {review.MAX_ROUNDS}-round limit; escalate instead")
        print(f"round {n}: {d.relative_to(ws).as_posix()}")
        print("critics: " + ", ".join(critics))
        return 0
    if args.action == "validate":
        findings = []
        for le in load_lessons(ws, args.lesson):
            for n in review.rounds(ws, le.key):
                findings += review.validate_round(ws, le.key, n)
        return _report(findings, "reviews", args.json)
    sts = lesson_statuses(ws, args.lesson)
    if args.json:
        _print([s.as_dict() for s in sts], True)
    else:
        print(review.format_status(sts))
    return 0


def cmd_design(args) -> int:
    from .design import write_css
    print(f"wrote {write_css()}")
    return 0


def cmd_wp(args) -> int:
    from . import wp
    ws = _ws(args)
    if args.action == "build":
        for spec in args.specs:
            out, notes = wp.build(Path(spec), ws)
            print(f"built {out}")
            for n in notes:
                print(f"  warning: {n}")
        return 0
    files = [Path(f) for f in args.specs] or sorted((ws / "web-previews").glob("*/index.html"))
    rows = wp.measure(files)
    if rows is None:
        print("Playwright is not installed: pip install playwright (uses Edge if present, "
              "else run `playwright install chromium`). Skipped.")
        return 0
    bad = 0
    for r in rows:
        flags = [n for n in wp.VIEWPORTS if r[n]["overflow_x"]]
        bad += bool(flags)
        print(f"{r['file']}: " + " · ".join(f"{n} {r[n]['height']}px" for n in wp.VIEWPORTS)
              + f" → iframe {r['suggested_iframe_height']}px" + (f"  OVERFLOW-X in {flags}" if flags else ""))
    return 1 if bad else 0


def cmd_spec_render(args) -> int:
    from .spec_lint import render_file
    print(f"wrote {render_file(Path(args.spec))}")
    return 0


def cmd_spec_lint(args) -> int:
    from .spec_lint import lint_file, format_report
    findings = lint_file(Path(args.spec))
    if args.json:
        _print([f.as_dict() for f in findings], True)
    else:
        print(format_report(findings, Path(args.spec)))
    return 1 if any(f.severity == "error" for f in findings) else 0


def cmd_mcp(args) -> int:
    from . import snapshots
    client = _client(args)
    if args.action == "snapshot":
        _print(snapshots.mcp_snapshot(client), True)
        return 0
    diff = snapshots.mcp_diff(client)
    _print(diff, True)
    return 1 if (diff["added"] or diff["removed"] or diff["changed"]) else 0


def cmd_catalog(args) -> int:
    from . import snapshots
    if args.action == "import":
        if not args.files:
            print("usage: catalog import TRACKS.json COURSES.json [MORE_COURSE_PAGES.json ...]")
            return 2
        _print(snapshots.catalog_import([Path(f) for f in args.files]), True)
        return 0
    _print(snapshots.catalog_refresh(_client(args)), True)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="jcs", description="Juniora Course Studio CLI")
    p.add_argument("--version", action="version", version=f"jcs {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="create a course workspace")
    s.add_argument("path")
    s.add_argument("--mode", choices=["new", "revise"], default="new")
    s.add_argument("--title", default="")
    s.add_argument("--course-id", type=int, default=None)
    s.add_argument("--no-git", action="store_true")
    s.set_defaults(func=cmd_init)

    s = sub.add_parser("state", help="show/update pipeline state")
    s.add_argument("action", choices=["show", "set-stage", "approve", "reopen", "production"])
    s.add_argument("value", nargs="?")
    s.add_argument("--note", help="approval note, or the reason for reopen")
    s.add_argument("--by", choices=["lesson", "phase"], help="production: lesson by lesson, or phase by phase")
    s.add_argument("--order", help='production: e.g. "web_preview, text, components+media" (, = then, + = together)')
    s.add_argument("--reset", action="store_true", help="production: back to the default order")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_state)

    s = sub.add_parser("status", help="where the course is and who it is waiting on")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("blueprint", help="lint or render blueprint.yaml")
    s.add_argument("action", choices=["lint", "render"])
    s.add_argument("blueprint", nargs="?", default="blueprint.yaml")
    s.add_argument("--spec", help="defaults to spec.yaml next to the blueprint")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_blueprint)

    s = sub.add_parser("inputs", help="the course inputs/ folder (anything the human hands over)")
    s.add_argument("action", choices=["init", "add", "scan"],
                   help="init <folder>: new inputs folder with guide + brief; add <src>: copy a file "
                        "or folder into <ws>/inputs/; scan: list inputs with kind/size/duration")
    s.add_argument("target", nargs="?")
    s.add_argument("--json", action="store_true")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_inputs)

    s = sub.add_parser("scaffold", help="create lesson files from the blueprint (stubs with TODO)")
    s.add_argument("lesson", help="c01/l01")
    s.add_argument("--overwrite", action="store_true")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_scaffold)

    s = sub.add_parser("lint", help="check written lessons (LS/LL/LC rules)")
    s.add_argument("--lesson", help="only this lesson, e.g. c01/l01")
    s.add_argument("--ignore", nargs="*")
    s.add_argument("--json", action="store_true")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_lint)

    s = sub.add_parser("test", help="run code, code-completion, judges, web previews (T rules)")
    s.add_argument("--lesson", help="only this lesson, e.g. c01/l01")
    s.add_argument("--json", action="store_true")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_test)

    s = sub.add_parser("review", help="critic review loop: new-round, status, validate")
    s.add_argument("action", choices=["new-round", "status", "validate"])
    s.add_argument("lesson", nargs="?", help="c01/l02 (status/validate: all lessons when omitted)")
    s.add_argument("--json", action="store_true")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_review)

    s = sub.add_parser("report", help="gate reports")
    s.add_argument("kind", choices=["pilot", "qa"])
    s.add_argument("lessons", nargs="*", help="c01/l01 … (default: blueprint `pilot`, else the first lesson)")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_report)

    s = sub.add_parser("design", help="regenerate knowledge/design-system/tokens.css from tokens.json")
    s.add_argument("action", choices=["css"])
    s.set_defaults(func=cmd_design)

    s = sub.add_parser("wp", help="web previews: build from JSON specs, measure with Playwright")
    s.add_argument("action", choices=["build", "measure"])
    s.add_argument("specs", nargs="*", help="build: spec .json files; measure: index.html files (default all)")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_wp)

    s = sub.add_parser("spec", help="spec tools")
    ssub = s.add_subparsers(dest="spec_cmd", required=True)
    sl = ssub.add_parser("lint", help="validate spec.yaml")
    sl.add_argument("spec", nargs="?", default="spec.yaml")
    sl.add_argument("--json", action="store_true")
    sl.set_defaults(func=cmd_spec_lint)
    sr = ssub.add_parser("render", help="write spec.md (gate 0 view) next to spec.yaml")
    sr.add_argument("spec", nargs="?", default="spec.yaml")
    sr.set_defaults(func=cmd_spec_render)

    s = sub.add_parser("mcp", help="snapshot or diff the live MCP tool list")
    s.add_argument("action", choices=["snapshot", "diff"])
    s.set_defaults(func=cmd_mcp)

    s = sub.add_parser("catalog", help="tracks/courses snapshot: import saved MCP list responses")
    s.add_argument("action", choices=["import", "refresh"],
                   help="import = from files saved by the agent (default route); "
                        "refresh = direct HTTP, needs a token (not used today)")
    s.add_argument("files", nargs="*")
    s.add_argument("--cache")
    s.set_defaults(func=cmd_catalog)
    return p


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    from .workspace import StateError
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except StateError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
