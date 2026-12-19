"""세 자료구조와 명령 처리에 대한 회귀 테스트.

표준 unittest 만 쓴다. 저장소 루트에서 아래 명령으로 돌린다.
    python3 test_mini_redis.py
"""

import random
import unittest

from hash_map import HashMap, fnv1a_32
from linked_list import LinkedList
from main import execute, tokenize
from min_heap import MinHeap


class LinkedListTest(unittest.TestCase):
    def build(self, values):
        chain = LinkedList()
        handles = []
        for value in values:
            handles.append(chain.push_back(value))
        return chain, handles

    def test_양끝_삽입과_순회(self):
        chain, _ = self.build(["B", "C"])
        chain.push_front("A")
        chain.push_back("D")
        self.assertEqual(chain.forward(), ["A", "B", "C", "D"])
        self.assertEqual(chain.backward(), ["D", "C", "B", "A"])
        self.assertEqual(len(chain), 4)

    def test_가운데_삭제_후_양방향이_역순(self):
        chain, handles = self.build(["A", "B", "C", "D"])
        chain.remove(handles[1])
        self.assertEqual(chain.forward(), ["A", "C", "D"])
        self.assertEqual(chain.forward(), chain.backward()[::-1])
        self.assertEqual(len(chain), 3)

    def test_맨앞으로_이동_후_양방향이_역순(self):
        chain, handles = self.build(["A", "C", "D"])
        chain.move_to_front(handles[1])
        self.assertEqual(chain.forward(), ["C", "A", "D"])
        self.assertEqual(chain.forward(), chain.backward()[::-1])
        self.assertEqual(len(chain), 3)

    def test_이미_맨앞인_노드를_옮겨도_그대로(self):
        chain, handles = self.build(["A", "B"])
        chain.move_to_front(handles[0])
        self.assertEqual(chain.forward(), ["A", "B"])
        self.assertEqual(len(chain), 2)

    def test_빈_리스트에서_꺼내면_None(self):
        chain = LinkedList()
        self.assertIsNone(chain.pop_front())
        self.assertIsNone(chain.pop_back())
        self.assertTrue(chain.is_empty())

    def test_전부_꺼내고_다시_넣기(self):
        chain, _ = self.build(["A", "B", "C"])
        self.assertEqual(chain.pop_front(), "A")
        self.assertEqual(chain.pop_back(), "C")
        self.assertEqual(chain.forward(), ["B"])
        self.assertEqual(chain.pop_front(), "B")
        self.assertEqual(chain.forward(), [])
        chain.push_back("Z")
        self.assertEqual(chain.forward(), ["Z"])


class HashFunctionTest(unittest.TestCase):
    def test_같은_입력은_같은_값(self):
        self.assertEqual(fnv1a_32("city"), fnv1a_32("city"))

    def test_글자_순서가_다르면_값도_다르다(self):
        self.assertNotEqual(fnv1a_32("ab"), fnv1a_32("ba"))

    def test_32비트를_벗어나지_않는다(self):
        for text in ["", "a", "한글 키", "x" * 500]:
            self.assertTrue(0 <= fnv1a_32(text) <= 0xFFFFFFFF)


class HashMapTest(unittest.TestCase):
    def test_저장과_조회(self):
        store = HashMap()
        store.set("city", "Busan")
        self.assertEqual(store.get("city"), "Busan")
        self.assertIsNone(store.get("town"))

    def test_같은_키를_다시_저장하면_개수_유지(self):
        store = HashMap()
        store.set("city", "Busan")
        store.set("city", "Seoul")
        self.assertEqual(store.get("city"), "Seoul")
        self.assertEqual(len(store), 1)

    def test_삭제(self):
        store = HashMap()
        store.set("city", "Busan")
        self.assertTrue(store.delete("city"))
        self.assertFalse(store.delete("city"))
        self.assertEqual(len(store), 0)
        self.assertIsNone(store.get("city"))

    def test_충돌한_두_키가_모두_조회된다(self):
        store = HashMap()
        store.set("aa", "1")
        store.set("ai", "2")
        self.assertEqual(store.bucket_index("aa"), store.bucket_index("ai"))
        self.assertEqual(store.bucket_length("aa"), 2)
        self.assertEqual(store.get("aa"), "1")
        self.assertEqual(store.get("ai"), "2")
        store.delete("aa")
        self.assertEqual(store.get("ai"), "2")
        self.assertEqual(store.bucket_length("ai"), 1)

    def test_로드_팩터_경계에서만_넓어진다(self):
        store = HashMap()
        for i in range(6):
            store.set(f"k{i}", "v")
        self.assertEqual(store.capacity, 8)
        self.assertAlmostEqual(store.load_factor, 0.75)
        store.set("k6", "v")
        self.assertEqual(store.capacity, 16)

    def test_확장해도_모든_키가_남는다(self):
        store = HashMap()
        pairs = [(f"key{i}", f"value{i}") for i in range(200)]
        for key, value in pairs:
            store.set(key, value)
        self.assertEqual(len(store), 200)
        self.assertGreater(store.capacity, 8)
        for key, value in pairs:
            self.assertEqual(store.get(key), value)
        self.assertEqual(len(store.keys()), 200)

    def test_키_목록에_중복이_없다(self):
        store = HashMap()
        for i in range(50):
            store.set(f"k{i}", "v")
            store.set(f"k{i}", "v2")
        keys = sorted(store.keys())
        self.assertEqual(len(keys), 50)
        self.assertEqual(keys, sorted(set_free_unique(keys)))


def set_free_unique(values):
    """set 을 쓰지 않고 중복을 걸러 낸다 (테스트 보조)."""
    unique = []
    for value in values:
        duplicated = False
        for kept in unique:
            if kept == value:
                duplicated = True
                break
        if not duplicated:
            unique.append(value)
    return unique


class MinHeapTest(unittest.TestCase):
    def test_빈_힙(self):
        heap = MinHeap()
        self.assertIsNone(heap.peek())
        self.assertIsNone(heap.pop())
        self.assertTrue(heap.is_empty())

    def test_오름차순으로_나온다(self):
        heap = MinHeap()
        for priority, value in [(5, "e"), (1, "a"), (9, "x"), (3, "c"), (8, "h")]:
            heap.push(priority, value)
        self.assertEqual(len(heap), 5)
        self.assertEqual(heap.peek(), (1, "a"))
        drained = []
        while not heap.is_empty():
            drained.append(heap.pop())
        self.assertEqual([pair[0] for pair in drained], [1, 3, 5, 8, 9])
        self.assertEqual([pair[1] for pair in drained], ["a", "c", "e", "h", "x"])

    def test_무작위_입력도_정렬되어_나온다(self):
        rng = random.Random(20261220)
        priorities = [rng.randrange(0, 1000) for _ in range(300)]
        heap = MinHeap()
        for priority in priorities:
            heap.push(priority, str(priority))
        drained = []
        while not heap.is_empty():
            drained.append(heap.pop()[0])
        self.assertEqual(drained, sorted(priorities))


class TokenizeTest(unittest.TestCase):
    def test_공백으로_나눈다(self):
        self.assertEqual(tokenize("SET city Busan"), ["SET", "city", "Busan"])
        self.assertEqual(tokenize("   GET   city  "), ["GET", "city"])
        self.assertEqual(tokenize(""), [])

    def test_큰따옴표로_감싼_값은_한_덩어리(self):
        self.assertEqual(tokenize('SET a "two words"'), ["SET", "a", "two words"])
        self.assertEqual(tokenize('SET a ""'), ["SET", "a", ""])

    def test_닫지_않은_따옴표는_줄_끝까지(self):
        self.assertEqual(tokenize('SET a "no end'), ["SET", "a", "no end"])


class CommandTest(unittest.TestCase):
    def setUp(self):
        self.store = HashMap()

    def run_line(self, line):
        return execute(self.store, tokenize(line))

    def test_여섯_명령의_반환_형식(self):
        self.assertEqual(self.run_line("SET city Busan"), "OK")
        self.assertEqual(self.run_line("GET city"), '"Busan"')
        self.assertEqual(self.run_line("GET town"), "(nil)")
        self.assertEqual(self.run_line("EXISTS city"), "(integer) 1")
        self.assertEqual(self.run_line("EXISTS town"), "(integer) 0")
        self.assertEqual(self.run_line("DBSIZE"), "(integer) 1")
        self.assertEqual(self.run_line("KEYS"), '1. "city"')
        self.assertEqual(self.run_line("DEL city"), "(integer) 1")
        self.assertEqual(self.run_line("DEL city"), "(integer) 0")
        self.assertEqual(self.run_line("KEYS"), "(empty array)")

    def test_대소문자를_가리지_않는다(self):
        self.assertEqual(self.run_line("sEt city Busan"), "OK")
        self.assertEqual(self.run_line("get city"), '"Busan"')
        self.assertEqual(self.run_line("dbsize"), "(integer) 1")

    def test_같은_키를_덮어써도_개수는_그대로(self):
        self.run_line("SET city Busan")
        self.run_line("SET city Seoul")
        self.assertEqual(self.run_line("GET city"), '"Seoul"')
        self.assertEqual(self.run_line("DBSIZE"), "(integer) 1")

    def test_모르는_명령어(self):
        self.assertEqual(
            self.run_line("LOOKUP"), "(error) ERR unknown command 'LOOKUP'"
        )
        self.assertEqual(
            self.run_line("lookup x"), "(error) ERR unknown command 'lookup'"
        )

    def test_인자_개수_오류(self):
        wrong = "(error) ERR wrong number of arguments for '%s' command"
        self.assertEqual(self.run_line("SET only"), wrong % "SET")
        self.assertEqual(self.run_line("SET a b c"), wrong % "SET")
        self.assertEqual(self.run_line("GET"), wrong % "GET")
        self.assertEqual(self.run_line("del"), wrong % "del")
        self.assertEqual(self.run_line("EXISTS a b"), wrong % "EXISTS")
        self.assertEqual(self.run_line("DBSIZE extra"), wrong % "DBSIZE")
        self.assertEqual(self.run_line("KEYS extra"), wrong % "KEYS")

    def test_키가_여럿일_때_목록_번호(self):
        for key in ["river", "city", "port"]:
            self.run_line(f"SET {key} x")
        lines = self.run_line("KEYS").split("\n")
        self.assertEqual(len(lines), 3)
        for i in range(3):
            self.assertTrue(lines[i].startswith(f"{i + 1}. \""))


if __name__ == "__main__":
    unittest.main()
