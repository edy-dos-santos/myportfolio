#!/usr/bin/env python3
"""Sanity-check an n8n workflow JSON file before handing it to the user.

Usage: python validate_workflow.py workflow.json [more.json ...]
Exit code 0 = no errors (warnings may still be printed), 1 = errors found.

Checks:
  - top-level shape (nodes list, connections object)
  - every node has name/type/position, names are unique
  - every connection source and target refers to an existing node
  - at least one trigger node exists
  - AI Agent / chain root nodes have a language model attached
  - vector stores have embeddings, sub-nodes are connected to something
  - no obvious hard-coded secrets in parameters
"""
import json
import re
import sys

AI_CONN_TYPES = {
    "ai_languageModel", "ai_memory", "ai_tool", "ai_embedding", "ai_document",
    "ai_textSplitter", "ai_vectorStore", "ai_outputParser", "ai_retriever",
}
NEEDS_MODEL = ("langchain.agent", "langchain.chainLlm", "langchain.chainRetrievalQa",
               "langchain.chainSummarization", "langchain.informationExtractor",
               "langchain.textClassifier", "langchain.sentimentAnalysis")
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),        # OpenAI / Anthropic style
    re.compile(r"xox[bpa]-[A-Za-z0-9-]{10,}"),   # Slack tokens
    re.compile(r"AIza[0-9A-Za-z_-]{30,}"),       # Google API keys
    re.compile(r"Bearer\s+[A-Za-z0-9._-]{20,}"),
]


def is_trigger(node_type: str) -> bool:
    t = node_type.lower()
    return t.endswith("trigger") or t.endswith(".webhook") or "trigger" in t.split(".")[-1]


def validate(wf):
    errors, warnings = [], []
    nodes = wf.get("nodes")
    conns = wf.get("connections")
    if not isinstance(nodes, list) or not nodes:
        return ["'nodes' must be a non-empty list"], warnings
    if not isinstance(conns, dict):
        errors.append("'connections' must be an object keyed by node name")
        conns = {}

    by_name = {}
    for i, n in enumerate(nodes):
        for key in ("name", "type", "position"):
            if key not in n:
                errors.append(f"node #{i} missing '{key}'")
        name = n.get("name")
        if name in by_name:
            errors.append(f"duplicate node name: {name!r} (connections are keyed by name)")
        by_name[name] = n
        if "typeVersion" not in n:
            warnings.append(f"node {name!r} has no typeVersion; n8n will assume 1")
        blob = json.dumps(n.get("parameters", {}))
        for pat in SECRET_PATTERNS:
            if pat.search(blob):
                errors.append(f"node {name!r} parameters look like they contain a secret; use a credential")
                break

    incoming = {name: set() for name in by_name}   # target -> set of conn types
    outgoing = {name: set() for name in by_name}
    for src, outputs in conns.items():
        if src not in by_name:
            errors.append(f"connection source {src!r} is not a node name")
            continue
        for ctype, branches in outputs.items():
            if not isinstance(branches, list):
                errors.append(f"connections[{src!r}][{ctype!r}] must be a list of outputs")
                continue
            for branch in branches:
                for tgt in branch or []:
                    tname = tgt.get("node")
                    if tname not in by_name:
                        errors.append(f"{src!r} -> {tname!r}: target node does not exist")
                        continue
                    if tgt.get("type", ctype) != ctype:
                        warnings.append(f"{src!r} -> {tname!r}: type {tgt.get('type')!r} differs from key {ctype!r}")
                    incoming[tname].add(ctype)
                    outgoing[src].add(ctype)

    triggers = [n for n in nodes if is_trigger(n.get("type", ""))]
    if not triggers:
        errors.append("no trigger node found (add Manual, Schedule, Webhook, Chat, app trigger, ...)")

    for name, n in by_name.items():
        t = n.get("type", "")
        if any(t.endswith(s) for s in NEEDS_MODEL) and "ai_languageModel" not in incoming[name]:
            errors.append(f"{name!r} ({t}) has no chat model connected via ai_languageModel")
        if ".vectorStore" in t and "ai_embedding" not in incoming[name]:
            errors.append(f"vector store {name!r} has no embeddings connected via ai_embedding")
        if outgoing[name] & AI_CONN_TYPES == set() and any(
                k in t for k in (".lmChat", ".embeddings", ".memory", ".tool", ".textSplitter",
                                 ".documentDefaultDataLoader", ".outputParser")):
            warnings.append(f"sub-node {name!r} is not connected to any root node")
        if not is_trigger(t) and not incoming[name] and not outgoing[name]:
            warnings.append(f"node {name!r} is not connected to anything")

    return errors, warnings


def main(paths):
    failed = False
    for p in paths:
        try:
            with open(p, encoding="utf-8") as f:
                wf = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(f"[{p}] ERROR: cannot parse JSON: {e}")
            failed = True
            continue
        errors, warnings = validate(wf)
        for w in warnings:
            print(f"[{p}] warning: {w}")
        for e in errors:
            print(f"[{p}] ERROR: {e}")
        if errors:
            failed = True
        else:
            print(f"[{p}] OK: {len(wf['nodes'])} nodes, valid structure")
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
