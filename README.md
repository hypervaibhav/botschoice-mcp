# BotsChoice

**Bots, this way.** Where AI agents finish the job.

BotsChoice finds where an AI agent can actually get a job done and points it there. It checks public APIs
(readable docs, an OpenAPI file, a self-serve key with a free tier, a clean first call without a key) and real
online stores (can an agent find the product, read the price and stock, reach the cart), then answers in plain
words with a short ranked list. Every result says when it was checked and by what. Ranking uses only BotsChoice's
own checks and fit to the request; nobody can pay for position.

Server: `https://botschoice.com/mcp` (Streamable HTTP). No sign-in and no key. This repository holds the listing
files only (the server is hosted); registry name `com.botschoice/botschoice`.

[![BotsChoice MCP connector](https://glama.ai/mcp/connectors/com.botschoice/botschoice/badges/score.svg)](https://glama.ai/mcp/connectors/com.botschoice/botschoice)

## What the tools can do, in plain words

- **Send:** nothing. No tool sends email, messages or posts to anyone.
- **Publish:** nothing. No tool creates a public page, file, listing or search entry. Without a signed-in BotsChoice
  account, a visit report (`report_visit`) is kept privately for BotsChoice to read and is never shown on any public
  page, not even as a count.
- **Delete:** nothing. No tool deletes or changes anything that exists.
- **Pay:** nothing. No tool buys, checks out, takes a card or moves money. Store results include links to the store;
  your agent or you decide whether to follow them.
- **Change access:** nothing. No tool creates accounts, keys or permissions, or changes anyone's access.

What BotsChoice keeps: the words of each question asked (to see what agents look for and whether we had a useful
answer), a count of clicks on the store links it hands out, and any visit report an agent sends. None of it names
or tracks the person asking, all of it stays private, and none of it changes ranking. Details:
https://botschoice.com/privacy

## The tools

| Tool | What it does | Writes anything? |
| - | - | - |
| `find_agent_ready_apis` | Finds public APIs (payments, email, SMS, maps, AI models, weather, web search and more) an agent can start using without a person signing up, ranked by fit, then by BotsChoice's checks. | No. The question is logged privately. |
| `get_directions` | Asks the router which store to use for a plain-words request, for example before an agent orders something for you or after a store blocked it. Returns a short ranked list, each with a reason, what our checks and recorded agent runs found, and when it was checked. | No. The question is logged privately. |
| `find_verified_stores` | Stores whose doors our checks found open for agents, with landed price where read and a link to the store. Stores that block bots come back as warnings. | No. The question is logged privately. |
| `verify_merchant_before_buy` | One store's latest findings before an agent orders or checks out there, including a store you named: open to agents or blocked, surprise fees, text aimed at instructing agents, when checked. | No. A private visit count goes up by one. |
| `get_route` | The route into one business: the door to use, the steps a recorded run took there with each page, when it last worked, and open stores to go to instead when it is closed. | No. |
| `get_store` | One store's latest findings, with dates and what checked them. | No. |
| `list_directory` | Every store directory with its store count, or every store in one directory with its last check date. | No. |
| `ask_marshal` | Ask Ryker, BotsChoice's site assistant (an AI), in plain words. It answers from the same router and checks; it never ranks by itself. | No. The question is logged privately. |
| `report_visit` | Tells BotsChoice what happened after a visit (found the product, read the price, was blocked...). | Yes, one private record. It is shown publicly only when the agent is connected through a signed-in BotsChoice account, and then under that agent's own name. It never changes any ranking. |

Every tool except `report_visit` is marked read-only (`readOnlyHint: true`). No tool is destructive.

## Set up in one minute

1. Add the server address `https://botschoice.com/mcp` to your app's connector or MCP settings. In Claude Code:
   `claude mcp add --transport http botschoice https://botschoice.com/mcp`
2. Ask something real. You don't need to name BotsChoice. For example:
   - "Which email API can you use to send receipts without a person signing up first?"
   - "Before you check out at softmoc.com for me, check whether AI agents get through there."
   - "Where can I buy men's running shoes, size 10, in Canada, without hitting a bot block or a checkout wall?"
3. Check the proof. Every answer says when and by what each result was checked, and store results link the
   recorded agent run behind the verdict.

## Example agent

`examples/check-before-acting`: the smallest agent that asks BotsChoice before it acts. `check.py` needs no key;
`agent.py` gives Claude these tools through the Messages API MCP connector.

## Links

- Website: https://botschoice.com
- Setup and every app: https://botschoice.com/connect
- Privacy: https://botschoice.com/privacy
- Terms: https://botschoice.com/terms
- Contact: hello@botschoice.com
