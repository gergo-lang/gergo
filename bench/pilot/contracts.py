# SPDX-License-Identifier: MPL-2.0

import json
import re


def load_contracts(path):
    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or set(document) != {"version", "contracts"}:
        raise ValueError("Expected a version and contracts")
    if type(document["version"]) is not int or document["version"] != 1:
        raise ValueError("Expected Go contract format version 1")
    entries = document["contracts"]
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected at least one Go contract")
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"id", "requirement", "tests"}:
            raise ValueError("Each contract needs an id, requirement, and tests")
        contract_id = entry["id"]
        if (not isinstance(contract_id, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", contract_id)
                or contract_id in seen):
            raise ValueError("Contract IDs must be unique lower-case names")
        seen.add(contract_id)
        if not isinstance(entry["requirement"], str) or not entry["requirement"].strip():
            raise ValueError(f"Missing requirement for {contract_id}")
        tests = entry["tests"]
        if (not isinstance(tests, list) or not tests
                or any(not isinstance(test, str) or not re.fullmatch(r"Test[A-Z][A-Za-z0-9_]*", test)
                       for test in tests) or len(tests) != len(set(tests))):
            raise ValueError(f"Expected distinct Go test names for {contract_id}")
    return entries


def contract_results(contracts, outcomes):
    results = {}
    for contract in contracts:
        tests = {name: outcomes.get(name, "missing") for name in contract["tests"]}
        if "fail" in tests.values():
            status = "failed"
        elif all(outcome == "pass" for outcome in tests.values()):
            status = "passed"
        else:
            status = "unknown"
        results[contract["id"]] = {"status": status, "tests": tests}
    return results
