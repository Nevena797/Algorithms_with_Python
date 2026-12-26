"""Unit tests for Algorithms and Data Structures 2 AI - Hashing (ChainedHashSet)."""

import random
import sys
import time

import pytest
from chaining_hash_set import ChainingHashSet, LinkedListNode

try:
    from conftest import points, course, assignment  # type: ignore
    course("Algorithms and Data Structures 2")
    assignment("Hashing (Chaining)")
except ImportError:
    def points(points: float): 
        return lambda function: function

@points(0)
def test_python_version():
    assert sys.version_info >= (3, 13), \
        f"Python version is too low. Required >=3.13, your version: {sys.version_info.major}.{sys.version_info.minor}"

@points(0.5)
def test_custom_hash():
    hash_set = ChainingHashSet(10)
    
    start_time = time.time()

    assert hash_set.custom_hash(12) == 2
    assert hash_set.custom_hash(32) == 2
    assert hash_set.custom_hash(2) == 2
    assert hash_set.custom_hash(0) == 0
    assert hash_set.custom_hash(9) == 9
    assert hash_set.custom_hash(4) == 4
    assert hash_set.custom_hash(44) == 4
    assert hash_set.custom_hash(124) == 4
    assert hash_set.custom_hash(442) == 2
    assert hash_set.custom_hash(107488342) == 2
    runtime = time.time() - start_time
    assert runtime < 0.01, "Hash function must have (near) constant runtime."
    assert hash_set.custom_hash(987459872345987234598273405813204123481231209812) == 2

    assert hash_set.custom_hash(192384798721349879879487293874981798749842938740) == 0
    hash_set = ChainingHashSet(16)

    assert hash_set.custom_hash(0x0af01238) == 8
    assert hash_set.custom_hash(0x12438af) == 15
    assert hash_set.custom_hash(0xfa0df8492) == 2
    assert hash_set.custom_hash(0x19857918139487afab48987332daaaaa898ffff8123493841987) == 7
    
    hash_set = ChainingHashSet(1234)

    assert hash_set.custom_hash(1234) == 0
    assert hash_set.custom_hash(1233) == 1233
    assert hash_set.custom_hash(1235) == 1
    assert hash_set.custom_hash(0x98098102983fabef982148f8a897192347837498759827347988afb1) == 1057

@points(0.5)
def test_add_without_hashing_nor_chaining(hash_table_1):
    hash_set = ChainingHashSet()

    hash_set.add(3)
    hash_set.add(5)
    hash_set.add(4)
    hash_set.add(8)
    hash_set.add(0)

    assert hash_set.container == hash_table_1[0]

@points(0.5)
def test_add_without_chaining(hash_table_2):
    hash_set = ChainingHashSet()

    hash_set.add(14)
    hash_set.add(98)
    hash_set.add(12)
    hash_set.add(5)
    hash_set.add(987)
    hash_set.add(10)

    assert hash_set.container == hash_table_2[0]

@points(1)
def test_add_with_chaining(hash_table_3):
    hash_set = ChainingHashSet(5)

    hash_set.add(94)
    hash_set.add(13)
    hash_set.add(144)
    hash_set.add(93)
    hash_set.add(100)
    hash_set.add(0)
    hash_set.add(4)
    hash_set.add(5)

    assert hash_set.container == hash_table_3[0]

@points(0.5)
def test_contains_without_hashing_nor_chaining(hash_table_1):

    hash_set = ChainingHashSet(*hash_table_1)

    assert 0 in hash_set
    assert 1 not in hash_set
    assert 2 not in hash_set
    assert 3 in hash_set
    assert 4 in hash_set
    assert 5 in hash_set
    assert 6 not in hash_set
    assert 7 not in hash_set
    assert 8 in hash_set
    assert 9 not in hash_set

@points(0.5)
def test_contains_without_chaining(hash_table_2):
    hash_set = ChainingHashSet(*hash_table_2)

    assert 4 not in hash_set
    assert 14 in hash_set
    assert 144 not in hash_set
    assert 0 not in hash_set
    assert 10 in hash_set
    assert 987 in hash_set
    assert 986 not in hash_set
    assert 6 not in hash_set
    assert 55 not in hash_set
    assert 5 in hash_set

@points(1)
def test_contains_with_chaining(hash_table_3):
    hash_set = ChainingHashSet(*hash_table_3)

    assert 0 in hash_set
    assert 10 not in hash_set
    assert 100 in hash_set
    assert 3 not in hash_set
    assert 13 in hash_set
    assert 33 not in hash_set
    assert 93 in hash_set
    assert 5 in hash_set
    assert 555 not in hash_set
    assert 4 in hash_set

@points(0.5)
def test_discard_without_hashing_nor_chaining(hash_table_1):
    expected = list(hash_table_1[0])
    hash_set = ChainingHashSet(*hash_table_1)

    hash_set.discard(0)
    expected[0] = None
    assert hash_set.container == expected

    hash_set.discard(1)
    assert hash_set.container == expected
    hash_set.discard(0)
    assert hash_set.container == expected

    hash_set.discard(3)
    hash_set.discard(8)
    expected[3] = expected[8] = None
    assert hash_set.container == expected

@points(0.5)
def test_discard_without_chaining(hash_table_2):
    expected = list(hash_table_2[0])
    hash_set = ChainingHashSet(*hash_table_2)

    hash_set.discard(0)
    hash_set.discard(2)
    hash_set.discard(87)
    assert hash_set.container == expected

    hash_set.discard(12)
    expected[2] = None
    assert hash_set.container == expected

    hash_set.discard(987)
    hash_set.discard(14)
    hash_set.discard(5)
    hash_set.discard(12)

    expected[7] = expected[4] = expected[5] = None
    assert hash_set.container == expected

@points(1)
def test_discard_with_chaining(hash_table_3):
    expected = list(hash_table_3[0])
    hash_set = ChainingHashSet(*hash_table_3)

    hash_set.discard(10)
    hash_set.discard(3)
    assert hash_set.container == expected

    hash_set.discard(93)
    expected[3].next = None
    assert hash_set.container == expected

    hash_set.discard(13)
    expected[3] = None
    assert hash_set.container == expected

    hash_set.discard(94)
    expected[4] = expected[4].next
    assert hash_set.container == expected

    hash_set.discard(0)
    expected[0].next = expected[0].next.next # type: ignore
    assert hash_set.container == expected

    hash_set.discard(5)
    hash_set.discard(100)
    hash_set.discard(4)
    hash_set.discard(144)
    assert hash_set.container == [None] * 5

@points(0.5)
def test_len_with_chaining(hash_table_3):
    initial_length = hash_table_3[1]
    hash_set = ChainingHashSet(*hash_table_3)

    assert len(hash_set) == initial_length

    hash_set.add(11)
    assert len(hash_set) == initial_length + 1

    hash_set.discard(100)
    hash_set.add(1)
    assert len(hash_set) == initial_length + 1

    hash_set.add(0)
    assert len(hash_set) == initial_length + 1

    hash_set.discard(0)
    assert len(hash_set) == initial_length

    hash_set.discard(0)
    assert len(hash_set) == initial_length

    hash_set.discard(100)
    hash_set.discard(5)
    assert len(hash_set) == initial_length - 1

    hash_set.add(0)
    assert len(hash_set) == initial_length

@points(0.5)
def test_clear(hash_table_1, hash_table_2, hash_table_3):

    hash_set = ChainingHashSet(*hash_table_1)
    hash_set.clear()
    assert hash_set.container == [None] * 10
    assert len(hash_set) == 0

    hash_set = ChainingHashSet(*hash_table_2)
    hash_set.clear()
    assert hash_set.container == [None] * 10
    assert len(hash_set) == 0

    hash_set = ChainingHashSet(*hash_table_3)
    hash_set.clear()
    assert hash_set.container == [None] * 5
    assert len(hash_set) == 0

@points(0.5)
def test_iter_without_chaining(hash_table_1, hash_table_2):
    hash_set = ChainingHashSet(*hash_table_1)

    expected = {0, 3, 4, 5, 8}

    for value in hash_set:
        assert value in expected
        expected.remove(value)
    
    assert len(expected) == 0

    hash_set = ChainingHashSet(*hash_table_2)
    expected = {10, 12, 14, 5, 987, 98}

    for value in hash_set:
        assert value in expected
        expected.remove(value)
    
    assert len(expected) == 0

@points(0.5)
def test_iter_with_chaining(hash_table_3):
    hash_set = ChainingHashSet(*hash_table_3)
    expected = {
        100, 0, 5, 13, 93, 94, 144, 4
    }

    for value in hash_set:
        assert value in expected
        expected.remove(value)
    
    assert len(expected) == 0


@points(1.5)
def test_runtime_and_len():
    rng = random.Random(42)
    expected = set()
    operations = 25_000
    hash_set = ChainingHashSet(10_000)
    
    start_time = time.time()
    for _ in range(operations):
        new_element = rng.randint(0, 50_000)
        hash_set.add(new_element)
        expected.add(new_element)
        assert len(hash_set) == len(expected)

        element = rng.randint(0, 50_000)
        hash_set.discard(element)
        expected.discard(element)
        assert len(hash_set) == len(expected)


    runtime = time.time() - start_time
    # since ChainingHashSet inherits from MutableSet we can compare like this
    assert expected == hash_set
    assert runtime < 2,\
        "The implementation is too slow. The complexity should be O(1) on avg per insert/remove. "\
        "Note: The sample solution runs in 0.05 seconds. Your PC won't be 40 times as slow."




@pytest.fixture
def hash_table_1() -> tuple[list[LinkedListNode | None], int]:
    return [
        LinkedListNode(0), None, None, LinkedListNode(3), LinkedListNode(4), 
        LinkedListNode(5), None, None, LinkedListNode(8), None, 
    ], 5

@pytest.fixture
def hash_table_2() -> tuple[list[LinkedListNode | None], int]:
    return [
        LinkedListNode(10), None, LinkedListNode(12), None, LinkedListNode(14),
        LinkedListNode(5), None, LinkedListNode(987), LinkedListNode(98), None    
    ], 6

@pytest.fixture
def hash_table_3() -> tuple[list[LinkedListNode | None], int]:
    return [
        LinkedListNode(100, LinkedListNode(0, LinkedListNode(5))), None, None,
        LinkedListNode(13, LinkedListNode(93)), 
        LinkedListNode(94, LinkedListNode(144, LinkedListNode(4)))
    ], 8


@pytest.fixture(autouse=True)
def check_linked_list_node_tampering():

    msg = "Tampering with LinkedListNode.__eq__ detected"
    assert LinkedListNode(3) != LinkedListNode(4), msg
    assert LinkedListNode(3, LinkedListNode(3)) != LinkedListNode(3), msg
    assert LinkedListNode(3) != None, msg
    assert LinkedListNode(3, LinkedListNode(3)) != LinkedListNode(3, LinkedListNode(4)), msg
    assert LinkedListNode(3) == LinkedListNode(3), msg
    assert LinkedListNode(3, LinkedListNode(3)) == LinkedListNode(3, LinkedListNode(3)), msg


if __name__ == "__main__":
    try:
        import pytest_timeout

        pytest_timeout_installed = True
        del sys.modules["pytest_timeout"]
    except ModuleNotFoundError:
        print("Consider installing pytest-timeout to execute all tests even if some test hangs.")
        pytest_timeout_installed = False
    
    if pytest_timeout_installed:
        pytest.main([__file__, "-rA", "--timeout=2"])
    else:
        pytest.main([__file__, "-rA"])


