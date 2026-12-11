"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts.

        Take what you can from this tray and pass the rest to ``self.next``.
        Raise CannotDispenseError if the chain cannot make the amount.
        TODO: implement. Then make test_greedy_is_not_enough pass (see the README).
        """
        if amount < 0:
            raise CannotDispenseError(f"cannot dispense {amount}")
        if amount == 0:
            return {}
        max_notes = min(self.count, amount // self.denomination)
        for notes in range(max_notes, -1, -1):
            remainder = amount - notes * self.denomination
            try:
                if self.next is not None:
                    rest = self.next.plan(remainder)
                elif remainder == 0:
                    rest = {}
                else:
                    raise CannotDispenseError(f"cannot dispense {remainder}")
                result = dict(rest)
                if notes:
                    result[self.denomination] = notes
                return result
            except CannotDispenseError:
                continue
        raise CannotDispenseError(f"cannot dispense {amount}")


class ATM:
    """Builds the chain of trays, largest denomination first.

    TODO: implement. withdraw() is all or nothing: on any error no note leaves the ATM.
    """

    def __init__(self, cash: dict[int, int]):
        if any(d <= 0 or count < 0 for d, count in cash.items()):
            raise ValueError("denominations must be positive and counts non-negative")
        self._trays = {d: Tray(d, count) for d, count in cash.items()}
        ordered = [self._trays[d] for d in sorted(cash, reverse=True)]
        self._head = ordered[0] if ordered else None
        for left, right in zip(ordered, ordered[1:]):
            left.set_next(right)

    @property
    def balance(self) -> int:
        return sum(d * tray.count for d, tray in self._trays.items())

    def notes(self) -> dict[int, int]:
        return {d: tray.count for d, tray in self._trays.items()}

    def withdraw(self, amount: int) -> dict[int, int]:
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            raise ValueError("amount must be a positive integer")
        if amount > self.balance:
            raise InsufficientFundsError(f"ATM balance is {self.balance}")
        try:
            plan = self._head.plan(amount) if self._head is not None else {}
        except CannotDispenseError:
            raise
        for denomination, count in plan.items():
            self._trays[denomination].count -= count
        return plan
