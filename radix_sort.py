"""Algorithms and Data Structures 1 AI - Sorting (Radix Sort)."""

from dataclasses import dataclass, field
import itertools

def get_num_digits(num: int, base: int = 10) -> int:
    """Returns the number of digits of `num` in `base` base."""
    if base <= 1:
        raise ValueError("The base of a number must be at least 2.")
    
    num_digits = 1
    while base**num_digits <= num:
        num_digits += 1
    return num_digits

def merge(lists: list[list[int]]) -> list[int]:
    """Merges multiple lists into a single list by concatenating one after another."""
    # Note: This operation is also sometimes called 'flattening' or 'chaining'.
    return list(itertools.chain.from_iterable(lists))


def get_digit(num: int, digit: int, base: int = 10) -> int:
    """Converts the given number into `base` and returns the `digit`'th digit from the right.

    Args:
        num (int): The number to get the digit from.
        digit (int): What digit to get.
        base (int, optional): The base of `num`. Defaults to 10.

    Raises:
        TypeError: If `num`, `digit` or `base` are not integers.
        ValueError: If `num < 0` or `base < 2`.
        IndexError: If `digit < 0`.
        
    Returns:
        int: A number between [0, base - 1]. The `digit`'th digit from the right.

    Examples:
        `get_digit(123, 0) == 3`
        `get_digit(1018, 1, 16) == 15       # Note that 1018 == 0x3FA and 0xF == 15`
    """
    if not isinstance(num,int):
        raise TypeError
    if not isinstance(digit,int):
        raise TypeError
    if not isinstance(base,int):
        raise TypeError
    if num < 0:
        raise ValueError
    if base < 2:
        raise ValueError
    if digit < 0:
        raise IndexError

    if base != 10:
        return (num//(base ** digit)) % base

    # This approach of converting the number to a string only really works for base 10
    # TODO: find a general approach usable for all ba
    num_as_str = str(num)
    if digit >= len(num_as_str):
        return 0
    return int(num_as_str[-1 - digit])

@dataclass
class RadixSortResult:
    """The return type of `radix_sort`
    
    Attributes:
        sorted_array (list[int]): The sorted array.
        bucket_list_history (list[list[list[int]]]):
              |-------- list of bucket lists (length should be the max number of digits)
              |    |------------------------- list of buckets (length should be `base`)
              |    |    |------------------------------------- list of elements in one bucket
              v    v    v
            list[list[list[int]]]
    """

    sorted_array: list[int] = field(default_factory=list)
    bucket_list_history: list[list[list[int]]] = field(default_factory=list)

    def add_bucket_list_to_history(self, bucket_list: list[list[int]]):
        """Copy and add the given bucket_list to the bucket_list_history."""
        self.bucket_list_history.append([bucket.copy() for bucket in bucket_list])

def radix_sort(array: list[int], base: int = 10) -> RadixSortResult:
    """Sorts the given array of non-negative integers in ascending order using radix sort.

    Args:
        array (list[int]): An array of non-negative integers.
        base (int, optional): The base ('m' in the lecture slides) of the radix sort. \
            This is also the number of buckets that are used. Defaults to 10.

    Raises:
        TypeError: If array is not a list or base/any element in array are not integers.
        ValueError: If `base < 2` or any value in `array[i] < 0`.

    Returns:
        RadixSortResult: A dataclass containing the sorted array as well as a history of the bucket lists as they were during the sorting process.
    """
    result = RadixSortResult()
    # TODO: implement
    # Use a list of lists to store the buckets and their content
    # At the end of every sorting iteration (when all list elements are assigned to buckets)
    # call result.add_bucket_list_to_history(bucket_list)
    # At the end of sorting make sure to assign the sorted array to result.sorted_array.

    # First implement this function just using base 10.
    # then extent the function `get_digit` to work with other bases than just 10 and
    # use it to extend this function
    # Note that the base for RadixSort is equivalent to the number of buckets
    if not isinstance(array,list):
        raise TypeError
    if not isinstance(base,int):
        raise TypeError

    if base < 2:
        raise ValueError

    for number in array:
        if not isinstance(number,int):
            raise TypeError
        if number < 0:
            raise ValueError

    if len(array) == 0:
        result.sorted_array = []
        return result

    current_array = array.copy()
    max_digits = get_num_digits(max(current_array),base)

    for digit in range(max_digits):
        bucket_list = [[] for _ in range(base)]

        for number in current_array:
            bucket_index = get_digit(number,digit,base)
            bucket_list[bucket_index].append(number)

        result.add_bucket_list_to_history(bucket_list)
        current_array = merge(bucket_list)

    result.sorted_array = current_array
    return result