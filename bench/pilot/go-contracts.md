<!-- SPDX-License-Identifier: MPL-2.0 -->

# Go contract format, version 1

A Go contract in the pilot is a named behavior requirement with a list of Go tests that check it. The evaluator owns the [JSON manifest](comparison/contract.json) and the [test source](comparison/gergo_minutely_test.go). Give the candidate author the requirement and any feedback allowed by the study. Keep the evaluator's copy of the manifest and tests outside the candidate's edit scope.

```json
{
  "version": 1,
  "contracts": [
    {
      "id": "preview-interval",
      "requirement": "A minute schedule returns one run per minute.",
      "tests": ["TestGergoMinutely"]
    }
  ]
}
```

- `id` is a unique lower-case name using letters, digits, or hyphens. It starts with a letter.
- `requirement` states the expected behavior in plain English.
- `tests` lists one or more distinct top-level Go test names in the package the runner checks. The names start with `Test` followed by an upper-case letter. The runner accepts names and supplies its own command.

The runner reads `go test -json`. A named failure makes the contract `failed`. When every named test passes, it is `passed`. Missing or skipped tests leave it `unknown` unless another test failed. A required unknown or failed contract blocks publication. The runner also requires a successful test process and the upstream smoke checks. It records the manifest hash, exact candidate commit, and test outcomes. These results are evidence for the named cases. They carry the evidence status `TESTED` when they pass.

Strict rejection and reapply-and-recheck use the same contract. Reapplying an edit creates a new candidate and new evidence. To measure the value of contract feedback itself, vary when the author receives feedback and hold the final evaluator fixed.
