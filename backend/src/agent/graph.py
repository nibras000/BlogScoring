# src/agent/graph.py
from langgraph.graph import StateGraph, END
from typing import Dict, Any
from ..services.scoring import readability_component
from ..agent.memory import get_corpus_keywords
from ..services.llm import chat

# State: {"draft": str, "cursor": str, "user_profile": dict, "advice": list}
def node_analyze(state: Dict[str, Any]) -> Dict[str, Any]:
    draft = state["draft"]
    # quick quality check
    read = readability_component(draft)
    state["quality"] = read
    return state

def node_suggest(state: Dict[str, Any]) -> Dict[str, Any]:
    corpus = get_corpus_keywords()[:20]
    sys = "Suggest short inline keyword phrases and note weak sections if any."
    usr = f"Draft: {state['draft'][-1200:]}\nCorpus: {corpus}\nCursor:{state.get('cursor','')[-200:]}"
    out = chat([{"role":"system","content":sys},{"role":"user","content":usr}])
    state["advice"] = out["content"].split("\n")
    state["usage"] = out.get("usage", {})
    return state

def build_graph():
    g = StateGraph(dict)
    g.add_node("analyze", node_analyze)
    g.add_node("suggest", node_suggest)
    g.set_entry_point("analyze")
    g.add_edge("analyze","suggest")
    g.add_edge("suggest", END)
    return g.compile()
