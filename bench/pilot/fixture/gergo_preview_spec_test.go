// SPDX-License-Identifier: MPL-2.0

package cron

import (
	"testing"
	"time"
)

func TestGergoSpecOneSecond(t *testing.T) {
	start := time.Date(2026, 12, 4, 10, 0, 0, 0, time.UTC)
	times, err := PreviewSpec("@every 1s", start, 2)
	if err != nil || len(times) != 2 || !times[0].Equal(start.Add(time.Second)) ||
		!times[1].Equal(start.Add(2*time.Second)) {
		t.Fatalf("PreviewSpec(@every 1s) returned %v, %v; want runs at +1s and +2s", times, err)
	}
}

func TestGergoSpecStandardAndInvalid(t *testing.T) {
	start := time.Date(2026, 12, 4, 10, 0, 0, 0, time.UTC)
	times, err := PreviewSpec("*/5 * * * *", start, 1)
	if err != nil || len(times) != 1 || !times[0].Equal(start.Add(5*time.Minute)) {
		t.Fatalf("PreviewSpec(*/5 * * * *) returned %v, %v; want one run at +5m", times, err)
	}
	if _, err := PreviewSpec("invalid", start, 1); err == nil {
		t.Error("PreviewSpec accepted an invalid schedule")
	}
}
