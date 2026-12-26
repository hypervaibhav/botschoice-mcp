# LangGraph: a BotsChoice node before every page your agent opens

Between the model and the tool node sits a `botschoice` node. It checks each `open_page` call; on `reroute` or
`stop` it answers the call itself with where to go instead and sends the model back to think, so the wall is
never opened.

The check is one GET to `https://botschoice.com/api/preflight?store=<address>` (no key, no sign-in). Its `decision` is `go`, `care`, `reroute`, `stop` or `unknown`; on `reroute` the `fallback` names an open store for the same job, with its `url`. `SHIP_TO` (US or CA) asks for a fallback that ships there. BotsChoice only answers: nothing here, or in BotsChoice, buys, pays or signs up for anything.

```bash
pip install -r requirements.txt        # langgraph==1.3.6, langchain-openai==1.8.11, httpx
export OPENAI_API_KEY=...              # build() takes any LangChain chat model that supports tools
SHIP_TO=CA python agent.py "trail running shoes from hoka.com"
```

`open_page` is a placeholder: put your own browser or fetch tool in it. Tested on 26 Dec 2026 with langgraph 1.3.6, langchain-core 1.9.6, langchain-openai 1.8.11 on Python 3.13, against the live
site with a scripted stand-in model (no model was paid for). What the run did:

```text
open_page {"url": "https://www.hoka.com/en/us/trail"}
-> BotsChoice: Reroute: closed to agents from where we checked. The fallback is the nearest open place for the job. Open https://softmoc.com instead.
open_page {"url": "https://softmoc.com/collections/trail"}
-> (your browser tool opens https://softmoc.com/collections/trail here)
```
Example run for a buyer in Canada (`SHIP_TO=CA`). On a `stop` (zara.com that day) the call is refused with "Don't open it; tell the user."
