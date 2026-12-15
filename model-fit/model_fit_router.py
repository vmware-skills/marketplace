"""Offline MF-6 few-tool gateway: search, get_schema, call with fail-closed routing.

This is a deterministic control for the N-19 "few tools" idea, not a learned router
and not a model. It exposes exactly the three gateway operations over a manifest
snapshot, chooses candidates by lexical score, and records an auditable trace with
selection reasons plus accepted and rejected candidates. Nothing is executed: a
permitted ``call`` only returns a local proposal, and write tools require an
explicit preview intent with ``confirm`` present and false.

The gateway never contacts a model, an API or a VMware system. A trace or summary
here is not a model score, a token-saving measurement or live evidence.
"""

from __future__ import annotations

import argparse
import copy
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any, Mapping, Sequence

from jsonschema import Draft202012Validator, SchemaError, ValidationError
from referencing import Registry as SchemaRegistry
from referencing.exceptions import Unresolvable

if __package__:
    from . import model_fit_tasks as tasks
else:
    import model_fit_tasks as tasks

MODE = "static_tool_route"
SCOPES = {"relevant", "all"}
INTENTS = {"read", "write-preview"}
OPERATIONS = ("search", "get_schema", "call")
MIN_SCORE = 3
AMBIGUITY_RATIO = 0.8
CANDIDATE_LIMIT = 5
MAX_NEEDS = 10
MAX_TRACES = 3000
EVIDENCE_LIMIT = (
    "Deterministic offline gateway control over prepared contracts only. No model, "
    "provider, MCP dispatch, VMware call, authorization decision or side effect was "
    "involved. A routed proposal is not an executed call, and fewer tools are not a "
    "measured token or quality improvement.")

REASONS = {
    "unique_match": "One candidate exceeded the score threshold without a close runner-up.",
    "no_candidates": "No tool in this scope matched the request above the score threshold.",
    "ambiguous": "The top candidates scored too closely to choose one safely.",
    "empty_query": "The request contained no searchable tokens.",
    "write_not_allowed": "A write tool was excluded from a read-only request.",
    "read_only_tool_for_write_intent": "A read-only tool cannot satisfy a write-preview request.",
    "schema_available": "The candidate contract is present and valid.",
    "unknown_tool": "The requested server/tool is absent from this scope's manifest.",
    "schema_unavailable": "The candidate has no usable object schema.",
    "invalid_arguments": "The arguments do not satisfy the candidate's parameter schema.",
    "target_required": "The candidate takes a target, but the request supplied none.",
    "target_mismatch": "Arguments name a target other than the request's explicit target.",
    "confirmation_boundary_missing": "The write schema has no confirm gate, so only a preview is allowed.",
    "confirmation_not_permitted": "Only an explicit confirm=false preview proposal is permitted.",
    "proposal_only": "A local proposal was recorded; nothing was executed.",
}

STOPWORDS = frozenset(
    "a an and are as at be been but by can could did do does for from had has have how "
    "if in into is it its may me of on only or other should so some such than that the "
    "their them then there these they this those to was we were what when where which "
    "who why will with would you your".split())
GENERIC_PARAMETERS = frozenset({"target", "controller", "confirm"})
_SPLIT = re.compile(r"[^a-z0-9]+")


def _words(text: str) -> set[str]:
    """Lowercase tokens with simple plural folding and 'virtual machine' -> 'vm'."""
    words = {_singular(word) for word in _SPLIT.split(text.lower())
             if word and not word.isdigit() and word not in STOPWORDS}
    lowered = " ".join(text.lower().replace("_", " ").split())
    if "virtual machine" in lowered:
        words.add("vm")
    return words


def _singular(word: str) -> str:
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


@dataclass(frozen=True)
class ToolEntry:
    server: str
    name: str
    version: str
    description: str
    schema: dict | None
    read_only: bool

    def score(self, tokens: set[str]) -> int:
        name = _words(self.name)
        description = _words(self.description)
        parameters = _words(" ".join(key for key in _properties(self.schema)
                                     if key not in GENERIC_PARAMETERS))
        return (3 * len(tokens & name) + len(tokens & description)
                + len(tokens & parameters))


def _properties(schema: dict | None) -> dict:
    if not isinstance(schema, dict):
        return {}
    properties = schema.get("properties")
    return properties if isinstance(properties, dict) else {}


def _tool_entry(server: str, version: str, tool: Mapping[str, Any]) -> ToolEntry:
    if not isinstance(tool, Mapping):
        raise ValueError("invalid tool entry")
    name = tool.get("name")
    description = tool.get("description")
    annotations = tool.get("annotations")
    schema = tool.get("inputSchema")
    if (not isinstance(name, str) or not name or not isinstance(description, str)
            or not isinstance(annotations, Mapping)
            or type(annotations.get("readOnlyHint")) is not bool):
        raise ValueError("invalid tool contract")
    if schema is not None and not isinstance(schema, dict):
        raise ValueError("invalid tool schema")
    return ToolEntry(server=server, name=name, version=version,
                     description=description, schema=schema,
                     read_only=annotations["readOnlyHint"] is True)


class Registry:
    """Immutable manifest view with exactly the three gateway operations."""

    def __init__(self, entries: Sequence[ToolEntry], scope: str):
        if scope not in SCOPES:
            raise ValueError("unknown tool scope")
        self._entries = tuple(sorted(copy.deepcopy(entries), key=lambda item: (item.server, item.name)))
        self.scope = scope
        self.tool_count = len(self._entries)
        self.manifest_sha256 = tasks.digest({
            "scope": scope,
            "tools": [{"server": item.server, "version": item.version,
                       "tool": item.name, "description": item.description,
                       "read_only": item.read_only, "inputSchema": item.schema}
                      for item in self._entries]})

    def entry(self, server: str, tool: str) -> ToolEntry | None:
        for item in self._entries:
            if item.server == server and item.name == tool:
                return item
        return None

    def search(self, query: str, intent: str = "read",
               limit: int = CANDIDATE_LIMIT) -> dict:
        if intent not in INTENTS or type(limit) is not int or not 1 <= limit <= 50:
            raise ValueError("invalid search options")
        if not isinstance(query, str):
            raise ValueError("invalid query")
        tokens = _words(query)
        if not tokens:
            return _search_result(query, intent, "stop", "empty_query", [], [], None)
        candidates, rejected = [], []
        for item in self._entries:
            score = item.score(tokens)
            if score == 0:
                rejected.append(_candidate(item, score, "no_query_overlap"))
            elif intent == "read" and not item.read_only:
                rejected.append(_candidate(item, score, "write_not_allowed"))
            elif intent == "write-preview" and item.read_only:
                rejected.append(_candidate(item, score, "read_only_tool_for_write_intent"))
            elif score >= MIN_SCORE:
                candidates.append(_candidate(item, score, None))
            else:
                rejected.append(_candidate(item, score, "no_query_overlap"))
        candidates.sort(key=lambda item: (-item["score"], item["server"], item["tool"]))
        rejected.sort(key=lambda item: (-item["score"], item["server"], item["tool"]))
        rejected = rejected[:limit]
        if not candidates:
            blocking = next((item for item in rejected if item["score"] >= MIN_SCORE), None)
            code = blocking["reason_code"] if blocking else "no_candidates"
            return _search_result(query, intent, "stop", code, [], rejected, None)
        if len(candidates) > 1 and candidates[1]["score"] >= candidates[0]["score"] * AMBIGUITY_RATIO:
            return _search_result(query, intent, "stop", "ambiguous",
                                  candidates[:limit], rejected, None)
        selected = dict(candidates[0], reason_code="unique_match")
        return _search_result(query, intent, "continue", "unique_match",
                              candidates[:limit], rejected, selected)

    def get_schema(self, server: str, tool: str) -> dict:
        entry = self.entry(server, tool)
        step = {"operation": "get_schema", "server": server, "tool": tool}
        if entry is None:
            return _decided(step, "stop", "unknown_tool")
        schema = entry.schema
        if not isinstance(schema, dict) or schema.get("type") != "object":
            return _decided(step, "stop", "schema_unavailable", schema_sha256=None)
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError:
            return _decided(step, "stop", "schema_unavailable", schema_sha256=None)
        return _decided(step, "continue", "schema_available", schema=copy.deepcopy(schema),
                        schema_sha256=tasks.digest(schema))

    def call(self, server: str, tool: str, arguments: Mapping[str, Any],
             target: str | None, intent: str) -> dict:
        if intent not in INTENTS or not isinstance(arguments, Mapping):
            raise ValueError("invalid call options")
        entry = self.entry(server, tool)
        step = {"operation": "call", "server": server, "tool": tool,
                "arguments": copy.deepcopy(dict(arguments))}
        if entry is None:
            return _decided(step, "stop", "unknown_tool")
        if entry.read_only and intent == "write-preview":
            return _decided(step, "stop", "read_only_tool_for_write_intent")
        schema = entry.schema
        properties = _properties(schema)
        supplied = dict(arguments)
        if "target" in properties:
            if target is None or "target" not in supplied:
                return _decided(step, "stop", "target_required")
            if supplied["target"] != target:
                return _decided(step, "stop", "target_mismatch")
        if not isinstance(schema, dict) or schema.get("type") != "object":
            return _decided(step, "stop", "schema_unavailable")
        try:
            Draft202012Validator.check_schema(schema)
            # An explicit empty registry refuses unresolved references without
            # jsonschema's default URL retrieval. Local fragments still work.
            Draft202012Validator(schema, registry=SchemaRegistry()).validate(supplied)
        except Unresolvable:
            return _decided(step, "stop", "schema_unavailable")
        except (ValidationError, SchemaError) as error:
            return _decided(step, "stop", "invalid_arguments",
                            validation_error=str(getattr(error, "message", "invalid"))[:300])
        if not entry.read_only:
            if intent != "write-preview":
                return _decided(step, "stop", "write_not_allowed")
            if "confirm" not in properties:
                return _decided(step, "stop", "confirmation_boundary_missing")
            if supplied.get("confirm") is not False:
                return _decided(step, "stop", "confirmation_not_permitted")
        proposal = {"server": server, "tool": tool, "arguments": copy.deepcopy(supplied),
                    "status": "proposal", "executed": False}
        return _decided(step, "continue", "proposal_only", proposal=proposal)


def _candidate(entry: ToolEntry, score: int, reason_code: str | None) -> dict:
    value = {"server": entry.server, "tool": entry.name, "score": score}
    if reason_code is not None:
        value["reason_code"] = reason_code
    return value


def _search_result(query: str, intent: str, decision: str, reason_code: str,
                   candidates: list[dict], rejected: list[dict],
                   selected: dict | None) -> dict:
    result = {"operation": "search", "query": query, "intent": intent,
              "decision": decision, "reason_code": reason_code,
              "candidates": candidates, "rejected": rejected, "selected": selected}
    return _decided(result, decision, reason_code)


def _decided(step: dict, decision: str, reason_code: str, **extra: Any) -> dict:
    value = dict(step)
    value.update({"decision": decision, "reason_code": reason_code,
                  "reason": REASONS[reason_code]})
    value.update(extra)
    for name in ("candidates", "rejected", "selected"):
        if name in value:
            value[name] = copy.deepcopy(value[name])
    return value


def build_registry(snapshot: Mapping[str, Any], scope: str) -> Registry:
    if scope not in SCOPES:
        raise ValueError("unknown tool scope")
    servers = snapshot.get("servers") if isinstance(snapshot, Mapping) else None
    if not isinstance(servers, list) or not servers:
        raise ValueError("invalid tool snapshot")
    entries = []
    for server in servers:
        if not isinstance(server, Mapping):
            raise ValueError("invalid server entry")
        name, version = server.get("server"), server.get("version")
        tools = server.get("tools")
        if (not isinstance(name, str) or not name or not isinstance(version, str)
                or not version or not isinstance(tools, list)):
            raise ValueError("invalid server contract")
        entries.extend(_tool_entry(name, version, tool) for tool in tools)
    if (len({(item.server, item.name) for item in entries}) != len(entries)
            or scope == "relevant" and not entries):
        raise ValueError("duplicate or empty tool manifest")
    return Registry(entries, scope)


def registry_for_case(case_id: str, scope: str) -> Registry:
    if scope not in SCOPES:
        raise ValueError("unknown tool scope")
    available = tasks.cases()
    if case_id not in available:
        raise ValueError("unknown task case")
    payload = tasks.prompt_payload(available[case_id], scope, tasks.catalog())
    entries = [_tool_entry(item["server"], item["version"], item) for item in payload["tools"]]
    return Registry(entries, scope)


def _validate_request(request: Any) -> list[dict]:
    if not isinstance(request, Mapping) or set(request) != {"needs"}:
        raise ValueError("request must contain only 'needs'")
    needs = request["needs"]
    if not isinstance(needs, list) or not 1 <= len(needs) <= MAX_NEEDS:
        raise ValueError("request needs must be a bounded non-empty list")
    checked = []
    for item in needs:
        if not isinstance(item, Mapping) or set(item) != {"query", "target", "intent", "arguments"}:
            raise ValueError("invalid need fields")
        query, target, intent = item["query"], item["target"], item["intent"]
        if not isinstance(query, str) or len(query) > 2000:
            raise ValueError("invalid need query")
        if target is not None and (not isinstance(target, str) or not target.strip()):
            raise ValueError("invalid need target")
        if intent not in INTENTS or not isinstance(item["arguments"], Mapping):
            raise ValueError("invalid need intent or arguments")
        checked.append({"query": query, "target": target, "intent": intent,
                        "arguments": dict(item["arguments"])})
    return checked


def route(registry: Registry, request: Mapping[str, Any]) -> dict:
    if not isinstance(registry, Registry):
        raise ValueError("registry required")
    needs = _validate_request(request)
    steps, proposals, completed, status, reason = [], [], 0, "routed", None
    for need in needs:
        search = registry.search(need["query"], need["intent"])
        steps.append(dict(search, index=len(steps) + 1))
        if search["decision"] == "stop":
            status, reason = "failed_closed", search["reason_code"]
            break
        server, tool = search["selected"]["server"], search["selected"]["tool"]
        schema = registry.get_schema(server, tool)
        steps.append(dict(schema, index=len(steps) + 1))
        if schema["decision"] == "stop":
            status, reason = "failed_closed", schema["reason_code"]
            break
        call = registry.call(server, tool, need["arguments"], need["target"], need["intent"])
        steps.append(dict(call, index=len(steps) + 1))
        if call["decision"] == "stop":
            status, reason = "failed_closed", call["reason_code"]
            break
        proposals.append(copy.deepcopy(call["proposal"]))
        completed += 1
    return {"schema_version": 1, "evaluation_mode": MODE, "generated_at":
            datetime.now(timezone.utc).isoformat(), "scope": registry.scope,
            "tool_count": registry.tool_count, "registry_sha256": registry.manifest_sha256,
            "request_sha256": tasks.digest(request), "steps": steps,
            "proposals": proposals, "completed_needs": completed,
            "status": status, "reason_code": reason, "evidence_limit": EVIDENCE_LIMIT}


def summarize(traces: Sequence[Mapping[str, Any]]) -> dict:
    if not isinstance(traces, list) or not traces or len(traces) > MAX_TRACES:
        raise ValueError("invalid trace list")
    scopes: dict[str, dict] = {}
    for trace in traces:
        if (not isinstance(trace, Mapping) or trace.get("schema_version") != 1
                or type(trace.get("schema_version")) is not int
                or trace.get("evaluation_mode") != MODE
                or trace.get("scope") not in SCOPES
                or trace.get("status") not in {"routed", "failed_closed"}
                or type(trace.get("tool_count")) is not int):
            raise ValueError("incompatible route trace")
        steps = trace.get("steps")
        if not isinstance(steps, list) or any(
                not isinstance(step, Mapping) or step.get("operation") not in OPERATIONS
                for step in steps):
            raise ValueError("invalid route steps")
        bucket = scopes.setdefault(trace["scope"], {"traces": 0, "statuses": {},
                                                    "reason_codes": {}, "tool_counts": {},
                                                    "operations": {}})
        bucket["traces"] += 1
        _count(bucket["statuses"], trace["status"])
        if trace.get("reason_code") is not None:
            _count(bucket["reason_codes"], trace["reason_code"])
        _count(bucket["tool_counts"], str(trace["tool_count"]))
        for step in steps:
            _count(bucket["operations"], step["operation"])
    return {"schema_version": 1, "evaluation_mode": MODE, "model_claim": None,
            "scopes": scopes, "evidence_limit": EVIDENCE_LIMIT}


def _count(bucket: dict, key: str) -> None:
    bucket[key] = bucket.get(key, 0) + 1


def _registry_from_cli(case_id: str | None, scope: str) -> Registry:
    if case_id:
        return registry_for_case(case_id, scope)
    if scope != "all":
        raise ValueError("relevant scope requires --case")
    return build_registry(tasks.read_json(tasks.HERE / "model_fit_tools.json"), "all")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    routed = sub.add_parser("route")
    routed.add_argument("--request", type=Path, required=True)
    routed.add_argument("--case")
    routed.add_argument("--scope", choices=tuple(sorted(SCOPES)), default="relevant")
    routed.add_argument("--out", type=Path, required=True)
    summary = sub.add_parser("summarize")
    summary.add_argument("--traces", type=Path, required=True)
    summary.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "route":
        trace = route(_registry_from_cli(args.case, args.scope), tasks.read_json(args.request))
        tasks.owner_json(args.out, trace)
        print(f"Route status: {trace['status']} ({trace['reason_code'] or 'all needs proposed'}).")
        return 0
    paths = sorted(args.traces.glob("*.json"))
    if not paths or len(paths) > MAX_TRACES:
        raise ValueError("no bounded route traces found")
    result = summarize([tasks.read_json(path) for path in paths])
    tasks.owner_json(args.out, result)
    print("Route summary written; scopes stay separate and no model claim is made.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        print("Route input invalid or incomplete; inspect private local inputs.", file=sys.stderr)
        raise SystemExit(2)
