# MotherTongue

**Setup help for first-time AI builders, in their own language.**

An OpenMinion 0.1 agent that checks a beginner's setup, explains it in plain English or an African language (Yoruba, Igbo, Hausa, Swahili), and asks before saving anything.

## Safest way to run it: GitHub Codespaces (nothing installed on your laptop)
A Codespace is a computer in the cloud that you use through your browser.

1. On this repository's page: **Code > Codespaces > Create codespace on main**.
2. In the terminal at the bottom:

       python -m venv .venv
       source .venv/bin/activate
       pip install -r requirements.txt
       python helper.py

## Real model run
Get an API key (a private password for a model service) from OpenRouter or Groq.
Type these lines, then paste the key when the cursor waits (it stays hidden):

    read -rs GROQ_API_KEY && export GROQ_API_KEY
    python helper.py --provider groq --model openai/gpt-oss-120b

Nothing shows while you paste the key; that is normal. Paste the whole key, then press Enter.
Use `--model` to pick a model your account can use (tested: `openai/gpt-oss-120b` on Groq). OpenRouter also works: `--provider openrouter`.
Each new terminal forgets the key and starts with the virtual environment off, so run `source .venv/bin/activate` and the key line again.
Never put a key in a file or a chat.

## Languages
Add `--lang yo` (Yoruba), `ig` (Igbo), `ha` (Hausa) or `sw` (Swahili). The explanation always comes with an English copy, because models are less reliable in these languages.

| Language | Checked by a fluent human? |
|---|---|
| Yoruba | Real run on 19 Dec: underdots present, tone marks mostly missing. Not yet rated by a fluent speaker. |
| Igbo, Hausa, Swahili | Not run yet. |

### What research says about these languages
Published scores for GPT-4o (an older model) on [IrokoBench](https://arxiv.org/abs/2406.03368), a benchmark for African languages (NAACL 2025). Out of 100, tested in each language.

| Language | Knowledge (AfriMMLU) | Reasoning (AfriXNLI) | Maths (AfriMGSM) |
|---|---|---|---|
| English | 87.4 | 89.2 | 84.0 |
| Swahili | 77.4 | 71.5 | 78.8 |
| Hausa | 67.2 | 75.2 | 64.8 |
| Igbo | 67.2 | 68.2 | 57.6 |
| Yoruba | 61.2 | 64.5 | 62.0 |

- All four are well behind English, which is why MotherTongue always adds an English copy.
- These are quiz-style tasks, not explanations of setup errors, and newer models may do better. Treat them as a warning, not a prediction.

**Yoruba warning:** models often drop or misplace tone marks (diacritics), which can change a word's meaning ([study](https://arxiv.org/abs/2305.06530)). If a Yoruba explanation looks wrong, trust the English copy.

## Tests
`python tests/test_checks.py` runs 8 broken setups with no model and no network (8/8 pass on Linux).

## What it touches
- Reads: Python version, whether a virtual environment is on, the OpenMinion version, whether a key exists (never its value).
- Writes: the `.om` folder here (OpenMinion's own data), and `setup-report.md` only if you type `y`.
- To remove everything: delete this folder (or the Codespace).

## Status
- Demo mode tested on Linux, Python 3.13: it uses no AI model and made no network connections.
- **Real model run on 19 Dec 2026** in a GitHub Codespace (Groq, `openai/gpt-oss-120b`), in English and Yoruba. See FINDINGS.md.
- Windows: the setup commands fail without Python installed (see FINDINGS.md); use a Codespace.
- Written with AI help (Claude).
