"""덱 (보너스 2).

요구사항 1에서 만든 이중 연결 리스트를 그대로 써서 덱을 세웠다.
양 끝에서 넣고 빼는 일이 이미 O(1) 로 되어 있으니, 덱은 그 가운데
"양 끝만 쓰게" 창구를 좁힌 것에 가깝다. 그래서 코드가 거의 없다.

스택·큐와의 차이와 덱을 고른 이유는 docs/bonus.md 에 적었다.

    python3 bonus/deque.py
"""

import os
import sys

# 이 파일은 bonus/ 안에 있어서, 루트의 linked_list 를 찾으려면 경로를 한 칸 올려 준다.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from linked_list import LinkedList  # noqa: E402


class Deque:
    """양쪽 끝에서 넣고 뺄 수 있는 줄. 모든 끝 연산이 O(1)."""

    def __init__(self):
        self._items = LinkedList()

    def __len__(self):
        return len(self._items)

    def is_empty(self):
        return self._items.is_empty()

    def push_front(self, value):
        """앞쪽에 넣는다."""
        self._items.push_front(value)

    def push_back(self, value):
        """뒤쪽에 넣는다."""
        self._items.push_back(value)

    def pop_front(self):
        """앞쪽에서 뺀다. 비었으면 IndexError."""
        if self._items.is_empty():
            raise IndexError("빈 덱에서는 뺄 수 없다")
        return self._items.pop_front()

    def pop_back(self):
        """뒤쪽에서 뺀다. 비었으면 IndexError."""
        if self._items.is_empty():
            raise IndexError("빈 덱에서는 뺄 수 없다")
        return self._items.pop_back()

    def peek_front(self):
        """앞쪽 값을 보기만 한다. 비었으면 None."""
        values = self._items.forward()
        if len(values) == 0:
            return None
        return values[0]

    def peek_back(self):
        """뒤쪽 값을 보기만 한다. 비었으면 None."""
        values = self._items.backward()
        if len(values) == 0:
            return None
        return values[0]

    def to_list(self):
        """앞에서 뒤 순서로 값을 모아 돌려준다."""
        return self._items.forward()


def demo():
    print("덱은 양쪽 끝을 다 쓴다")
    deque = Deque()
    deque.push_back("B")
    deque.push_back("C")
    deque.push_front("A")
    deque.push_back("D")
    print(f"  앞에 A, 뒤에 B·C·D 를 넣은 뒤: {deque.to_list()}")
    print(f"  앞쪽 값 {deque.peek_front()} · 뒤쪽 값 {deque.peek_back()} · 개수 {len(deque)}")
    print(f"  앞에서 뺀 값 {deque.pop_front()} · 뒤에서 뺀 값 {deque.pop_back()}")
    print(f"  남은 것: {deque.to_list()}")

    print()
    print("한쪽 끝만 쓰면 스택이 된다 (넣은 반대 순서로 나온다)")
    stack = Deque()
    for value in ["A", "B", "C"]:
        stack.push_back(value)
    print(f"  A·B·C 를 뒤로 넣고: {stack.to_list()}")
    taken = []
    while not stack.is_empty():
        taken.append(stack.pop_back())
    print(f"  뒤에서만 빼면: {taken}")

    print()
    print("넣는 끝과 빼는 끝을 달리하면 큐가 된다 (넣은 순서대로 나온다)")
    queue = Deque()
    for value in ["A", "B", "C"]:
        queue.push_back(value)
    print(f"  A·B·C 를 뒤로 넣고: {queue.to_list()}")
    taken = []
    while not queue.is_empty():
        taken.append(queue.pop_front())
    print(f"  앞에서만 빼면: {taken}")

    print()
    print("빈 덱에서 빼면")
    empty = Deque()
    for name in ["pop_front", "pop_back"]:
        try:
            getattr(empty, name)()
        except IndexError as error:
            print(f"  {name}() → IndexError: {error}")
    print(f"  peek_front() → {empty.peek_front()} · peek_back() → {empty.peek_back()}")

    # 자가 점검
    check = Deque()
    for i in range(50):
        check.push_back(i)
        check.push_front(-i)
    assert len(check) == 100
    assert check.peek_front() == -49
    assert check.peek_back() == 49
    front_order = []
    while not check.is_empty():
        front_order.append(check.pop_front())
    # i=0 일 때 push_back(0) 과 push_front(-0) 이 둘 다 0 이라 0 이 두 번 들어간다
    expected = list(range(-49, 0)) + [0, 0] + list(range(1, 50))
    assert front_order == expected, front_order[:5]
    print()
    print("자가 점검 통과: 양쪽에서 50개씩 넣고 앞에서 전부 뺀 순서가 예상과 같음")


if __name__ == "__main__":
    demo()
