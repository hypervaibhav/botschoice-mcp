# Check before acting: an agent that asks BotsChoice first

Agents are good at picking *a* store or *an* API from what they remember. They are bad at knowing
whether they will actually get through: a bot wall, a sign-up wall, a key only a person can get, a checkout
that never loads for an automated browser. [BotsChoice](https://botschoice.com) answers that question from its
own checks and recorded agent runs, and dates every answer.

This folder is the smallest useful demo: before the agent picks an API to call or a store to buy from, it
asks BotsChoice's MCP server. Two ways to run it:

| File | Needs | What it does |
| - | - | - |
| `check.py` | nothing (no key, no sign-in, no LLM) | One MCP tool call, printed the way an agent reads it. |
| `agent.py` | an Anthropic API key | A Claude agent that gets BotsChoice's tools through the Messages API MCP connector and recommends where to go. |

Server: `https://botschoice.com/mcp` (Streamable HTTP, no key). Nothing here, and nothing in BotsChoice,
buys, pays or signs up for anything. It only answers.

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt        # mcp>=2.0, anthropic>=2.0

python check.py api   "send receipt emails from my app"
python check.py buy   "Brooks Ghost 18 men's size 10 shipped to Canada"
python check.py store softmoc.com
```

What came back on 20 Dec 2026 (trimmed; answers change as checks run):

```text
-> find_agent_ready_apis({"need": "send receipt emails from my app", "limit": 3})

Job read as: sending email

1. Postmark  (postmarkapp.com)
   verdict: Send your agent   docs: https://postmarkapp.com/developer
   about: Transactional email focused on delivery; it has published documentation tooling for AI assistants.
   our check: Every step we tested passes.  (checked: 2026-12-11)

2. Loops
   verdict: Send your agent ...
3. Resend
   verdict: Send your agent ...
```

```text
-> get_directions({"request": "Brooks Ghost 18 men's size 10 shipped to Canada", "limit": 3})

1. SoftMoc  https://softmoc.com/
   product: Brooks Ghost 18, men's size 10 - 179.99 CAD
   why: AI agents took "Brooks Ghost 18, men's size 10" to checkout here. Carries Brooks; based in Canada.
        In our model race on 11 Dec 2026, 9 of 9 AI agent runs reached checkout ...
   agents: Reached checkout in our recorded runs: Claude 3 of 3, GPT 3 of 3, Gemini 3 of 3, Grok too few tries to score.
   checked: 2026-12-11 by BotsChoice model race (AI agents each driving our own cloud browser, robots.txt obeyed, stopped before paying)
   proof: https://botschoice.com/store/softmoc-com#proof-run-3374

2. Running Room  https://runningroom.com/
   ...
   agents: Reached checkout in our recorded runs: Claude 3 of 3, GPT too few tries to score, Gemini 0 of 3, ...
```

The `proof` link opens the recorded run behind the verdict: every step, with screenshots.

### As a Claude agent

```bash
ant auth login            # or: export ANTHROPIC_API_KEY=...
python agent.py "My app must email a receipt after checkout. Which email API should my agent use?"
python agent.py "Order me Brooks Ghost 18 in men's 10, shipped to Canada."
```

`agent.py` has no MCP client code at all: the request lists BotsChoice under `mcp_servers` and Anthropic's API
connects to it for the agent (beta `mcp-client-2025-11-20`). The system prompt is the whole trick:

> Before you recommend a public API to call or a store to order from, check with BotsChoice's tools ...
> Never buy, pay or sign up for anything.

You will see lines like `[checks BotsChoice] get_directions({...})` before the answer. It defaults to
`claude-opus-5-5`; set `MODEL` to use another Claude model.

## Use it in your own agent

Any MCP client works. Add the server and let the model pick the tools from their descriptions:

```bash
claude mcp add --transport http botschoice https://botschoice.com/mcp       # Claude Code
```

Cursor, VS Code, LM Studio, Codex, Gemini CLI and the rest: https://botschoice.com/connect

| Tool | Ask it when |
| - | - |
| `find_agent_ready_apis` | the agent needs a public API for a job and can't wait for a person to sign up |
| `get_directions` | the agent is about to order something, or a store just blocked it |
| `verify_merchant_before_buy` | the agent is about to check out at a store, including one the user named |
| `report_visit` | after a visit: tell BotsChoice what happened (kept private unless you sign in) |

`check.py` names itself `botschoice-example-check` when it connects, so it shows up as one app in our daily
usage counts. As for any agent, the words of each question are kept privately to see what agents look for;
nothing names or tracks the person asking. Privacy: https://botschoice.com/privacy
