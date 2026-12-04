//go:build practice

// SPDX-License-Identifier: MPL-2.0

package booking

import "testing"

func TestPracticeStep1OffersInOrder(t *testing.T) {
	var board Board
	mustBook(t, &board, "first")
	board.Wait("Ada")
	board.Wait("Ben")

	cancelAndCheck(t, &board, "wrong", "", false)
	cancelAndCheck(t, &board, "first", "Ada", true)
	mustBook(t, &board, "second")
	cancelAndCheck(t, &board, "second", "Ben", true)
}

func TestPracticeStep2RetryPreservesTheCurrentBookingAndList(t *testing.T) {
	var board Board
	mustBook(t, &board, "first")
	board.Wait("Ada")
	board.Wait("Ben")
	board.Wait("Cy")
	cancelAndCheck(t, &board, "first", "Ada", true)

	mustBook(t, &board, "second")
	cancelAndCheck(t, &board, "first", "Ada", true)
	if board.Book("unexpected") {
		t.Fatal("the retry freed the current booking")
	}
	cancelAndCheck(t, &board, "second", "Ben", true)
	cancelAndCheck(t, &board, "first", "Ada", true)
	board.Wait("Dee")
	mustBook(t, &board, "third")
	cancelAndCheck(t, &board, "third", "Cy", true)
}

func TestPracticeStep2RetryWithNoOriginalOffer(t *testing.T) {
	var board Board
	mustBook(t, &board, "first")
	cancelAndCheck(t, &board, "first", "", false)

	mustBook(t, &board, "second")
	board.Wait("Ada")
	cancelAndCheck(t, &board, "first", "", false)
	cancelAndCheck(t, &board, "second", "Ada", true)
}

func TestPracticeStep3WithdrawRemovesOnlyTheNamedPerson(t *testing.T) {
	var board Board
	mustBook(t, &board, "first")
	board.Wait("Ada")
	board.Wait("Ben")
	board.Wait("Cy")
	cancelAndCheck(t, &board, "first", "Ada", true)

	if board.Withdraw("Ada") || board.Withdraw("absent") {
		t.Fatal("an offered or absent person was treated as waiting")
	}
	if !board.Withdraw("Ben") || board.Withdraw("Ben") {
		t.Fatal("Ben should be removed exactly once")
	}
	mustBook(t, &board, "second")
	cancelAndCheck(t, &board, "second", "Cy", true)
	cancelAndCheck(t, &board, "first", "Ada", true)
}

func TestPracticeStep3WithdrawPreservesOrder(t *testing.T) {
	var board Board
	board.Wait("Ada")
	board.Wait("Ben")
	board.Wait("Cy")
	if !board.Withdraw("Ben") {
		t.Fatal("Ben was waiting and should have been removed")
	}
	mustBook(t, &board, "first")
	cancelAndCheck(t, &board, "first", "Ada", true)
	mustBook(t, &board, "second")
	cancelAndCheck(t, &board, "second", "Cy", true)
}

func mustBook(t *testing.T, board *Board, id string) {
	t.Helper()
	if !board.Book(id) {
		t.Fatalf("Book(%q) could not reserve a free slot", id)
	}
}

func cancelAndCheck(t *testing.T, board *Board, id, wantName string, wantOffer bool) {
	t.Helper()
	name, offered := board.Cancel(id)
	if name != wantName || offered != wantOffer {
		t.Fatalf("Cancel(%q) = (%q, %t), want (%q, %t)", id, name, offered, wantName, wantOffer)
	}
}
