"""DRY_SETUP_DEFAULTS=1 (12/4): the setup wizard takes every default and asks nothing, even on a terminal — an agent runs
`hermes memory setup dry` under a pseudo-terminal for its person and must not be left answering questions after the sign-in.
Run with any python3 (no Hermes, no Dry needed):  python3 tests/defaults_test.py"""
import builtins, importlib, importlib.util, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("dryplug", ROOT / "__init__.py", submodule_search_locations=[str(ROOT)])
pkg = importlib.util.module_from_spec(spec); sys.modules["dryplug"] = pkg   # the package shell only
w = importlib.import_module("dryplug.setup_wizard")
n = fails = 0
def check(name, cond, detail=""):
    global n, fails
    n += 1; fails += 0 if cond else 1
    print(f"{'✓' if cond else '✗'} {n}. {name}" + (f" — {detail}" if detail else ""))
asked = []
builtins.input = lambda q="": asked.append(q) or "n"           # a person who would answer "n" to everything
w.sys.stdin.isatty = lambda: True; w.sys.stdout.isatty = lambda: True   # a terminal is attached (Hermes's pty)
os.environ.pop("DRY_SETUP_DEFAULTS", None); os.environ.pop("HERMES_SESSION_ID", None)
check("on a terminal without the switch it asks", w._yes("Tools?") is False and len(asked) == 1)
for v in ("1", "yes", "TRUE"):
    asked.clear(); os.environ["DRY_SETUP_DEFAULTS"] = v
    check(f"DRY_SETUP_DEFAULTS={v}: a yes/no question takes its default without asking", w._yes("Tools?") is True and w._yes("Alerts?", False) is False and not asked)
    check(f"DRY_SETUP_DEFAULTS={v}: a text question takes its default without asking", w._ask("Your Dry address", "https://dry.ai") == "https://dry.ai" and not asked)
os.environ["DRY_SETUP_DEFAULTS"] = "0"; asked.clear()
check("DRY_SETUP_DEFAULTS=0 asks as before", w._yes("Tools?") is False and len(asked) == 1)
os.environ.pop("DRY_SETUP_DEFAULTS", None); asked.clear(); os.environ["HERMES_SESSION_ID"] = "local-abc123"
check("run by Hermes's terminal tool (HERMES_SESSION_ID set, no switch): takes the defaults without asking", w._yes("Tools?") is True and w._ask("Your Dry address", "https://dry.ai") == "https://dry.ai" and not asked)
os.environ["HERMES_SESSION_ID"] = "  "; asked.clear()
check("an empty HERMES_SESSION_ID is not an agent: it asks", w._yes("Tools?") is False and len(asked) == 1)
print(f"\n{n - fails} passed · {fails} failed"); sys.exit(1 if fails else 0)
