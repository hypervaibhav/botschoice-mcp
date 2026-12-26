"""OpenAI Agents SDK: a guardrail asks BotsChoice before any page on a store is opened.
pip install "openai-agents==0.30.0" httpx      SHIP_TO=CA python agent.py "trail running shoes from hoka.com"
"""
import json, os, sys
import httpx
from agents import (Agent, Runner, ToolGuardrailFunctionOutput, function_tool, tool_input_guardrail)

ME = {"User-Agent": "my-agent/1.0"}  # put your project's name here; no key, no sign-in

def check(site: str) -> dict:
    """BotsChoice's answer: decision go | care | reroute | stop | unknown, words, and a fallback store."""
    return httpx.get("https://botschoice.com/api/preflight", headers=ME, timeout=30,
                     params={"store": site, "country": os.environ.get("SHIP_TO", ""),  # US or CA
                             "test": os.environ.get("BC_TEST", "")}).json()

@tool_input_guardrail
def ask_botschoice_first(data) -> ToolGuardrailFunctionOutput:
    a = check(json.loads(data.context.tool_arguments)["url"])  # a full address is fine
    if a.get("decision") in ("reroute", "stop"):
        fb = (a.get("fallback") or {}).get("url")
        tip = f" Open {fb} instead." if fb else " Don't open it; tell the user."
        return ToolGuardrailFunctionOutput.reject_content(f"BotsChoice: {a['words']}{tip}")
    return ToolGuardrailFunctionOutput.allow(a.get("words"))

@function_tool(tool_input_guardrails=[ask_botschoice_first])
def open_page(url: str) -> str:
    """Open a web page and return what it shows."""
    return f"(your browser tool opens {url} here)"  # plug in your own browser or fetch tool

agent = Agent(name="shopper", tools=[open_page], model=os.environ.get("MODEL", "gpt-6-luna"),
              instructions="Find the product on a store's website and report the product page. "
                           "If a tool call is refused, follow its advice. Never sign in, add to cart or pay.")

if __name__ == "__main__":
    print(Runner.run_sync(agent, sys.argv[1]).final_output)
