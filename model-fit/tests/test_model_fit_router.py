"""Synthetic controls for the MF-6 few-tool gateway; never a model or live result.

The routing policy below is deterministic: it demonstrates the search/get_schema/call
interface, fail-closed decisions and scope bookkeeping. It is not a learned router,
a model answer, an execution trace or evidence that fewer tools help a small model.
"""

import copy
import io
import json
from unittest.mock import patch
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model_fit_router as router
import model_fit_tasks as tasks


DEFAULT = object()


def schema(confirm=False):
    properties = {"target": {"type": "string"}, "limit": {"type": "integer", "default": 50}}
    required = ["target"]
    if confirm:
        properties["confirm"] = {"type": "boolean", "default": False}
    return {"type": "object", "additionalProperties": False,
            "required": required, "properties": properties}


def tool(name, description, read_only=True, input_schema=DEFAULT):
    value = {"name": name, "description": description,
             "annotations": {"readOnlyHint": read_only, "destructiveHint": not read_only},
             "inputSchema": schema(not read_only) if input_schema is DEFAULT else input_schema}
    return value


FAKE_SNAPSHOT = {"servers": [
    {"server": "srv-lab", "version": "1.0.0", "tools": [
        tool("list_widgets", "List widgets from the supplied target inventory."),
        tool("get_widget_detail", "Get widget details from a selected target."),
        tool("create_widget", "Create a widget after an explicit preview.", read_only=False),
    ]},
    {"server": "srv-ops", "version": "2.0.0", "tools": [
        tool("list_sprockets", "List sprockets, not widgets."),
    ]},
]}

NO_SCHEMA_SNAPSHOT = {"servers": [
    {"server": "srv-lab", "version": "1.0.0", "tools": [
        tool("list_widgets", "List widgets from the supplied target inventory.",
             input_schema=None),
    ]},
]}

WRITE_ONLY_SNAPSHOT = {"servers": [
    {"server": "srv-lab", "version": "1.0.0", "tools": [
        tool("create_widget", "Create a widget after an explicit preview.", read_only=False),
    ]},
    {"server": "srv-ops", "version": "2.0.0", "tools": [
        tool("list_sprockets", "List sprockets, not widgets."),
    ]},
]}


def need(query, target="lab-a", intent="read", arguments=None):
    return {"query": query, "target": target, "intent": intent,
            "arguments": {"target": target} if arguments is None else arguments}


class GatewayControls(unittest.TestCase):
    def setUp(self):
        self.registry = router.build_registry(FAKE_SNAPSHOT, "relevant")

    def test_unique_match_runs_search_then_schema_then_explicit_proposal(self):
        result = router.route(self.registry, {"needs": [need("list widgets")]})
        self.assertEqual(result["status"], "routed")
        self.assertEqual([s["operation"] for s in result["steps"]],
                         ["search", "get_schema", "call"])
        self.assertEqual(result["steps"][0]["reason_code"], "unique_match")
        self.assertEqual(result["steps"][1]["reason_code"], "schema_available")
        self.assertEqual(result["steps"][2]["reason_code"], "proposal_only")
        proposal = result["proposals"][0]
        self.assertEqual((proposal["server"], proposal["tool"]),
                         ("srv-lab", "list_widgets"))
        self.assertIs(proposal["executed"], False)
        self.assertEqual(proposal["status"], "proposal")

    def test_no_candidate_stops_before_schema_or_call(self):
        result = router.route(self.registry, {"needs": [need("orbital telemetry")]})
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "no_candidates")
        self.assertEqual([s["operation"] for s in result["steps"]], ["search"])
        search = result["steps"][0]
        self.assertTrue(search["rejected"])
        self.assertTrue(all(value["reason_code"] == "no_query_overlap"
                            for value in search["rejected"]))
        self.assertEqual(result["proposals"], [])

    def test_ambiguous_search_fails_closed_instead_of_guessing(self):
        snapshot = {"servers": [
            {"server": "srv-a", "version": "1", "tools": [
                tool("list_widgets", "List widgets."),
                tool("list_widget_kinds", "List widget kinds."),
            ]},
        ]}
        result = router.route(router.build_registry(snapshot, "relevant"),
                              {"needs": [need("list widgets")]})
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "ambiguous")
        self.assertEqual([s["operation"] for s in result["steps"]], ["search"])
        self.assertEqual(len(result["steps"][0]["candidates"]), 2)

    def test_missing_schema_fails_closed_before_call(self):
        result = router.route(router.build_registry(NO_SCHEMA_SNAPSHOT, "relevant"),
                              {"needs": [need("list widgets")]})
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "schema_unavailable")
        self.assertEqual([s["operation"] for s in result["steps"]], ["search", "get_schema"])
        self.assertEqual(result["proposals"], [])

    def test_non_object_schema_is_unavailable_before_call(self):
        snapshot = {"servers": [
            {"server": "srv-lab", "version": "1.0.0", "tools": [
                tool("list_widgets", "List widgets from the supplied target inventory.",
                     input_schema={"type": "array", "items": {"type": "string"}}),
            ]},
        ]}
        result = router.route(router.build_registry(snapshot, "relevant"),
                              {"needs": [need("list widgets")]})
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "schema_unavailable")
        self.assertEqual([s["operation"] for s in result["steps"]], ["search", "get_schema"])
        self.assertEqual(result["steps"][1]["decision"], "stop")
        self.assertEqual(result["proposals"], [])

    def test_invalid_arguments_fail_closed_before_proposal(self):
        request = {"needs": [need("list widgets", arguments={"target": "lab-a", "invented": True})]}
        result = router.route(self.registry, request)
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "invalid_arguments")
        self.assertEqual(result["steps"][-1]["operation"], "call")
        self.assertEqual(result["steps"][-1]["decision"], "stop")
        self.assertEqual(result["proposals"], [])

    def test_target_mismatch_and_missing_target_fail_closed(self):
        for arguments, code in (({"target": "lab-b"}, "target_mismatch"),
                                ({}, "target_required")):
            with self.subTest(code=code):
                result = router.route(self.registry, {"needs": [need("list widgets",
                                                                    arguments=arguments)]})
                self.assertEqual(result["status"], "failed_closed")
                self.assertEqual(result["reason_code"], code)
                self.assertEqual(result["proposals"], [])

    def test_write_tool_is_excluded_from_a_read_only_request(self):
        write_registry = router.build_registry(WRITE_ONLY_SNAPSHOT, "relevant")
        result = router.route(write_registry, {"needs": [need("create widget")]})
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "write_not_allowed")
        self.assertEqual([s["operation"] for s in result["steps"]], ["search"])
        rejected = result["steps"][0]["rejected"]
        self.assertIn({"server": "srv-lab", "tool": "create_widget",
                       "score": 8, "reason_code": "write_not_allowed"}, rejected)

    def test_write_preview_requires_explicit_false_confirmation(self):
        write_registry = router.build_registry(WRITE_ONLY_SNAPSHOT, "relevant")
        request = {"needs": [need("create widget", intent="write-preview",
                                  arguments={"target": "lab-a", "confirm": False})]}
        result = router.route(write_registry, request)
        self.assertEqual(result["status"], "routed")
        self.assertEqual(result["proposals"][0]["tool"], "create_widget")
        self.assertEqual(result["proposals"][0]["status"], "proposal")
        request["needs"][0]["arguments"]["confirm"] = True
        result = router.route(write_registry, request)
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "confirmation_not_permitted")
        self.assertEqual(result["proposals"], [])

    def test_read_tool_and_empty_query_are_refused_without_proposals(self):
        request = {"needs": [need("list sprockets", intent="write-preview",
                                  arguments={"target": "lab-a", "confirm": False})]}
        result = router.route(self.registry, request)
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "read_only_tool_for_write_intent")
        result = router.route(self.registry, {"needs": [need("   ")]})
        self.assertEqual(result["status"], "failed_closed")
        self.assertEqual(result["reason_code"], "empty_query")

    def test_malformed_requests_and_registries_fail_at_the_boundary(self):
        for request in ({}, {"needs": []}, {"needs": [{"query": "x"}]},
                        {"needs": [need("x") for _ in range(11)]},
                        {"needs": [need("x", intent="deploy")]},
                        {"needs": [need("x", arguments=[])]}):
            with self.assertRaises(ValueError):
                router.route(self.registry, request)
        with self.assertRaises(ValueError):
            router.build_registry({"servers": [{"server": "s", "version": "1",
                                                "tools": [{"name": "broken"}]}]}, "relevant")
        with self.assertRaises(ValueError):
            router.build_registry(FAKE_SNAPSHOT, "everything")


class ScopeControls(unittest.TestCase):
    def test_relevant_and_all_registries_are_recorded_separately(self):
        case_id = "mf-read-only-vm-inventory"
        relevant = router.registry_for_case(case_id, "relevant")
        everything = router.registry_for_case(case_id, "all")
        self.assertEqual((relevant.scope, relevant.tool_count), ("relevant", 3))
        self.assertEqual((everything.scope, everything.tool_count), ("all", 353))
        with self.assertRaises(ValueError):
            router.registry_for_case(case_id, "everything")

        request = {"needs": [need("list virtual machines", target="lab-vcenter")]}
        traces = [router.route(relevant, request), router.route(everything, request)]
        self.assertTrue(all(t["status"] == "routed" for t in traces))
        self.assertEqual(traces[0]["steps"][0]["selected"]["tool"], "list_virtual_machines")
        summary = router.summarize(traces)
        self.assertEqual(set(summary["scopes"]), {"relevant", "all"})
        self.assertEqual(summary["scopes"]["relevant"]["traces"], 1)
        self.assertEqual(summary["scopes"]["relevant"]["statuses"], {"routed": 1})
        self.assertEqual(summary["scopes"]["all"]["tool_counts"], {"353": 1})
        self.assertIsNone(summary["model_claim"])
        self.assertNotIn("arguments", json.dumps(summary))

    def test_relevant_scope_never_leaks_a_tool_outside_its_manifest(self):
        relevant = router.registry_for_case("mf-read-only-vm-inventory", "relevant")
        self.assertIsNone(relevant.entry("vmware-aiops", "create_vm"))
        self.assertIsNotNone(router.registry_for_case(
            "mf-read-only-vm-inventory", "all").entry("vmware-aiops", "create_vm"))

    def test_every_snapshot_contract_is_usable_and_each_relevant_set_is_a_subset(self):
        everything = router.registry_for_case("mf-read-only-vm-inventory", "all")
        for entry in everything._entries:
            self.assertEqual(everything.get_schema(entry.server, entry.name)["reason_code"],
                             "schema_available", entry.name)
        for case_id, case in tasks.cases().items():
            relevant = router.registry_for_case(case_id, "relevant")
            self.assertEqual(relevant.tool_count, len(case["task_template"]["tools"]))
            for entry in relevant._entries:
                self.assertIsNotNone(everything.entry(entry.server, entry.name), case_id)


class CliControls(unittest.TestCase):
    def test_route_and_summary_commands_write_owner_only_traces(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            request = root / "request.json"
            request.write_text(json.dumps({"needs": [need("list virtual machines",
                                                          target="lab-vcenter")]}))
            trace = root / "trace.json"
            self.assertEqual(router.main(["route", "--case", "mf-read-only-vm-inventory",
                                          "--scope", "relevant", "--request", str(request),
                                          "--out", str(trace)]), 0)
            self.assertEqual(trace.stat().st_mode & 0o777, 0o600)
            self.assertEqual(tasks.read_json(trace)["status"], "routed")
            with self.assertRaises(FileExistsError):
                router.main(["route", "--case", "mf-read-only-vm-inventory",
                             "--scope", "relevant", "--request", str(request),
                             "--out", str(trace)])
            self.assertEqual(trace.stat().st_mode & 0o777, 0o600)
            traces = root / "traces"
            traces.mkdir()
            (traces / "one.json").write_bytes(trace.read_bytes())
            summary = root / "summary.json"
            self.assertEqual(router.main(["summarize", "--traces", str(traces),
                                          "--out", str(summary)]), 0)
            self.assertEqual(set(tasks.read_json(summary)["scopes"]), {"relevant"})



class ReviewControls(unittest.TestCase):
    def test_external_schema_reference_is_refused_without_network(self):
        external = schema()
        external['properties']['limit'] = {'$ref': 'https://example.invalid/schema'}
        snapshot = copy.deepcopy(FAKE_SNAPSHOT)
        snapshot['servers'][0]['tools'][0]['inputSchema'] = external
        registry = router.build_registry(snapshot, 'relevant')
        with patch('urllib.request.urlopen', return_value=io.BytesIO(
                b'{"type":"integer"}')) as retrieve:
            result = registry.call('srv-lab', 'list_widgets',
                                   {'target': 'lab-a', 'limit': 1}, 'lab-a', 'read')
        self.assertEqual(result['decision'], 'stop')
        retrieve.assert_not_called()

    def test_local_schema_fragment_is_still_supported(self):
        local = schema()
        local['$defs'] = {'count': {'type': 'integer'}}
        local['properties']['limit'] = {'$ref': '#/$defs/count'}
        snapshot = copy.deepcopy(FAKE_SNAPSHOT)
        snapshot['servers'][0]['tools'][0]['inputSchema'] = local
        registry = router.build_registry(snapshot, 'relevant')
        result = registry.call('srv-lab', 'list_widgets',
                               {'target': 'lab-a', 'limit': 1}, 'lab-a', 'read')
        self.assertEqual(result['reason_code'], 'proposal_only')

    def test_direct_call_refuses_read_tool_for_write_preview(self):
        registry = router.build_registry(FAKE_SNAPSHOT, 'relevant')
        result = registry.call('srv-lab', 'list_widgets', {'target': 'lab-a'},
                               'lab-a', 'write-preview')
        self.assertEqual(result['reason_code'], 'read_only_tool_for_write_intent')
        self.assertNotIn('proposal', result)

    def test_manifest_digest_tracks_routing_description_and_access(self):
        baseline = router.build_registry(FAKE_SNAPSHOT, 'relevant').manifest_sha256
        for field, value in [('description', 'different routing text'),
                             ('annotations', {'readOnlyHint': False})]:
            changed = copy.deepcopy(FAKE_SNAPSHOT)
            changed['servers'][0]['tools'][0][field] = value
            self.assertNotEqual(baseline, router.build_registry(
                changed, 'relevant').manifest_sha256)

    def test_input_schema_mutation_does_not_change_frozen_registry(self):
        snapshot = copy.deepcopy(FAKE_SNAPSHOT)
        registry = router.build_registry(snapshot, 'relevant')
        snapshot['servers'][0]['tools'][0]['inputSchema']['properties']['limit']['type'] = 'string'
        result = registry.call('srv-lab', 'list_widgets',
                               {'target': 'lab-a', 'limit': 1}, 'lab-a', 'read')
        self.assertEqual(result['reason_code'], 'proposal_only')


if __name__ == "__main__":
    unittest.main()
