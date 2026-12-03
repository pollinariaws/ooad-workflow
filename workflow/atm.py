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
        """
        if amount == 0:
            return {}
        if amount < 0:
            raise CannotDispenseError(f"Cannot dispense {amount}")

        max_notes = min(self.count, amount // self.denomination)
        for n in range(max_notes, -1, -1):
            remainder = amount - n * self.denomination
            if remainder == 0:
                return {self.denomination: n} if n > 0 else {}
            if self.next is not None:
                try:
                    rest = self.next.plan(remainder)
                except CannotDispenseError:
                    continue
                return ({self.denomination: n} if n > 0 else {}) | rest

        raise CannotDispenseError(f"Cannot dispense {amount}")


class ATM:
    """Builds the chain of trays, largest denomination first."""

    def __init__(self, cash: dict[int, int]):
        self._trays: list[Tray] = [
            Tray(denomination, count)
            for denomination, count in sorted(cash.items(), reverse=True)
        ]
        self._head: Tray | None = self._trays[0] if self._trays else None
        for current, nxt in zip(self._trays, self._trays[1:]):
            current.set_next(nxt)

    @property
    def balance(self) -> int:
        return sum(tray.denomination * tray.count for tray in self._trays)

    def notes(self) -> dict[int, int]:
        return {tray.denomination: tray.count for tray in self._trays}

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError(f"Requested {amount}, available {self.balance}")
        if self._head is None:
            raise CannotDispenseError("ATM has no trays")

        plan = self._head.plan(amount)
        for tray in self._trays:
            tray.count -= plan.get(tray.denomination, 0)
        return plan
