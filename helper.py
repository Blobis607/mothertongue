"""MotherTongue: checks a beginner's OpenMinion setup and explains it.

Safety: the checks only read. Everything OpenMinion saves goes into the .om
folder next to this file. The one optional file (setup-report.md) is written
only if you type y.
"""

import argparse
import json
import os
import sys
from importlib import metadata
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE = HERE / ".om"
REPORT = HERE / "setup-report.md"

# Set BEFORE OpenMinion is imported, so it does not use your home folder.
os.environ["OPENMINION_HOME"] = str(STATE)
os.environ["OPENMINION_DATA_ROOT"] = str(STATE / "data")

# name -> (model, environment variable that holds your key)
PROVIDERS = {
    "demo": ("echo", None),
    "openrouter": ("openai/gpt-4.1-mini", "OPENROUTER_API_KEY"),
    "groq": ("openai/gpt-oss-120b", "GROQ_API_KEY"),
}

# code -> language name. Models are weaker in some of these, so the helper
# always adds an English copy, and README says which ones a human has checked.
LANGS = {"en": "English", "yo": "Yoruba", "ig": "Igbo", "ha": "Hausa", "sw": "Swahili"}

INSTRUCTIONS = (
    "You help an absolute beginner. Call check_setup, then explain each result "
    "in short plain English and say what to do about any problem. Define any "
    "technical word. Do not invent results. Then call save_report once with "
    "your explanation. If it is not approved, say nothing was saved."
)


def installed_version():
    try:
        return metadata.version("openminion")
    except metadata.PackageNotFoundError:
        return None


def run_checks(provider, env=None, py=None, in_venv=None, version="auto"):
    """Return (name, passed, hint) for each check. Reads only.

    The extra arguments let tests pretend a setup is broken without touching
    the real machine.
    """
    env = os.environ if env is None else env
    py = sys.version_info if py is None else py
    in_venv = (sys.prefix != sys.base_prefix) if in_venv is None else in_venv
    version = installed_version() if version == "auto" else version
    key_name = PROVIDERS[provider][1]
    checks = [
        ("Python 3.11 or newer", tuple(py[:2]) >= (3, 11),
         "Install a newer Python from python.org."),
        ("Running in a virtual environment", in_venv,
         "A virtual environment is a private toolbox for one project. See README."),
        (f"OpenMinion installed ({version or 'not found'})", version is not None,
         "Run: pip install -r requirements.txt"),
    ]
    if key_name:
        # Only ever report whether the key exists, never its value.
        checks.append((f"{key_name} is set", bool(env.get(key_name)),
                       "Set your key in this terminal. See README."))
    return checks


def format_checks(checks):
    lines = []
    for name, passed, hint in checks:
        lines.append(f"[{'OK' if passed else 'FIX'}] {name}")
        if not passed:
            lines.append(f"      -> {hint}")
    return "\n".join(lines)


def ask_approval(tool_name, args, approval_id):
    # Show the explanation first, so you still get it if you answer no.
    print("\nExplanation\n-----------")
    print((args or {}).get("explanation", "(none given)"))
    print(f"\nThe helper wants to use '{tool_name}' to write {REPORT.name} in this folder.")
    try:
        return input("Allow it? [y/N] ").strip().lower() == "y"
    except (EOFError, KeyboardInterrupt):
        return False


def write_config(provider, model=None):
    """Write a small OpenMinion config. It never contains your key."""
    model = model or PROVIDERS[provider][0]
    name = "echo" if provider == "demo" else provider
    # The supported per-agent model setting is provider_config_overrides.model
    # (agents.<id>.model is not a supported key and is silently ignored).
    agent = {"provider": name}
    if provider != "demo":  # the offline echo provider refuses model overrides
        agent["provider_config_overrides"] = {"model": model}
    config = {"default_agent": "helper", "agents": {"helper": agent}}
    path = STATE / ".openminion" / "agents.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return path


def ask_model(provider, checks, model=None, lang="en"):
    from openminion import Agent, tool

    @tool(min_scope="READ_ONLY")
    def check_setup() -> str:
        """Return the results of the setup checks."""
        return format_checks(checks)

    @tool(dangerous=True)
    def save_report(explanation: str) -> str:
        """Save the explanation to setup-report.md (needs the user's approval)."""
        REPORT.write_text(
            f"# Setup report\n\n```\n{format_checks(checks)}\n```\n\n{explanation}\n",
            encoding="utf-8")
        return "saved"

    name = LANGS[lang]
    extra = "" if lang == "en" else (
        f" Write your explanation in {name} first, then repeat it in English under"
        " the heading 'English:'. Keep file names and commands in English. If you"
        f" are unsure of a {name} word, use the English word instead of guessing.")
    agent = Agent(instructions=INSTRUCTIONS + extra, config_path=str(write_config(provider, model)),
                  tools=[check_setup, save_report])
    asked, saved_before = [], REPORT.stat().st_mtime_ns if REPORT.exists() else None

    def approve(tool_name, args, approval_id):
        asked.append(tool_name)
        return ask_approval(tool_name, args, approval_id)

    result = agent.run("Check my setup and explain it to me.",
                       approval_callback=approve, timeout_seconds=600)  # waiting for y/N counts
    if not asked:
        return str(result.output)
    saved = REPORT.exists() and REPORT.stat().st_mtime_ns != saved_before
    return f"Saved {REPORT.name}." if saved else "Nothing was saved."


def main():
    parser = argparse.ArgumentParser(description="MotherTongue: check your OpenMinion setup, in your own language.")
    parser.add_argument("--provider", choices=PROVIDERS, default="demo")
    parser.add_argument("--model", help="use a different model from your provider")
    parser.add_argument("--lang", choices=LANGS, default="en",
                        help="language for the explanation (English is always added)")
    options = parser.parse_args()
    provider = options.provider

    checks = run_checks(provider)
    print("\nSetup checks\n------------")
    print(format_checks(checks))

    if not all(passed for _, passed, _ in checks):
        print("\nFix the items marked FIX, then run this again.")
        return 1
    if provider == "demo":
        ask_model(provider, checks)
        print("\nDemo mode: OpenMinion started correctly. No AI model was used.")
        return 0
    try:
        print("\nAsking the model...")
        print(ask_model(provider, checks, options.model, options.lang))
    except Exception as error:  # show a beginner-sized message, not a traceback
        import re
        detail = re.sub(r"(gsk_|sk-)[A-Za-z0-9_-]+", r"\1***", str(error))[:500]
        print(f"The model request failed ({type(error).__name__}). "
              "Check your key and internet connection, then try again.")
        print(f"Details (for debugging, keys hidden): {detail}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
