"""A tiny Claude agent that asks BotsChoice before it picks an API or a store.

    export ANTHROPIC_API_KEY=...        # or: ant auth login
    python agent.py "My app must email a receipt after checkout. Which email API should my agent use?"
    python agent.py "Order me Brooks Ghost 18 running shoes, men's size 10, shipped to Canada."

Claude gets BotsChoice's tools through the Messages API MCP connector: Anthropic connects to
https://botschoice.com/mcp on the agent's behalf, so there is no MCP client code here at all.
The agent only recommends. Nothing here, and nothing in BotsChoice, buys, pays or signs up.
"""
from __future__ import annotations

import os
import sys

import anthropic

MODEL = os.environ.get("MODEL", "claude-opus-5-5")
SERVER = os.environ.get("BOTSCHOICE_MCP", "https://botschoice.com/mcp")

SYSTEM = """You help a person get a job done online. Before you recommend a public API to call or a
store to order from, check with BotsChoice's tools: they say where AI agents were actually seen to get
through, and when that was checked. Prefer results BotsChoice checked; say plainly when it has none
that fit. Never buy, pay or sign up for anything: end with a short recommendation, the date each pick
was checked, and the link the person should open."""


def run(task: str) -> None:
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": task}]
    for _ in range(6):  # a paused server-side turn is continued by sending it back
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM,
            betas=["mcp-client-2025-11-20", "server-side-fallback-2026-07-01"],
            fallbacks="default",
            mcp_servers=[{"type": "url", "url": SERVER, "name": "botschoice"}],
            tools=[{"type": "mcp_toolset", "mcp_server_name": "botschoice"}],
            messages=messages,
        )
        for block in response.content:
            if block.type == "mcp_tool_use":
                print(f"[checks BotsChoice] {block.name}({block.input})")
            elif block.type == "text":
                print(block.text)
        if response.stop_reason == "refusal":
            print("(The model declined this request.)")
            return
        if response.stop_reason != "pause_turn":
            return
        messages.append({"role": "assistant", "content": response.content})


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    run(" ".join(sys.argv[1:]))
