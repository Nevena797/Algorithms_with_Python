"""Algorithms and Data Structures 2 AI - Hashing (ChainedHashSet)."""

from dataclasses import dataclass
from typing import Iterator, MutableSet, overload, override


@dataclass
class LinkedListNode:
    """LinkedListNode to be used for chaining in `ChainedHashSet`."""
    key: int
    next: "LinkedListNode | None" = None

    @override
    def __str__(self) -> str:
        current = self
        vals = []
        while current is not None:
            vals.append(str(current.key))
            current = current.next
        return f"[{', '.join(vals)}]"


class ChainingHashSet(MutableSet[int]):
    """A hash set using chaining as a conflict resolving strategy."""

    @overload
    def __init__(self, table_size: int = 10) -> None:
        """Initializes the hash set."""

    @overload
    def __init__(self, hash_table: list[LinkedListNode | None], /, size: int) -> None:
        """Initializes the hash set using a pre-initialized hash table.

        Used for testing.
        """

    def __init__(
            self, table_size: int | list[LinkedListNode | None] = 10, size: int | None = None
    ) -> None:
        if isinstance(table_size, int):
            assert size is None
            self._table: list[LinkedListNode | None] = [None] * table_size
        else:
            assert size is not None
            self._table = table_size

        self._table_size = len(self._table)
        self._size = size or 0

    def custom_hash(self, value: int) -> int:
        """Calculates the hash of the given value applicable for this hash set."""
        return value % self._table_size

    @property
    def container(self) -> list[LinkedListNode | None]:
        """Returns the underlying container this hash set operates on."""
        return self._table

    @override
    def add(self, value: int) -> None:
        """Adds the given element to the set.
        
        Does nothing if the given value is already contained in the set.
        
        Raises:
            TypeError: If the given value isn't an integer.
        """
        if not isinstance(value, int):
            raise TypeError("Can only insert add integers to this hash set.")
        index = self.custom_hash(value)
        current = self._table[index]

        if current is None:
            self._table[index] = LinkedListNode(value)
            self._size += 1
            return

        while True:
            if current.key == value:
                return

            if current.next is None:
                current.next = LinkedListNode(value)
                self._size += 1
                return
            current = current.next

        # If the bucket in which the element should be inserted is not empty, APPEND the value to that bucket.

    @override
    def discard(self, value: int) -> None:
        """Removes the given element from the set if it is present.
        
        Does nothing if the given value isn't contained in the set.
        """
        if not isinstance(value, int):
            return

        index = self.custom_hash(value)
        current = self._table[index]
        previous = None

        while current is not None:
            if current.key == value:
                if previous is None:
                    self._table[index] = current.next
                else:
                    previous.next = current.next

                self._size -= 1
                return

            previous = current
            current = current.next

    @override
    def clear(self) -> None:
        """Remove all elements from the set."""
        self._table = [None] * self._table_size
        self._size = 0

    @override
    def __contains__(self, x: object) -> bool:
        """Returns if the given element is contained in this set."""
        if not isinstance(x, int):
            return False

        index = self.custom_hash(x)
        current = self._table[index]

        while current is not None:
            if current.key == x:
                return True

            current = current.next

        return False

    @override
    def __iter__(self) -> Iterator[int]:
        """Returns an iterator over all elements in this set."""
        ...
        # Explanations
        # An iterator is used such that we can do `for x in my_chaining_hash_set: ...`
        # The `yield` statement might be useful to implement this
        #       - what is yield? https://youtu.be/tmeKsb2Fras?si=gan-bMtDWsCEKV5i
        # If you're confused - you can also create a list containing all elements of this hash set
        # and then write `return iter(all_elements)`
        for bucket in self._table:
            current = bucket

            while current is not None:
                yield current.key
                current = current.next
    @override
    def __len__(self) -> int:
        """Returns the number of elements stored in this set."""
        return self._size

    @override
    def __repr__(self) -> str:
        parts = []
        for hash_value, node in enumerate(self._table):
            if node is not None:
                parts.append(f"{hash_value}: {node!s}")
        return f"{self.__class__.__name__}({{{', '.join(parts)}}})"
