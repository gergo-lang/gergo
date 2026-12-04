# SPDX-License-Identifier: MPL-2.0

.PHONY: help test replay replay-pilot replay-comparison check
export CRON_SOURCE

help:
	@printf '%s\n' \
		'make test     Run the Go starter tests and Python unit tests offline.' \
		'make replay   Run both public pilot replays with Go 1.27.4.' \
		'make check    Run the same tests and replays as CI.' \
		'Set CRON_SOURCE to a local cron checkout to replay offline.'

test:
	cd bench/tasks/booking-cancellation && GOTOOLCHAIN=local go test -count=1 ./...
	python3 -B -m unittest discover -s bench/pilot -p 'test_*.py'

replay-pilot: REPLAY_SCRIPT = run.py
replay-comparison: REPLAY_SCRIPT = compare.py
replay-pilot replay-comparison:
	@set --; \
	if [ -n "$$CRON_SOURCE" ]; then set -- --source "$$CRON_SOURCE"; fi; \
	python3 -B "bench/pilot/$(REPLAY_SCRIPT)" "$$@"

replay: replay-pilot replay-comparison

check: test replay
