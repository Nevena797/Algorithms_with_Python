"""Algorithms and Data Structures 1 AI - Sorting (Heap Sort)."""


def make_heap(container: list[int]):
    """Rearranges the elements in `container` in such a way that they form a heap."""

    def down_heap(heap: list[int], index: int, heap_size: int):
        while 2 * index + 1 < heap_size:
            left = 2 * index + 1
            right = 2 * index + 2

            bigger_child = left

            if right < heap_size and heap[right] > heap[left]:
                bigger_child = right

            if heap[index] >= heap[bigger_child]:
                break

            heap[index], heap[bigger_child] = heap[bigger_child], heap[index]
            index = bigger_child

    n = len(container)
    for i in range(n // 2 - 1, -1, -1):
        down_heap(container, i, n)


def pop_heap(heap: list[int], heap_size: int):
    """Shortens the heap by one and moves the biggest element to `heap_size - 1`.

    Rearranges the elements in the heap `heap` in such a way that the part considered the heap
    is shortened by one: The element with the hightest value is moved to `heap_size - 1`.
    """
    if heap_size <= 1:
        return
    heap[0], heap[heap_size - 1] = heap[heap_size - 1], heap[0]
    index = 0

    while 2 * index + 1 < heap_size - 1:

        left = 2 * index + 1
        right = 2 * index + 2

        bigger_child = left

        if right < heap_size - 1 and heap[right] > heap[left]:
            bigger_child = right

        if heap[index] >= heap[bigger_child]:
            break

        heap[index],heap[bigger_child] = heap[bigger_child], heap[index]

        index = bigger_child

def heap_sort(list_to_sort: list[int]):
    """Sorts the given array using heap sort."""
    make_heap(list_to_sort)

    for heap_size in range(len(list_to_sort), 1, -1):
        pop_heap(list_to_sort, heap_size)


def heap_contains(heap: list[int], element: int) -> bool:
    """Returns whether the given element is contained.
    
    Implement this method exploiting the properties of the heap and 
    don't just search through all elements sequentially.
    """

    def search(index: int) -> bool:
        if index >= len(heap):
            return False
        if heap[index] == element:
            return True
        if heap[index] < element:
            return False
        return search(2 * index + 1) or search(2 * index + 2)

    return search(0)
