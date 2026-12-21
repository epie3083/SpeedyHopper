#!/usr/bin/env python3
"""Test one built jar against several Minecraft versions on real NeoForge servers.

usage: python3 tools/e2e/range_e2e.py --jar build/libs/speedyhopper-*.jar --cache /path/to/work 1.20.4 1.20.5 ...
Each version is measured with and without the mod (ratio should be ~8)."""
import argparse, os, re, sys
os.environ["E2E_LOADER"] = "neoforge"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e

ap = argparse.ArgumentParser()
ap.add_argument("--jar", required=True)
ap.add_argument("--cache", required=True)
ap.add_argument("versions", nargs="+")
a = ap.parse_args()
bad = 0
for mc in a.versions:
    srv = os.path.join(os.path.abspath(a.cache), f"{mc}-neoforge")
    for attempt in (1, 2):  # one retry: server start-up / network hiccups are not a verdict on the mod
        try:
            e2e.install_server(mc, "neoforge", srv)
            base, _ = e2e.measure(srv, mc, False, os.path.abspath(a.jar))
            rate, text = e2e.measure(srv, mc, True, os.path.abspath(a.jar))
            errs = re.findall(r"(?i)(mixin apply failed|InvalidInjectionException|Critical injection failure|could not be read|is not available)", text)
            ok = rate / base >= 6.5 and not errs
            print(f"{'PASS' if ok else 'FAIL'} {mc}: ratio={rate / base:.2f} errs={errs[:2]}" + (" (retry)" if attempt == 2 else ""), flush=True)
            bad += not ok
            break
        except Exception as e:
            if attempt == 2:
                print(f"FAIL {mc}: {type(e).__name__}: {str(e)[:160]}", flush=True)
                bad += 1
            else:
                print(f"retry {mc}: {type(e).__name__}: {str(e)[:120]}", flush=True)
sys.exit(1 if bad else 0)
