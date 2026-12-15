# Building Blocks Tested: first-day findings
OpenMinion 0.1.26, Python 3.13, Linux. Re-check each on your own run before submitting.

**Used:** Agent, @tool (READ_ONLY and dangerous), approval_callback, config file, echo and OpenRouter providers.

**Worked**
- The dangerous tool did not run when approval was refused.
- OPENMINION_HOME and OPENMINION_DATA_ROOT kept all data inside the project folder.
- `setup` saved the key's variable name in the config, not the key.

**Rough edges**
1. With no config file, `Agent().run()` stops with "config file not found" and no next step.
2. `openminion setup --provider echo` is rejected, so there is no offline option through setup.
3. One "hello" created more than 15 database files.
4. One question caused several model requests, including internal ones (seen with the stand-in server).
5. After a refused approval the reply was only "Confirmation denied", so the answer was lost.
