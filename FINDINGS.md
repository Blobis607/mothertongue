# MotherTongue: findings for OpenMinion and Cortensor

OpenMinion 0.1.26. Written by a first-time builder with AI help (Claude). Each item says how it was seen.

## Building Blocks Tested

| Block | How MotherTongue uses it | Result |
|---|---|---|
| `Agent` with `instructions` | Explains setup checks in plain English or an African language | Works (see real run below) |
| `@tool(min_scope="READ_ONLY")` | `check_setup` returns the check results | Works |
| `@tool(dangerous=True)` + `approval_callback` | `save_report` writes a file only after `y` | Refusing approval stopped the write (stand-in model) |
| Config file + providers | `echo` for demo, `groq` and `openrouter` for real runs | `echo` and `groq` (real run); `openrouter` only with a stand-in server |
| `OPENMINION_HOME` / `OPENMINION_DATA_ROOT` | Keeps all OpenMinion data inside the project folder | Works: nothing written to the home folder |
| Not tested | Cortensor provider, Portal, Gemma4, memory, delegation, tasks | No Portal access |

## Real model run
**19 Dec 2026, GitHub Codespace, Groq, `openai/gpt-oss-120b`:** all four checks `[OK]`; the agent called `check_setup`, explained each result in plain English, then asked to run `save_report`; answering `y` saved `setup-report.md`.

Getting there cost an hour, and taught the most useful lesson of the build:
- **An unsupported setting was accepted silently.** Our hand-written config put the model at `agents.<id>.model`. That key is not supported by OpenMinion, so it was ignored without any warning, and every request went out as the Groq default `llama-3.3-70b-versatile`, which this account could not use (HTTP 404, "does not exist or you do not have access to it"). Four different models failed with the same message naming `llama-3.3-70b-versatile`.
- We first reported this as a routing bug ([openminion#1303](https://github.com/openminion/openminion/issues/1303)). A maintainer explained that the supported per-agent setting is `agents.<id>.provider_config_overrides.model`. We re-tested with a local stand-in server: the supported setting sends the chosen model. **So it was not a routing bug; it was our wrong key, accepted with no warning.** OpenMinion's own `setup` never writes `agents.<id>.model`, so the key was our guess. MotherTongue now uses the supported setting.
- **Yoruba run (same day, `--lang yo`):** the explanation came in Yoruba with underdots (ẹ, ọ, ṣ) but almost no tone marks, followed by the English copy. That matches the published warning that models drop Yoruba tone marks. Not yet rated by a fluent speaker.
- **Waiting for approval counts toward the turn timeout.** Nobody answered `y` within 120 seconds, and the run ended with `TurnTimeoutError` at the "Allow it?" prompt. MotherTongue now allows 600 seconds. A human-approval step probably should not use the same clock as the model.
- MotherTongue's own first error message said "check your key", which was wrong: the key was fine. It now also prints the provider's error, with keys hidden.

## A beginner's first hour (real, with screenshots)
1. **Windows: "Python was not found."** Running the README commands in VS Code on a Windows laptop failed at line one; `source` and `pip` were then "not recognised". Nothing told the user that Python was missing or how to install it.
2. **Codespaces fixed it,** but finding the button was hard: guides say "the green Code button", and in GitHub's dark theme it is grey.
3. **A one-letter typo** (`requirements.tx`) gave `Errno 2 No such file`. A beginner needs "did you mean requirements.txt?".
4. **Then everything passed:** 8/8 tests and all setup checks OK.
5. **A Codespace reopened after two days hung on "Setting up your codespace".** It was running; reloading the page fixed it.
6. **MotherTongue caught a real mistake:** in a fresh terminal it showed `[FIX] Running in a virtual environment`. Activating the environment turned it `[OK]`. Every new terminal starts with the environment off, which beginners don't expect.
7. **API key:** Groq showed the key once on its home page, not under "API Keys" where the guide said to name it.

## Rough edges in OpenMinion (seen while building)
0. **An unsupported agent key (`agents.<id>.model`) is accepted with no warning** (see Real model run above). A short docs example of the supported per-agent model setting would have saved us an hour.
0b. **Approval waits count toward `timeout_seconds`** (see Real model run above).
1. With no config file, `Agent().run()` stops with "config file not found" and no next step.
2. `openminion setup --provider echo` is rejected, so setup offers no offline option.
3. One "hello" created more than 15 database files.
4. One question caused several model requests, including internal ones (seen with a stand-in server).
5. After a refused approval the reply was only "Confirmation denied", so the explanation was lost. MotherTongue works around this by showing the explanation before asking.

## What We Learned
- **The first hour decides whether a beginner stays.** Every problem above happened before any AI ran. OpenMinion's first error ("config file not found") should say what to do next.
- **Offer a no-install path.** A Codespace (or devcontainer) template in the docs would have skipped the Windows Python problem entirely.
- **Language matters, and models are uneven.** Published IrokoBench scores put GPT-4o's Yoruba well behind its Swahili and English. MotherTongue always adds English and labels which languages a human has checked.
- **Check the schema before blaming the tool.** Our biggest "bug" was our own config key. A maintainer's reply and a re-test sorted it out within minutes.
- **Make the safe path the easy path.** `dangerous=True` plus approval was simple to use; the refusal message should keep the agent's answer.
