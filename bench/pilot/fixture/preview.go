// SPDX-License-Identifier: MPL-2.0

package cron

import (
	"fmt"
	"time"
)

const previewLimit = 16

// Preview returns the next count runs after the supplied time.
func Preview(schedule Schedule, after time.Time, count int) ([]time.Time, error) {
	if count < 1 || count > previewLimit {
		return nil, fmt.Errorf("count must be between 1 and %d", previewLimit)
	}
	var times []time.Time
	for i := 0; i < count; i++ {
		next := schedule.Next(after)
		if !next.After(after) {
			return nil, fmt.Errorf("schedule has no next run")
		}
		times = append(times, next)
		after = next
	}
	return times, nil
}
