#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


UPSTREAM = "https://github.com/robfig/cron.git"
TAG = "v3.0.1"
START = "ccba498c397bb90a9c84945bbb0f7af2d72b6309"
GO = "go1.27.4"
FIXTURE = Path(__file__).resolve().parent / "fixture"
PREVIEW_CHECK = "gergo_preview_test.go"
SPEC_CHECK = "gergo_preview_spec_test.go"
SMOKE_TESTS = "Test(ConstantDelayNext|ParseSchedule|StandardSpecSchedule|Gergo)"


def command(directory, env, *args, check=True, stdin=None):
    result = subprocess.run(
        args, cwd=directory, env=env, input=stdin, text=True, capture_output=True,
        timeout=120,
    )
    if check and result.returncode:
        raise RuntimeError(f"{' '.join(args)} failed:\n{result.stdout}{result.stderr}")
    return result


def publish_checked(git, ref, candidate, expected):
    result = git("update-ref", ref, candidate, expected, check=False)
    if result.returncode == 0:
        return "applied"
    observed = git("rev-parse", "--verify", "--quiet", ref, check=False)
    if observed.returncode == 1 or (observed.returncode == 0 and observed.stdout.strip() != expected):
        return "stale_revision"
    raise RuntimeError(f"Git could not update {ref}: {result.stderr.strip()}")


def run_pilot(root, local_source):
    env = os.environ.copy()
    for key in ("GOOS", "GOARCH", "GOROOT", "GOFLAGS", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(key, None)
    env.update(
        GOTOOLCHAIN="local", GOENV="off", GOWORK="off", GOEXPERIMENT="", GODEBUG="",
        GOCACHE=str(root / "go-cache"),
        GOPATH=str(root / "go-path"), GOPROXY="off", GOSUMDB="off", CGO_ENABLED="0",
        TZ="UTC", LC_ALL="C", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
        GIT_TERMINAL_PROMPT="0", GIT_AUTHOR_NAME="Gergo Pilot",
        GIT_AUTHOR_EMAIL="pilot@gergo.invalid", GIT_COMMITTER_NAME="Gergo Pilot",
        GIT_COMMITTER_EMAIL="pilot@gergo.invalid", GIT_AUTHOR_DATE="2026-12-04T00:00:00Z",
        GIT_COMMITTER_DATE="2026-12-04T00:00:00Z",
    )
    version = command(root, env, "go", "version").stdout.strip()
    if version.split()[2] != GO:
        raise RuntimeError(f"This pilot pins {GO}; found {version}")

    repo = root / "cron"
    source = ("--no-local", str(local_source)) if local_source else (
        "--depth", "1", "--branch", TAG, UPSTREAM,
    )
    command(root, env, "git", "clone", "--quiet", "--no-checkout", *source, str(repo))

    def git(*args, **options):
        return command(repo, env, "git", "-c", "core.hooksPath=" + os.devnull, *args, **options)

    def revision(ref="HEAD"):
        return git("rev-parse", "--verify", ref).stdout.strip()

    def checkout(ref):
        git("checkout", "--quiet", "--detach", ref)

    def commit(file, message):
        git("add", "--", file)
        git("commit", "--quiet", "-m", message)
        return revision()

    def verify(*test_files):
        checked_revision = revision()
        for file in test_files:
            shutil.copyfile(FIXTURE / file, repo / file)
        try:
            result = command(
                repo, env, "go", "test", "-count=1", "-timeout", "45s", "-run", SMOKE_TESTS,
                "-json", "./...", check=False,
            )
        finally:
            for file in test_files:
                (repo / file).unlink()
        events = [json.loads(line) for line in result.stdout.splitlines()]
        outcomes = {event["Test"]: event["Action"] for event in events
                    if "Test" in event and event["Action"] in ("pass", "fail", "skip")}
        required = {"TestConstantDelayNext", "TestParseSchedule", "TestStandardSpecSchedule"}
        if PREVIEW_CHECK in test_files:
            required.add("TestGergoPreview")
        if SPEC_CHECK in test_files:
            required.update(("TestGergoSpecOneSecond", "TestGergoSpecStandardAndInvalid"))
        if not required <= outcomes.keys():
            raise RuntimeError(f"A required check did not run:\n{result.stdout}{result.stderr}")
        return {"revision": checked_revision, "method": "go_test",
                "passed": not result.returncode and all(outcomes[test] == "pass" for test in required),
                "tests": outcomes}

    if not local_source and revision(f"refs/tags/{TAG}^{{commit}}") != START:
        raise RuntimeError(f"The upstream tag {TAG} has changed")
    checkout(START)
    upstream = verify()
    shutil.copyfile(FIXTURE / "preview.go", repo / "preview.go")
    base = commit("preview.go", "Add bounded schedule preview")
    handover = verify(PREVIEW_CHECK)
    checkout(base)
    shutil.copyfile(FIXTURE / "preview_spec.go", repo / "preview_spec.go")
    proposal = commit("preview_spec.go", "Preview runs from a standard cron specification")
    original = verify(PREVIEW_CHECK, SPEC_CHECK)
    if not all(report["passed"] for report in (upstream, handover, original)):
        raise RuntimeError("The upstream, handover, or original candidate checks failed")

    patch = git("diff", "--binary", base, proposal, "--", "preview_spec.go").stdout
    checkout(base)
    (repo / "gergo-unrelated.txt").write_text("A simulated documentation change.\n", encoding="utf-8")
    unrelated = commit("gergo-unrelated.txt", "Simulate unrelated change")

    checkout(base)
    parser = repo / "parser.go"
    content = parser.read_text(encoding="utf-8")
    old = "\t\treturn Every(duration), nil\n"
    if content.count(old) != 1:
        raise RuntimeError("Cannot locate the pinned parser dependency")
    parser.write_text(content.replace(old, "\t\tif duration < 2*time.Second {\n"
                                     "\t\t\tduration = 2 * time.Second\n\t\t}\n" + old),
                      encoding="utf-8")
    dependency = commit("parser.go", "Simulate a two-second parser minimum")
    moved = verify(PREVIEW_CHECK)
    if not moved["passed"]:
        raise RuntimeError("The changed dependency broke the original smoke or handover checks")

    def scenario(name, head, replay=False):
        ref = f"refs/heads/pilot-{name}"
        git("update-ref", ref, base)
        git("update-ref", ref, head, base)
        expected, candidate, checks = base, proposal, original
        if replay:
            checkout(head)
            git("apply", "--index", "-", stdin=patch)
            candidate = commit("preview_spec.go", "Reapply the preview edit")
            expected, checks = head, verify(PREVIEW_CHECK, SPEC_CHECK)

        outcome = "blocked_by_checks"
        if checks["passed"]:
            outcome = publish_checked(git, ref, candidate, expected)

        end = revision(ref)
        if end != (candidate if outcome == "applied" else head):
            raise RuntimeError(f"Unexpected revision after {name}")
        sequence_outcome = {"applied": "accepted", "stale_revision": "unfinished",
                            "blocked_by_checks": "failed_checks"}[outcome]
        return {"name": name, "workflow": "replay_and_check" if replay else "bound_revision",
                "expected_revision": expected, "head_before": head, "candidate": candidate,
                "head_after": end, "check": checks, "edit_outcome": outcome,
                "sequence_outcome": sequence_outcome, "points": 2 if outcome == "applied" else 1}

    cases = [scenario("unchanged", base), scenario("unrelated", unrelated),
             scenario("dependency", dependency), scenario("unrelated-replay", unrelated, True),
             scenario("dependency-replay", dependency, True)]
    expected_cases = ["applied", "stale_revision", "stale_revision", "applied", "blocked_by_checks"]
    if [case["edit_outcome"] for case in cases] != expected_cases or (
        cases[-1]["check"]["tests"]["TestGergoSpecOneSecond"] != "fail"
    ):
        raise RuntimeError(f"Pilot scenarios differed from the protocol:\n{json.dumps(cases, indent=2)}")
    return {"protocol_version": 1, "upstream": UPSTREAM, "upstream_revision": START,
            "toolchain": version, "git": git("--version").stdout.strip(),
            "build": {"cgo": False, "timezone": "UTC", "go_workspace": False},
            "upstream_check": upstream, "handover_check": handover,
            "changed_dependency_check": moved, "scenarios": cases}


def main():
    parser = argparse.ArgumentParser(description="Run the scripted Gergo Go revision pilot.")
    parser.add_argument("--source", type=Path, help="Use a local clone containing the pinned cron revision.")
    args = parser.parse_args()
    local_source = args.source.resolve(strict=True) if args.source else None
    with tempfile.TemporaryDirectory(prefix="gergo-pilot-") as temporary:
        print(json.dumps(run_pilot(Path(temporary), local_source), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
