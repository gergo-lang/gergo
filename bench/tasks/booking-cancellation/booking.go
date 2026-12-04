// SPDX-License-Identifier: MPL-2.0

// Package booking manages bookings for one slot.
package booking

// Board holds the active booking and its waiting list. Its zero value is ready to use.
type Board struct {
	active  string
	waiting []string
}

// Book starts a booking with a new ID when the slot is free.
func (board *Board) Book(id string) bool {
	if id == "" || board.active != "" {
		return false
	}
	board.active = id
	return true
}

// Wait adds a person to the end of the waiting list.
func (board *Board) Wait(name string) {
	board.waiting = append(board.waiting, name)
}

// Cancel clears the active booking when the ID matches.
func (board *Board) Cancel(id string) (string, bool) {
	if id == "" || id != board.active {
		return "", false
	}
	board.active = ""
	return "", false
}

// Withdraw reports whether the person was removed from the waiting list.
func (board *Board) Withdraw(name string) bool {
	return false
}
