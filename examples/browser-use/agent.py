"""Browser Use agent that asks BotsChoice before it opens a store, and never tries a wall.
pip install "browser-use==1.0.12" httpx      SHIP_TO=CA python agent.py hoka.com "trail running shoes"
"""
import os, sys
from urllib.parse import urlparse
import httpx
from browser_use import Agent, Browser, Tools

ME = {"User-Agent": "my-agent/1.0"}  # put your project's name here; no key, no sign-in

def check(store: str, product: str = "") -> dict:
    """BotsChoice's answer for a store: decision go | care | reroute | stop | unknown, and a fallback."""
    r = httpx.get("https://botschoice.com/api/preflight", headers=ME, timeout=30,
                  params={"store": store, "job": product, "country": os.environ.get("SHIP_TO", ""),  # US or CA
                          "test": os.environ.get("BC_TEST", "")})
    return r.json()

def where_to_go(store: str, product: str) -> tuple[str | None, str]:
    a = check(store, product)
    if a.get("decision") in ("go", "care"):
        return store, a["words"]
    fallback = (a.get("fallback") or {}).get("url")      # reroute: an open store for the same job; stop: none
    return fallback and urlparse(fallback).hostname, a.get("words") or a.get("error", "")

tools = Tools()

@tools.action("Ask BotsChoice whether agents get through at a store before opening it")
def check_store(store: str) -> str:
    a = check(store)
    return f"{a.get('decision')}: {a.get('words')}"

def build(store: str, product: str, llm=None) -> Agent | None:
    target, why = where_to_go(store, product)
    print(f"BotsChoice on {store}: {why}\n-> {'open ' + target if target else 'do not open it'}")
    if not target:
        return None
    return Agent(f"On https://{target} find {product} and report the product page and price. "
                 "Stop before the cart; never sign in or pay. Call check_store before opening any other store.",
                 llm=llm or os.environ.get("BU_LLM", "openai:gpt-6-luna"), tools=tools,
                 browser=Browser("chromium", allowed_domains=[target, f"*.{target}"]))  # the wall is refused

if __name__ == "__main__":
    agent = build(sys.argv[1], sys.argv[2])
    if agent:
        print(agent.run_sync().final_result())
