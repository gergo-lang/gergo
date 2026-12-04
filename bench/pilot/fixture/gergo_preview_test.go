// SPDX-License-Identifier: MPL-2.0

package cron

import (
	"testing"
	"time"
)

type gergoStoppedSchedule struct{}

func (gergoStoppedSchedule) Next(time.Time) time.Time { return time.Time{} }

func TestGergoPreview(t *testing.T) {
	start := time.Date(2026, 12, 4, 10, 0, 0, 0, time.UTC)
	times, err := Preview(Every(2*time.Second), start, 2)
	if err != nil || len(times) != 2 || !times[0].Equal(start.Add(2*time.Second)) ||
		!times[1].Equal(start.Add(4*time.Second)) {
		t.Fatalf("Preview returned %v, %v; want two runs at +2s and +4s", times, err)
	}
	for _, count := range []int{0, 17} {
		if _, err := Preview(Every(time.Second), start, count); err == nil {
			t.Errorf("Preview accepted count %d", count)
		}
	}
	if _, err := Preview(gergoStoppedSchedule{}, start, 1); err == nil {
		t.Error("Preview accepted a schedule without a next run")
	}
}
