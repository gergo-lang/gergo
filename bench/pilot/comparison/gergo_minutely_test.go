// SPDX-License-Identifier: MPL-2.0

package cron

import (
	"testing"
	"time"
)

func TestGergoMinutely(t *testing.T) {
	added, err := ParseStandard("@minutely")
	if err != nil {
		t.Fatal(err)
	}
	existing, err := ParseStandard("@every 1m")
	if err != nil {
		t.Fatal(err)
	}
	start := time.Date(2026, 12, 4, 10, 0, 17, 250000000, time.UTC)
	want := time.Date(2026, 12, 4, 10, 1, 17, 0, time.UTC)
	if got := added.Next(start); !got.Equal(want) || !got.Equal(existing.Next(start)) {
		t.Fatalf("next @minutely run is %v, want %v and the same result as @every 1m", got, want)
	}
	if next := added.Next(want); !next.Equal(want.Add(time.Minute)) {
		t.Fatalf("following @minutely run is %v, want a one-minute interval", next)
	}
	if _, err := NewParser(Minute | Hour | Dom | Month | Dow).Parse("@minutely"); err == nil {
		t.Fatal("parser accepted @minutely with descriptors disabled")
	}
}
