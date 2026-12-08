"""`hermes dry …` — shown while dry is the active memory provider.

Hermes loads this file on its own (not as part of the plugin package), so it loads the plugin package that sits beside it.
It imports nothing private from Hermes (Hermes 1.0 publishes the modules a plugin may import; the memory loader is not one)."""
import importlib.util
import os
import sys


def _plugin():
    init = os.path.join(os.path.dirname(os.path.abspath(__file__)), "__init__.py")
    for mod in list(sys.modules.values()):   # already loaded by Hermes in this process: use that one
        if os.path.abspath(getattr(mod, "__file__", "") or "") == init and hasattr(mod, "status_summary"):
            return mod
    name = "dry_hermes_cli_plugin"
    spec = importlib.util.spec_from_file_location(name, init, submodule_search_locations=[os.path.dirname(init)])
    if spec is None or spec.loader is None:
        raise SystemExit("The dry plugin could not be loaded from " + os.path.dirname(init))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _run(args) -> None:
    mod = _plugin()
    sub = getattr(args, "dry_command", None) or "status"
    if sub == "status":
        print(mod.status_summary())
    else:
        print(mod.dry_command(f"{sub} {' '.join(getattr(args, 'text', []) or [])}".strip()))


def register_cli(subparser) -> None:
    subs = subparser.add_subparsers(dest="dry_command")
    subs.add_parser("status", help="Account, address and memory count")
    subs.add_parser("spaces", help="Your Dry spaces, with links")
    for name, help_ in (("find", "Search your Dry memories"), ("save", "Save a memory")):
        p = subs.add_parser(name, help=help_)
        p.add_argument("text", nargs="*")
    subparser.set_defaults(func=_run)
