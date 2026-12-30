# Browser Use: check the store first, then lock the browser to where agents get through

Browser Use 1.0 drives the browser in Python, so the check happens before the agent starts: BotsChoice picks
the store (the one you asked for on `go` or `care`, its fallback on `reroute`, none on `stop`), and the
browser is started with `allowed_domains` set to that store, so a page on the wall is refused. A
`check_store` action lets the agent ask about any other store mid-run.

The check is one GET to `https://botschoice.com/api/preflight?store=<address>` (no key, no sign-in). Its `decision` is `go`, `care`, `reroute`, `stop` or `unknown`; on `reroute` the `fallback` names an open store for the same job, with its `url`. `SHIP_TO` (US or CA) asks for a fallback that ships there. BotsChoice only answers: nothing here, or in BotsChoice, buys, pays or signs up for anything.

```bash
pip install -r requirements.txt        # browser-use==1.0.12, httpx; uses your local Chrome or Chromium
export OPENAI_API_KEY=...              # or BU_LLM=<any Pydantic AI model string>
SHIP_TO=CA python agent.py hoka.com "trail running shoes"
```

Tested on 26 Dec 2026 with browser-use 1.0.12 (Pydantic AI 2.66) and Chromium on Python 3.13, against the live site with a scripted stand-in model (no model was paid for) and a local
headless Chromium:

```text
BotsChoice on hoka.com: Reroute: closed to agents from where we checked. The fallback is the nearest open place for the job.
-> open softmoc.com
BotsChoice on zara.com: Stop: closed to agents from where we checked, and we know no open place for this job yet.
-> do not open it
```

BotsChoice's answers above were checked again on 30 Dec 2026 with the same versions: both unchanged.

We checked the lock on 26 Dec: with the browser locked to softmoc.com, the agent's `goto_url("https://www.hoka.com/en/us/")` raised `PermissionError: blocked: www.hoka.com is not in allowed_domains`. Browser Use describes the lock as a guard for a well-behaved model, not a sandbox (its domains.py): page loads are refused, resources a page fetches are not.

The agent is told to stop before the cart and never sign in or pay. `Browser()` with no arguments is a Browser
Use Cloud browser in 1.0; this example asks for a local one (`Browser("chromium", ...)`).
