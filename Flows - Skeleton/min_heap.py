from collections.abc import Collection, Iterator
from typing import Protocol, Self, cast, override


class Ordered(Protocol):
    def __lt__(self, other: Self, /) -> bool: ...


class MinHeap[T: Ordered](Collection[T]):
    """A priority queue implementation using a min heap."""

    def __init__(self, raw_heap: list[T] | None = None):
        """Initializes a new min heap, with an optional heap array to use as a basis.

        Args:
            raw_heap (list[T] | None): A already populated heap or None. Used for testing.
        """
        self._heap: list[T] = raw_heap or []

    @property
    def container(self) -> list[T]:
        """Returns the underlying storage container used in the heap."""
        return self._heap

    def is_empty(self) -> bool:
        """True if the min heap is empty, False otherwise."""
        return len(self) == 0

    def push(self, val: T) -> None:
        """Inserts the given value into the min heap."""
        self._heap.append(val)
        self._up_heap()

    def peek(self) -> T:
        """Returns the minimum element of the heap without removing it.

        Raises:
            RuntimeError: if the heap is empty.
        """
        if self.is_empty():
            raise RuntimeError("Cannot peek empty heap.")
        return self._heap[0]

    def pop(self) -> T:
        """Removes the minimum element of the heap and returns it.

        Raises:
            RuntimeError: if the heap is empty.
        """
        if self.is_empty():
            raise RuntimeError("Cannot pop empty heap.")
        self._swap(0, -1)
        item = self._heap.pop()
        self._down_heap()
        return item

    @override
    def __len__(self) -> int:
        """The number of elements in the min heap."""
        return len(self._heap)

    @override
    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.container})"

    @override
    def __contains__(self, x: object) -> bool:

        if self.is_empty():
            return False

        x = cast(T, x)
        try:
            self._heap[0] < x  # pyright: ignore[reportUnusedExpression] # ruff: ignore[useless-comparison]
            self._heap[0] == x  # pyright: ignore[reportUnusedExpression] # ruff: ignore[useless-comparison]
        except TypeError:
            return False

        _stack: list[int | None] = [0]
        while _stack:
            idx = _stack.pop()
            if idx is None or self._heap[idx] < x:
                continue

            if self._heap[idx] == x:
                return True
            left, right = self._children(idx)
            _stack.extend((left, right))

        return False

    @override
    def __iter__(self) -> Iterator[T]:
        return iter(self._heap)

    def _up_heap(self):
        idx = len(self) - 1
        while idx != 0 and self._heap[idx] < self._heap[self._parent(idx)]:
            self._swap(idx, self._parent(idx))
            idx = self._parent(idx)

    def _down_heap(self):
        idx = 0
        left, right = self._children(idx)
        while (left is not None and self._heap[idx] > self._heap[left]) or (
            right is not None and self._heap[idx] > self._heap[right]
        ):
            if right is None or (
                left is not None and self._heap[left] < self._heap[right]
            ):
                assert left is not None
                self._swap(idx, left)
                idx = left
            else:
                self._swap(idx, right)
                idx = right
            left, right = self._children(idx)

    def _swap(self, idx1: int, idx2: int):
        self._heap[idx1], self._heap[idx2] = self._heap[idx2], self._heap[idx1]

    def _parent(self, idx: int) -> int:
        return (idx - 1) // 2

    def _children(self, idx: int) -> tuple[int | None, int | None]:
        return (
            idx * 2 + 1 if idx * 2 + 1 < len(self._heap) else None,
            idx * 2 + 2 if idx * 2 + 2 < len(self._heap) else None,
        )
