# Remove the mobile ws-tabs hide rule so the unified entry is reachable on phones.
import sys

OLD = "  #app .ws-tabs{display:none}\n  .tb-x{display:none!important}"
NEW = "  .tb-x{display:none!important}"

for f in sys.argv[1:]:
    src = open(f, encoding="utf-8").read()
    n = src.count(OLD)
    if n != 1:
        print(f"SKIP {f}: pattern count={n}")
        continue
    open(f, "w", encoding="utf-8").write(src.replace(OLD, NEW))
    print(f"OK   {f}: mobile ws-tabs enabled")
