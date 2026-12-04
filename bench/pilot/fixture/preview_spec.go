// SPDX-License-Identifier: MPL-2.0

package cron

import "time"

// PreviewSpec parses a standard cron specification and previews its next runs.
func PreviewSpec(spec string, after time.Time, count int) ([]time.Time, error) {
	schedule, err := ParseStandard(spec)
	if err != nil {
		return nil, err
	}
	return Preview(schedule, after, count)
}
