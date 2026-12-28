"""Run: python3 team/herdr-team.test.py"""
import importlib.machinery
import importlib.util
import tempfile
from pathlib import Path

loader = importlib.machinery.SourceFileLoader("herdr_team", str(Path(__file__).with_name("herdr-team")))
t = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(t)

with tempfile.TemporaryDirectory() as tmp:
    t.REPOS_FILE = f"{tmp}/repos.json"
    repo = {"top": tmp, "common": tmp, "branch": "main"}
    me, *others = team = [{"address": a, "program": "codex", "repo": repo} for a in ("t1", "t2", "t3")]
    t.context = lambda: (me, repo, team)
    sent = []
    t.deliver = lambda targets, message_for: sent.append([a["address"] for a in targets]) or {a["address"]: None for a in targets}
    log = lambda: Path(t.log_path(repo)).read_text().splitlines()

    t.main(["herdr-team", "say", "all", "for your information"])
    assert sent == [] and log()[-1].endswith("t1(codex) → all: for your information")
    t.main(["herdr-team", "say", "all", "--wake", "stop"])
    assert sent == [["t2", "t3"]] and log()[-1].endswith("→ all: stop")
    t.main(["herdr-team", "say", "t2", "yours"])
    assert sent[-1] == ["t2"] and log()[-1].endswith("→ t2(codex): yours")
    try:
        t.main(["herdr-team", "say", "all", "--wake"])
        raise AssertionError("an empty message was accepted")
    except SystemExit:
        pass
print("ok")
