#!/usr/bin/env python3
"""Run e2e.py against every forge/* branch (each in its own git worktree)."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True, cwd=HERE).strip()
work = os.path.abspath(sys.argv[1])          # scratch dir for worktrees + servers
branches = sys.argv[2:] or subprocess.check_output(
    ["git", "for-each-ref", "--format=%(refname:short)", "refs/heads/forge/"], text=True, cwd=REPO).split()
results = {}
for br in branches:
    wt = os.path.join(work, "wt", br.replace("/", "_"))
    if not os.path.isdir(wt):
        subprocess.check_call(["git", "worktree", "add", "-q", "--detach", wt, br], cwd=REPO)
    else:  # reuse the worktree but make sure it is at the branch tip
        subprocess.check_call(["git", "checkout", "-q", "--detach", br], cwd=wt)
    rc = subprocess.call([sys.executable, "-I", os.path.join(HERE, "e2e.py"), "--project", wt,
                          "--cache", os.path.join(work, "servers")])
    results[br] = "PASS" if rc == 0 else "FAIL"
print("\n==== SUMMARY ====")
for b, r in results.items():
    print(f"{r}  {b}")
sys.exit(0 if all(r == "PASS" for r in results.values()) else 1)
