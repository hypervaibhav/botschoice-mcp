# Examples

Small, runnable programs that use BotsChoice's public MCP server (`https://botschoice.com/mcp`) or the same answers over HTTP (`https://botschoice.com/api/preflight`). No key, no sign-in.

| Example | What it shows |
| - | - |
| [openai-agents](openai-agents/) | OpenAI Agents SDK: a tool guardrail asks BotsChoice before a page opens; on reroute or stop the model is sent elsewhere. |
| [langgraph](langgraph/) | LangGraph: a BotsChoice node between the model and the tools. |
| [browser-use](browser-use/) | Browser Use: BotsChoice picks the store, then the browser is locked to it. |
| [check-before-acting](check-before-acting/) | An agent that asks BotsChoice before it picks an API to call or a store to buy from. Runs with no key at all (`check.py`), or as a Claude agent (`agent.py`). |

Each example is self-contained: copy its folder anywhere and follow its README.

## Telling us who you are (optional)

Each example sends `User-Agent: my-agent/1.0`. Change it to your own project's name and your calls will show up under that name in our daily counts. We keep no address. If you'd like, write to hello@botschoice.com and tell us what your agent does. Any store or API page has "Email me when this changes" for the ones you rely on. Nothing changes if you don't.
