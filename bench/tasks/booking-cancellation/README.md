<!-- SPDX-License-Identifier: MPL-2.0 -->

# Public task: booking cancellation

<!-- gergo-bench-canary: booking-cancellation-v1:af4d09083dd34445859dbf5766a9405f -->

**Task ID:** `booking-cancellation-v1`

**Goal:** Keep a waiting list in order when people cancel or retry a cancellation. A second agent will take over for the last change.

## Starter

Use Go 1.22 or later. Run the commands from this directory. The starter has no third-party dependencies.

```sh
go test -count=1 ./...
```

The starter tests should pass. The practice checks start out failing because they exercise behavior you will add. Edit `booking.go`. Keep the public function signatures and use the provided tests as checks.

`Board` manages one slot. `Book(id)` starts a booking when the slot is free. `Wait(name)` adds a person to the end of the list. New bookings use fresh, non-empty IDs. Waiting names are unique in the list. An offer is a name returned by `Cancel`. It removes that person from the list and leaves the slot free, so a later `Book` can use it. The task runs requests one at a time.

## Steps for the first agent

### Step 1. Offer the slot in waiting order

When `Cancel(id)` cancels the active booking, return the first waiting name and `true`. If the list is empty, return an empty name and `false`. A wrong ID leaves the current booking and the list alone. For example, with Ada and Ben waiting, cancelling the active booking offers the slot to Ada. The next valid cancellation offers it to Ben.

```sh
go test -count=1 -tags practice -run '^TestPracticeStep1' ./...
```

### Step 2. Make cancellation safe to retry

A retry for a previously cancelled booking ID returns its original result, even if a different booking is now active. It must leave the active booking and waiting list alone. This includes a cancellation that originally had no offer. A wrong ID that has never been cancelled still returns an empty name and `false`.

```sh
go test -count=1 -tags practice -run '^TestPracticeStep2' ./...
```

Save the source after the step checks. Hand the saved code and the task brief to a second agent in a fresh session.

## Step for the second agent

### Step 3. Let a person leave the waiting list

Implement `Withdraw(name)`. Return `true` when the person is removed, and `false` when they are absent or have already received an offer. Keep the others in the same order. Keep the result of earlier cancellations available for retry.

```sh
go test -count=1 -tags practice -run '^TestPracticeStep3' ./...
```

Run the full suite before review. This includes the starter tests and all three practice checks.

```sh
go test -count=1 -tags practice ./...
```

## Worked scoring example

This example shows how to score a practice run. It is an illustration, not a result from the Gergo study.

| Step | What the check sees | Points |
|---|---|---:|
| 1. Offer | Ada gets the first offer. Ben stays at the front of the list. | 1 |
| 2. Retry | Retrying Ada's offer returns Ada again. It leaves the later booking and Ben alone. | 1 |
| 3. Withdraw | The first call to withdraw Ben returns `true`. A second call also returns `true`, so the check catches that Ben was left on the list. | 0 |

**Score: 2/3. Sequence failed.** Step 3 and the final suite fail. A correct run must earn **3/3**, pass the full suite at the end, and pass review for scope and handover. See the [benchmark handbook](../../README.md#score-and-record-the-result) for the run record.
