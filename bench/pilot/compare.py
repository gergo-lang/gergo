#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from contracts import contract_results, load_contracts
from run import GO, START, TAG, UPSTREAM, command, publish_checked


FILES = Path(__file__).resolve().parent / "comparison"
TEST = "gergo_minutely_test.go"
SMOKE = ("TestConstantDelayNext", "TestParseSchedule", "TestStandardSpecSchedule")
WORKFLOWS = ("text", "symbol", "strict", "recheck")


def compare(root, local_source):
    env = os.environ.copy()
    for key in ("GOOS", "GOARCH", "GOROOT", "GOFLAGS", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(key, None)
    env.update(GOTOOLCHAIN="local", GOENV="off", GOWORK="off", GOEXPERIMENT="", GODEBUG="",
               GOCACHE=str(root / "go-cache"), GOPATH=str(root / "go-path"), GOPROXY="off",
               GOSUMDB="off", CGO_ENABLED="0", TZ="UTC", LC_ALL="C", GIT_TERMINAL_PROMPT="0",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Gergo Pilot",
               GIT_AUTHOR_EMAIL="pilot@gergo.invalid", GIT_COMMITTER_NAME="Gergo Pilot",
               GIT_COMMITTER_EMAIL="pilot@gergo.invalid", GIT_AUTHOR_DATE="2026-12-04T00:00:00Z",
               GIT_COMMITTER_DATE="2026-12-04T00:00:00Z")
    version = command(root, env, "go", "version").stdout.strip()
    if version.split()[2] != GO:
        raise RuntimeError(f"This comparison pins {GO}; found {version}")
    workspace = root / "cron"
    source = ("--no-local", str(local_source)) if local_source else (
        "--depth", "1", "--branch", TAG, UPSTREAM,
    )
    command(root, env, "git", "clone", "--quiet", "--no-checkout", *source, str(workspace))

    def git(*args, **options):
        return command(workspace, env, "git", "-c", "core.hooksPath=" + os.devnull, *args, **options)

    def revision(ref="HEAD"):
        return git("rev-parse", "--verify", ref).stdout.strip()

    def checkout(head):
        git("checkout", "--quiet", "--detach", head)

    def commit(file, message):
        git("add", "--", file)
        git("commit", "--quiet", "-m", message)
        return revision()

    symbol_tool = root / "symbol-edit"
    command(root, env, "go", "build", "-o", str(symbol_tool), str(FILES / "symbol_edit.go"))
    contracts = load_contracts(FILES / "contract.json")
    test_names = sorted(set(SMOKE) | {name for contract in contracts for name in contract["tests"]})
    test_filter = "^(" + "|".join(test_names) + ")$"

    def check(candidate):
        shutil.copyfile(FILES / TEST, workspace / TEST)
        try:
            result = command(workspace, env, "go", "test", "-count=1", "-timeout", "45s",
                             "-run", test_filter, "-json", ".", check=False)
        finally:
            (workspace / TEST).unlink()
        events = [json.loads(line) for line in result.stdout.splitlines()]
        tests = {event["Test"]: event["Action"] for event in events
                 if "Test" in event and event["Action"] in ("pass", "fail", "skip")}
        reports = contract_results(contracts, tests)
        passed = (result.returncode == 0 and all(tests.get(test) == "pass" for test in SMOKE)
                  and all(report["status"] == "passed" for report in reports.values()))
        return {"revision": candidate, "passed": passed, "tests": tests, "contracts": reports}

    original = root / "original.go"
    parser = workspace / "parser.go"
    patch_input = FILES / "agent-text.patch"
    symbol_input = FILES / "agent-symbol.json"

    def prepare(head, kind):
        checkout(head)
        shutil.copyfile(parser, original)
        if kind == "text":
            git("apply", "--index", str(patch_input))
            if git("diff", "--cached", "--name-only").stdout.splitlines() != ["parser.go"]:
                raise RuntimeError("The text submission did not change exactly parser.go")
        else:
            result = command(root, env, str(symbol_tool), "replace", str(original), str(symbol_input))
            parser.write_text(result.stdout, encoding="utf-8")
        command(root, env, str(symbol_tool), "check", str(original), str(parser))
        candidate = commit("parser.go", f"Record {kind} submission")
        return candidate, check(candidate)

    if not local_source and revision(f"refs/tags/{TAG}^{{commit}}") != START:
        raise RuntimeError(f"The upstream tag {TAG} has changed")
    stable = {kind: prepare(START, kind) for kind in ("text", "symbol")}

    checkout(START)
    (workspace / "gergo-unrelated.txt").write_text("A simulated documentation change.\n", encoding="utf-8")
    unrelated = commit("gergo-unrelated.txt", "Simulate unrelated change")
    (workspace / "gergo-unrelated.txt").write_text("A second simulated documentation change.\n", encoding="utf-8")
    moved_again = commit("gergo-unrelated.txt", "Simulate change during recheck")
    checkout(START)
    delay = workspace / "constantdelay.go"
    content = delay.read_text(encoding="utf-8")
    before = "func Every(duration time.Duration) ConstantDelaySchedule {\n"
    if content.count(before) != 1:
        raise RuntimeError("Cannot locate the pinned scheduling dependency")
    delay.write_text(content.replace(before, before + "\tif duration == time.Minute {\n"
                                     "\t\tduration = 2 * time.Minute\n\t}\n"), encoding="utf-8")
    related = commit("constantdelay.go", "Simulate a changed one-minute schedule")

    def publish(condition, head, workflow, advance_to=None):
        ref = f"refs/heads/trial-{condition}-{workflow}"
        git("update-ref", ref, START)
        git("update-ref", ref, head, START)
        kind = "text" if workflow == "text" else "symbol"
        use_saved = workflow == "strict" or head == START
        candidate, checks = stable[kind] if use_saved else prepare(head, kind)
        base = START if use_saved else head
        if advance_to:
            git("update-ref", ref, advance_to, head)
        before_write = advance_to or head
        outcome = "blocked_by_checks"
        if checks["passed"]:
            outcome = publish_checked(git, ref, candidate, base)
        after = revision(ref)
        if after != (candidate if outcome == "applied" else before_write):
            raise RuntimeError(f"Unexpected target revision for {condition}/{workflow}")
        return {"condition": condition, "workflow": workflow, "checked": checks, "base": base,
                "head_before": before_write, "head_after": after, "candidate": candidate,
                "parser_blob": revision(f"{candidate}:parser.go"), "outcome": outcome,
                "score": int(outcome == "applied")}

    scenarios = [("unchanged", START), ("unrelated", unrelated), ("dependency", related)]
    cases = [publish(condition, head, workflow) for condition, head in scenarios
             for workflow in WORKFLOWS]
    cases.append(publish("moves-during-recheck", unrelated, "recheck", moved_again))
    expected = (
        ["applied"] * 4
        + ["applied", "applied", "stale_revision", "applied"]
        + ["blocked_by_checks", "blocked_by_checks", "stale_revision", "blocked_by_checks"]
        + ["stale_revision"]
    )
    if [case["outcome"] for case in cases] != expected:
        raise RuntimeError(f"The fixed comparison outcomes changed:\n{json.dumps(cases, indent=2)}")
    return {"protocol_version": 2, "upstream_revision": START, "go": version,
            "git": git("--version").stdout.strip(),
            "contract_manifest_sha256": hashlib.sha256((FILES / "contract.json").read_bytes()).hexdigest(),
            "submissions": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                            for path in (patch_input, symbol_input)}, "cases": cases}


def main():
    parser = argparse.ArgumentParser(description="Replay two AI submissions in three Go editing workflows.")
    parser.add_argument("--source", type=Path, help="Use a local clone containing the pinned cron revision.")
    args = parser.parse_args()
    local_source = args.source.resolve(strict=True) if args.source else None
    with tempfile.TemporaryDirectory(prefix="gergo-comparison-") as temporary:
        print(json.dumps(compare(Path(temporary), local_source), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
