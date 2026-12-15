# MotherTongue

**Setup help for first-time AI builders, in their own language.**

An OpenMinion 0.1 agent that checks a beginner's setup, explains it in plain English or an African language (Yoruba, Igbo, Hausa, Swahili), and asks before saving anything.

## Safest way to run it: GitHub Codespaces (nothing installed on your laptop)
A Codespace is a computer in the cloud that you use through your browser.

1. Put these files in a new GitHub repository.
2. On the repository page: **Code > Codespaces > Create codespace on main**.
3. In the terminal at the bottom:

       python -m venv .venv
       source .venv/bin/activate
       pip install -r requirements.txt
       python helper.py

## Real model run
Get an API key (a private password for a model service) from OpenRouter or Groq.
Type these lines, then paste the key when the cursor waits (it stays hidden):

    read -rs OPENROUTER_API_KEY && export OPENROUTER_API_KEY
    python helper.py --provider openrouter

The default model may cost money. Add `--model <name>` to pick a free one from your provider.
Never put a key in a file or a chat.

## Languages
Add `--lang yo` (Yoruba), `ig` (Igbo), `ha` (Hausa) or `sw` (Swahili). The explanation always comes with an English copy, because models are less reliable in these languages.

| Language | Checked by a fluent human? |
|---|---|
| Yoruba, Igbo, Hausa, Swahili | Not yet. Do not trust a translation until this says yes. |

## Tests
`python tests/test_checks.py` runs 8 broken setups with no model and no network (8/8 pass on Linux).

## What it touches
- Reads: Python version, whether a virtual environment is on, the OpenMinion version, whether a key exists (never its value).
- Writes: the `.om` folder here (OpenMinion's own data), and `setup-report.md` only if you type `y`.
- To remove everything: delete this folder (or the Codespace).

## Status
- Demo mode tested on Linux, Python 3.13: it uses no AI model and made no network connections.
- Tool use and the y/N approval tested with a stand-in model server, **not a real model**.
- The language option is tested only for wiring (the instruction reaches the model), not for translation quality.
- Not tested on Windows or in Codespaces.
- Written with AI help (Claude).
