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
        _print(approve_gate(ws, args.value, note=args.note or "", via=args.via), True)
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
        ws = bp_path.resolve().parent
        out.write_text(blueprint.render_plan(bp, spec, findings, ws), encoding="utf-8")
        details = ws / "reports" / "plan-details.md"
        details.parent.mkdir(exist_ok=True)
        details.write_text(blueprint.render_markdown(bp, spec, findings), encoding="utf-8")
        print(f"wrote {out} (plan gate page) and {details}")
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
    elif args.kind == "audit":
        from .report import audit_report
        print(f"wrote {audit_report(_ws(args))}")
    else:
        print(f"wrote {pilot_report(_ws(args), args.lessons or None)}")
    return 0


def cmd_preview(args) -> int:
    from .preview import build
    # a course workspace, or any folder with content/ (e.g. plugins/jcs/examples/component-demo)
    folder = Path(args.path)
    ws = folder.resolve() if (folder / "content").is_dir() else _ws(args)
    index = build(ws, args.lessons or None, embed_font=not args.no_font)
    print(f"wrote {index}")
    print("open it in a browser; the folder reports/preview/ is self-contained (can be published as one page)")
    return 0


def cmd_sync(args) -> int:
    from . import sync
    ws = _ws(args)
    if args.action == "plan":
        from .lint import lint_workspace
        from .testrun import test_workspace
        plan = sync.make_plan(ws, lint_workspace(ws) + test_workspace(ws))
        print(sync.plan_summary(plan))
        print("wrote reports/sync-plan.md and reports/manual-steps.md")
        return 1 if plan["machine_errors"] or any(o["blocked"] for o in plan["ops"]) else 0
    if args.action == "next":
        op = sync.next_op(ws)
        if op is None:
            print("all ops done (or blocked): run `sync fetch-list`, fetch, then `sync verify`")
            return 0
        _print(op, True)
        return 0
    if args.action == "done":
        if args.n is None:
            raise SystemExit("sync done <n> --response '<tool result>' | --id <site id>")
        op = sync.mark_done(ws, args.n, response=args.response, site_id=args.id)
        print(f"#{op['n']} {op['op']} {op['key']} → done")
        return 0
    if args.action == "link":
        if not args.key or not args.id:
            raise SystemExit("sync link <key> --id <site id>   (e.g. sync link course --id 52)")
        from .payloads import build_records
        rec = next((r for r in build_records(ws) if r.key == args.key), None)
        led = sync.load_ledger(ws)
        led["keys"][args.key] = {"id": args.id, "model": rec.model if rec else None,
                                 "hash": None, "version": None, "at": "linked"}
        sync.save_ledger(ws, led)
        print(f"linked {args.key} → site id {args.id} (next plan updates it instead of creating)")
        return 0
    if args.action == "fetch-list":
        _print(sync.fetch_list(ws), True)
        return 0
    findings, path = sync.verify(ws)
    print(f"wrote {path.relative_to(ws).as_posix()}")
    return _report(findings, "sync verify", args.json)


def cmd_export(args) -> int:
    from . import export
    ws = _ws(args)
    if args.action == "next":
        need, _ = export.walk(ws, args.course)
        batch = need[: args.batch]
        _print({"missing": len(need), "batch": batch}, True)
        return 0
    findings, path = export.build(ws, args.course)
    print(f"wrote content/, blueprint.yaml, ledger keys and {path.relative_to(ws).as_posix()}")
    return _report(findings, "export", args.json)


def cmd_analytics(args) -> int:
    from . import analytics
    ws = _ws(args)
    if args.action == "import":
        if not args.card or not args.file:
            raise SystemExit("analytics import --card 2920 <saved result.json>")
        print(f"imported {analytics.import_card(ws, args.card, Path(args.file))} rows of card {args.card}")
        return 0
    print(f"wrote {analytics.report(ws)}")
    return 0


def cmd_retro(args) -> int:
    from . import maint
    print(f"wrote {maint.retro_stats(_ws(args))}")
    return 0


def cmd_problem(args) -> int:
    from . import problems
    start = Path(args.path)
    try:
        if args.action == "add":
            e = problems.add(start, component=args.component, what=args.what, expected=args.expected,
                             steps=args.steps, workaround=args.workaround)
            print(f"recorded plugin problem #{e['id']} in {problems.log_path(start)}")
        elif args.action == "list":
            print(problems.format_list(problems.entries(start, only_unfiled=args.open)))
        elif args.action == "issue":
            d = problems.draft(start, args.id)
            print(f"TITLE: {d['title']}\n\n{d['body']}\nCheck for an existing issue first:\n  {d['search']}\n"
                  f"Create it only after the human agrees (gh issue create --repo {d['repo']}), or give them:\n"
                  f"  {d['url']}")
        else:
            e = problems.link(start, args.id, issue=args.issue, status=args.status)
            print(f"#{e['id']} is now {e['status']}" + (f" ({e['issue']})" if e.get("issue") else ""))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


def cmd_calibrate(args) -> int:
    from . import maint
    ws = _ws(args)
    if args.action == "plant":
        if not args.target:
            raise SystemExit("calibrate plant <c01/l02> [--seed N]")
        run = maint.plant(ws, args.target, seed=args.seed)
        key = json.loads((run / "calibration-key.json").read_text(encoding="utf-8"))
        print(f"run: {run}")
        print(f"planted {len(key['planted'])} errors for: " + ", ".join(sorted({p['critic'] for p in key['planted']})))
        return 0
    if not args.target:
        raise SystemExit("calibrate score <run folder>")
    result, path = maint.score(Path(args.target))
    print(f"recall {result['total']} · " + ", ".join(f"{c} {r}" for c, r in sorted(result["recall"].items())))
    print(f"wrote {path}")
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
    from . import maint, snapshots
    if args.action == "accept":
        if not args.source:
            raise SystemExit("mcp accept --from tools.json")
        print(f"snapshot updated: {maint.mcp_accept(Path(args.source))} tools")
        return 0
    if args.action == "resources":
        if not args.dir:
            raise SystemExit("mcp resources --dir <folder with the saved resource .md files>")
        diff = maint.resources_diff(Path(args.dir))
        _print(diff, True)
        return 1 if any(diff.values()) else 0
    if args.action == "diff" and args.source:
        diff = maint.mcp_diff_file(Path(args.source))
        _print(diff, True)
        return 1 if (diff["added"] or diff["removed"] or diff["changed"]) else 0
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
    s.add_argument("--via", choices=["command", "chat"], default="command",
                   help="approve: how the human approved (chat replies count only for plan and pilot)")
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

    s = sub.add_parser("sync", help="publish through the MCP tools: plan, next, done, link, fetch-list, verify")
    s.add_argument("action", choices=["plan", "next", "done", "link", "fetch-list", "verify"])
    s.add_argument("n", nargs="?", type=int, help="done: the op number")
    s.add_argument("--key", help="link: local key (course, c01, c01/l02, comp:multi_choice:<slug> …)")
    s.add_argument("--id", type=int, help="done/link: the site id")
    s.add_argument("--response", help="done: the MCP tool result (JSON text)")
    s.add_argument("--json", action="store_true")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_sync)

    s = sub.add_parser("export", help="live course → workspace (revise mode): next, build")
    s.add_argument("action", choices=["next", "build"])
    s.add_argument("--course", type=int, required=True, help="site course id")
    s.add_argument("--batch", type=int, default=25, help="next: how many reads to list")
    s.add_argument("--json", action="store_true")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_export)

    s = sub.add_parser("analytics", help="Metabase evidence: import a saved card result, report")
    s.add_argument("action", choices=["import", "report"])
    s.add_argument("file", nargs="?")
    s.add_argument("--card", type=int, choices=[2917, 2920, 2921])
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_analytics)

    s = sub.add_parser("retro", help="review and gate statistics of a course")
    s.add_argument("action", choices=["stats"])
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_retro)

    s = sub.add_parser("problem", help="record plugin problems (add, list, issue draft, link); sends nothing")
    s.add_argument("action", choices=["add", "list", "issue", "link"])
    s.add_argument("id", nargs="?", type=int, help="issue/link: the entry number")
    s.add_argument("--component", default="other", help="hook, lint-rule, skill, agent, command, cli, other")
    s.add_argument("--what", default="", help="what happened")
    s.add_argument("--expected", default="")
    s.add_argument("--steps", default="", help="steps to reproduce")
    s.add_argument("--workaround", default="")
    s.add_argument("--open", action="store_true", help="list: only entries with no issue yet")
    s.add_argument("--issue", help="link: GitHub issue number or url")
    s.add_argument("--status", choices=["open", "filed", "resolved"])
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_problem)

    s = sub.add_parser("calibrate", help="critic calibration: plant errors in a lesson copy, score recall")
    s.add_argument("action", choices=["plant", "score"])
    s.add_argument("target", nargs="?", help="plant: lesson key; score: the run folder")
    s.add_argument("--seed", type=int, default=1)
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_calibrate)

    s = sub.add_parser("review", help="critic review loop: new-round, status, validate")
    s.add_argument("action", choices=["new-round", "status", "validate"])
    s.add_argument("lesson", nargs="?", help="c01/l02 (status/validate: all lessons when omitted)")
    s.add_argument("--json", action="store_true")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_review)

    s = sub.add_parser("report", help="gate reports")
    s.add_argument("kind", choices=["pilot", "qa", "audit"])
    s.add_argument("lessons", nargs="*", help="c01/l01 … (default: blueprint `pilot`, else the first lesson)")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_report)

    s = sub.add_parser("preview", help="lessons as a learner sees them on a phone: reports/preview/index.html")
    s.add_argument("lessons", nargs="*", help="c01/l01 … (default: every written lesson)")
    s.add_argument("--no-font", action="store_true", help="do not copy the installed Dana font into the folder")
    s.add_argument("--path", default=".")
    s.set_defaults(func=cmd_preview)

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

    s = sub.add_parser("mcp", help="MCP change detection: diff/accept a saved tool list, compare resources")
    s.add_argument("action", choices=["snapshot", "diff", "accept", "resources"],
                   help="diff --from tools.json (no token needed); accept --from tools.json; "
                        "resources --dir saved/; snapshot and plain diff need a token")
    s.add_argument("--from", dest="source", help="tools.json written by the agent from its live tool list")
    s.add_argument("--dir", help="resources: folder with the saved resource .md files")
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
