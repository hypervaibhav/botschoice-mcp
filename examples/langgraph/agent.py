"""LangGraph: every page the model wants to open passes a BotsChoice check node first.
pip install "langgraph==1.3.6" "langchain-openai==1.8.11" httpx    SHIP_TO=CA python agent.py "trail running shoes from hoka.com"
"""
import os, sys
import httpx
from langchain_core.messages import ToolMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

ME = {"User-Agent": "my-agent/1.0"}  # put your project's name here; no key, no sign-in

def check(site: str) -> dict:
    """BotsChoice's answer: decision go | care | reroute | stop | unknown, words, and a fallback store."""
    return httpx.get("https://botschoice.com/api/preflight", headers=ME, timeout=30,
                     params={"store": site, "country": os.environ.get("SHIP_TO", ""),  # US or CA
                             "test": os.environ.get("BC_TEST", "")}).json()

@tool
def open_page(url: str) -> str:
    """Open a web page and return what it shows. Never sign in, add to cart or pay."""
    return f"(your browser tool opens {url} here)"  # plug in your own browser or fetch tool

def build(model):
    llm = model.bind_tools([open_page])
    def think(state): return {"messages": [llm.invoke(state["messages"])]}
    def botschoice(state):  # runs before every open_page call
        refused = []
        for call in state["messages"][-1].tool_calls:
            a = check(call["args"]["url"])  # a full address is fine
            if a.get("decision") in ("reroute", "stop"):
                fb = (a.get("fallback") or {}).get("url")
                tip = f" Open {fb} instead." if fb else " Don't open it; tell the user."
                refused.append(ToolMessage(f"BotsChoice: {a['words']}{tip}", tool_call_id=call["id"]))
        if refused:  # every call needs an answer: the others weren't opened either
            done = {m.tool_call_id for m in refused}
            refused += [ToolMessage("Not opened: call again.", tool_call_id=c["id"])
                        for c in state["messages"][-1].tool_calls if c["id"] not in done]
        return {"messages": refused}
    g = StateGraph(MessagesState)
    g.add_node("think", think); g.add_node("botschoice", botschoice); g.add_node("open", ToolNode([open_page]))
    g.add_edge(START, "think")
    g.add_conditional_edges("think", lambda s: "botschoice" if s["messages"][-1].tool_calls else END)
    g.add_conditional_edges("botschoice", lambda s: "think" if isinstance(s["messages"][-1], ToolMessage) else "open")
    g.add_edge("open", "think")
    return g.compile()

if __name__ == "__main__":
    from langchain_openai import ChatOpenAI
    out = build(ChatOpenAI(model=os.environ.get("MODEL", "gpt-6-luna"))).invoke({"messages": [("user", sys.argv[1])]})
    print(out["messages"][-1].content)
