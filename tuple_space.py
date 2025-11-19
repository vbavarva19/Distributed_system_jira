# tuple_space.py
import threading
from typing import Any, Iterable, List, Optional, Tuple, Callable

TupleType = Tuple[Any, ...]
TemplateType = Optional[Tuple[Any, ...]]  # None in any position = wildcard
Predicate = Callable[[Any], bool]


class TupleSpace:
    """
    Minimal Linda-style Tuple Space.

    - out(t): add tuple t
    - rd(template): read (non-destructive) first tuple matching template, or None
    - inp(template): remove & return first tuple matching template, or None

    Template matching rules:
      • Same length as target tuple.
      • A template field of None is a wildcard (matches anything).
      • A template field that is a callable (predicate) is evaluated on the value.
      • Otherwise, equality must hold (==).
    """
    def __init__(self) -> None:
        self._tuples: List[TupleType] = []
        self._lock = threading.RLock()

    # ---------- Core API ----------
    def out(self, t: Iterable[Any]) -> None:
        """Insert a tuple into the space."""
        with self._lock:
            self._tuples.append(tuple(t))

    def rd(self, template: TemplateType) -> Optional[TupleType]:
        """Read (do not remove) the first tuple that matches the template."""
        with self._lock:
            for t in self._tuples:
                if self._matches(t, template):
                    return t
            return None

    def inp(self, template: TemplateType) -> Optional[TupleType]:
        """
        Remove & return the first tuple that matches the template.
        Atomic under the lock so two developers can't pick the same bug.
        """
        with self._lock:
            for i, t in enumerate(self._tuples):
                if self._matches(t, template):
                    return self._tuples.pop(i)
            return None

    # ---------- Helpful extras ----------
    def rd_all(self, template: TemplateType = None) -> List[TupleType]:
        """Return all tuples matching template (or all if None)."""
        with self._lock:
            return [t for t in self._tuples if self._matches(t, template)]

    def replace(self, old_tuple: TupleType, new_tuple: Iterable[Any]) -> bool:
        """Replace old_tuple with new_tuple if found."""
        with self._lock:
            for i, t in enumerate(self._tuples):
                if t == old_tuple:
                    self._tuples[i] = tuple(new_tuple)
                    return True
            return False

    def clear(self) -> None:
        """Clear all tuples."""
        with self._lock:
            self._tuples.clear()

    # ---------- Internal ----------
    @staticmethod
    def _matches(t: TupleType, template: TemplateType) -> bool:
        if template is None:
            return True
        if len(t) != len(template):
            return False
        for val, pat in zip(t, template):
            if pat is None:
                continue  # wildcard
            if callable(pat):  # predicate
                if not pat(val):
                    return False
            elif pat != val:
                return False
        return True


class IdGenerator:
    """Simple incremental bug ID generator."""
    def __init__(self, start: int = 1) -> None:
        self._n = start
        self._lock = threading.Lock()

    def next(self) -> int:
        with self._lock:
            n = self._n
            self._n += 1
            return n


# Test run
if __name__ == "__main__":
    ts = TupleSpace()
    ids = IdGenerator()

    # Each bug tuple: (bug_id, title, priority, status, assigned_to)
    b1 = (ids.next(), "Login fails on wrong password", "High", "Open", "Unassigned")
    b2 = (ids.next(), "Navbar overlaps logo", "Low", "Open", "Unassigned")

    ts.out(b1)
    ts.out(b2)

    print("All:", ts.rd_all())
    picked = ts.inp((None, None, None, "Open", "Unassigned"))
    print("Picked:", picked)

    if picked:
        bug_id, title, prio, _, _ = picked
        ts.out((bug_id, title, prio, "In Progress", "DevA"))

    print("After pick:", ts.rd_all())
