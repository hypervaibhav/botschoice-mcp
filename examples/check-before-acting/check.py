"""Ask BotsChoice before an agent acts. No API key, no LLM, no sign-in.

    python check.py api   "send receipt emails from my app"
    python check.py buy   "Brooks Ghost 18 men's size 10 shipped to Canada"
    python check.py store softmoc.com

Each command is one MCP tool call to https://botschoice.com/mcp and prints what an agent
would read before it picks an API or a store: ranked results, why, and when each was checked.
BotsChoice never buys, pays or signs up for anything; it only answers.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

SERVER = os.environ.get("BOTSCHOICE_MCP", "https://botschoice.com/mcp")


async def call(tool: str, args: dict) -> dict:
    """One tool call. BotsChoice returns its answer as structured JSON."""
    from mcp import Client  # pip install "mcp>=2.0"
    from mcp.types import Implementation

    ME = Implementation(name="botschoice-example-check", version="1.0.0")
    async with Client(SERVER, client_info=ME, read_timeout_seconds=60) as client:
        result = await client.call_tool(tool, args)
    data = result.structured_content or json.loads(result.content[0].text)
    if result.is_error:  # e.g. a store BotsChoice doesn't list yet: an answer, not a crash
        raise SystemExit(f"BotsChoice: {data.get('error') or data}")
    return data


def when(checked) -> str:
    if isinstance(checked, dict):
        return " ".join(str(v) for v in (checked.get("date"), checked.get("by") and f"by {checked['by']}") if v)
    return str(checked or "not checked yet")


def show_apis(answer: dict) -> None:
    print(f"Job read as: {answer.get('job_name') or answer.get('job') or 'unknown'}\n")
    for i, api in enumerate(answer.get("results") or [], 1):
        print(f"{i}. {api['name']}  ({api.get('domain')})")
        print(f"   verdict: {api.get('verdict_words')}   docs: {api.get('docs')}")
        print(f"   about: {api.get('why')}")
        print(f"   our check: {api.get('reason')}  (checked: {api.get('checked') or 'not yet'})\n")
    if not answer.get("results"):
        print(answer.get("note") or "No API fits that job.")


def show_stores(answer: dict) -> None:
    results = answer.get("results") or []
    for r in results:
        product = r.get("product") or {}
        print(f"{r.get('rank')}. {r.get('shop')}  {r.get('store_url') or r.get('url')}")
        if product.get("title"):
            price = f" - {product['price']} {product.get('currency') or ''}" if product.get("price") is not None else ""
            print(f"   product: {product['title']}{price}")
        print(f"   why: {r.get('reason')}")
        if r.get("agents_line"):
            print(f"   agents: {r['agents_line']}")
        print(f"   checked: {when(r.get('checked'))}")
        proof = (r.get("proof") or {}).get("url")
        if proof:
            print(f"   proof: {proof}")
        print()
    if answer.get("note"):
        print(f"Note: {answer['note']}")
    if not results:
        print("No store BotsChoice has checked fits this. An honest 'none' beats a guess.")


def show_store(answer: dict) -> None:
    print(f"{answer.get('shop')} ({answer.get('domain')})")
    print(f"   safe_to_transact: {answer.get('safe_to_transact')}   door: {answer.get('door_state')}")
    for why in answer.get("why_not_safe") or []:
        print(f"   why not: {why}")
    print(f"   checked: {answer.get('last_verified_at') or answer.get('last_indexed_at')} by {answer.get('verified_by')}")
    if answer.get("store_page"):
        print(f"   details: {answer['store_page']}")


COMMANDS = {
    "api": ("find_agent_ready_apis", lambda q: {"need": q, "limit": 3}, show_apis),
    "buy": ("get_directions", lambda q: {"request": q, "limit": 3}, show_stores),
    "store": ("verify_merchant_before_buy", lambda q: {"store_domain": q}, show_store),
}


def main() -> None:
    if len(sys.argv) < 3 or sys.argv[1] not in COMMANDS:
        raise SystemExit(__doc__)
    tool, args, show = COMMANDS[sys.argv[1]]
    query = " ".join(sys.argv[2:])
    print(f"-> {tool}({json.dumps(args(query))})\n")
    show(asyncio.run(call(tool, args(query))))


if __name__ == "__main__":
    main()
