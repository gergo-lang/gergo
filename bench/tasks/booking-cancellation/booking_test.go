// SPDX-License-Identifier: MPL-2.0

package booking

import "testing"

func TestBookingUsesOneSlot(t *testing.T) {
	var board Board
	if board.Book("") {
		t.Fatal("an empty booking ID was accepted")
	}
	if !board.Book("first") || board.Book("second") {
		t.Fatal("expected the first booking to take the only slot")
	}
	if name, offered := board.Cancel("wrong"); name != "" || offered {
		t.Fatalf("cancelling a wrong ID returned (%q, %t), want no offer", name, offered)
	}
	if board.Book("second") {
		t.Fatal("cancelling a wrong ID freed the slot")
	}
	if name, offered := board.Cancel("first"); name != "" || offered {
		t.Fatalf("cancelling without waiters returned (%q, %t), want no offer", name, offered)
	}
	if !board.Book("second") {
		t.Fatal("cancelling the active booking did not free the slot")
	}
}
