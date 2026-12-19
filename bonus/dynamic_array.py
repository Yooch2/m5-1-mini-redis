"""동적 배열 (보너스 1).

파이썬 list 가 안에서 하는 일을 손으로 다시 만든 것이다.
칸이 정해진 배열을 미리 잡아 두고, 다 차면 두 배짜리를 새로 만들어 옮긴다.
해시맵의 버킷 넓히기와 같은 일을 배열에서 한 번 더 하는 셈이라,
"왜 넓히기가 필요한가" 가 같은 모양으로 보인다.

칸 자체는 `[None] * n` 으로만 만들고 읽고 쓰는 것은 인덱스 접근뿐이다.
list 의 append·pop 을 쓰면 직접 구현하는 의미가 없어서다.

    python3 bonus/dynamic_array.py
"""

INITIAL_CAPACITY = 4


class DynamicArray:
    """끝에 붙이고 끝에서 꺼내고 가운데를 바꿀 수 있는 배열."""

    def __init__(self, capacity=INITIAL_CAPACITY):
        if capacity < 1:
            raise ValueError("칸은 최소 하나는 있어야 한다")
        self._slots = [None] * capacity
        self._size = 0

    def __len__(self):
        return self._size

    @property
    def capacity(self):
        """잡아 둔 칸 수. 이 가운데 앞에서 `len()` 개만 쓰고 있다."""
        return len(self._slots)

    def _check_index(self, index):
        if index < 0 or index >= self._size:
            raise IndexError(f"{index} 는 0 ~ {self._size - 1} 밖이다")

    # ------------------------------------------------------------------
    # 읽기와 바꾸기
    # ------------------------------------------------------------------
    def get(self, index):
        """index 번째 값. 칸을 바로 짚으므로 O(1)."""
        self._check_index(index)
        return self._slots[index]

    def set(self, index, value):
        """index 번째 값을 바꾼다. 크기는 변하지 않는다. O(1)."""
        self._check_index(index)
        self._slots[index] = value

    # ------------------------------------------------------------------
    # 더하기와 꺼내기
    # ------------------------------------------------------------------
    def append(self, value):
        """끝에 값을 더한다. 칸이 모자라면 먼저 넓힌다.

        넓히는 그 한 번만 O(n)이고 보통은 O(1)이다.
        """
        if self._size == len(self._slots):
            self._grow()
        self._slots[self._size] = value
        self._size += 1

    def pop(self):
        """끝에서 값을 꺼낸다. O(1).

        꺼낸 칸을 None 으로 되돌려 둔다. 값을 가리킨 채로 두면 배열이
        살아 있는 동안 그 값도 메모리에 남는다.
        """
        if self._size == 0:
            raise IndexError("빈 배열에서는 꺼낼 수 없다")
        self._size -= 1
        value = self._slots[self._size]
        self._slots[self._size] = None
        return value

    def _grow(self):
        """칸을 두 배로 늘리고 쓰던 값을 앞에서부터 옮긴다. O(n).

        배열은 칸이 이어져 있어야 인덱스로 바로 짚을 수 있다. 그래서
        "뒤에 조금 더 붙이기" 가 안 되고, 두 배짜리를 새로 잡아 통째로 옮긴다.
        두 배씩 늘리면 다음 넓히기까지 그만큼 더 많이 넣을 수 있어서,
        넓히는 비용을 그 사이 삽입들에 나눠 붙이면 삽입 한 번당 상수가 된다.
        한 칸씩 늘리면 삽입마다 전부 옮겨야 해서 O(n)이 된다.
        """
        bigger = [None] * (len(self._slots) * 2)
        for i in range(self._size):
            bigger[i] = self._slots[i]
        self._slots = bigger

    def to_list(self):
        """쓰고 있는 부분만 모아 돌려준다. 눈으로 볼 때 쓴다."""
        values = []
        for i in range(self._size):
            values.append(self._slots[i])
        return values


def demo():
    array = DynamicArray()
    print(f"처음: 크기 {len(array)} · 칸 {array.capacity}")

    print()
    print("끝에 하나씩 더하기")
    for i in range(1, 10):
        before = array.capacity
        array.append(i * 10)
        mark = f"  ← 칸을 {before} 에서 {array.capacity} 로 넓힘" if array.capacity != before else ""
        print(f"  {i}번째 더함: 크기 {len(array)} · 칸 {array.capacity}{mark}")

    print()
    print(f"내용: {array.to_list()}")
    print(f"3번째 값 읽기: {array.get(3)}")
    array.set(3, 999)
    print(f"3번째 값을 999 로 바꾼 뒤: {array.to_list()}")
    print(f"바꾼 뒤 크기 {len(array)} · 칸 {array.capacity} (바꾸기는 크기를 건드리지 않는다)")

    print()
    print("끝에서 꺼내기")
    for _ in range(3):
        taken = array.pop()
        print(f"  꺼낸 값 {taken}: 크기 {len(array)} · 칸 {array.capacity}")
    print(f"내용: {array.to_list()}")
    print("  (꺼내도 칸은 줄이지 않는다. 줄이는 절차는 미션 요구가 아니라 만들지 않았다)")

    print()
    print("범위 밖을 건드리면")
    for index in [len(array), -1]:
        try:
            array.get(index)
        except IndexError as error:
            print(f"  get({index}) → IndexError: {error}")
    empty = DynamicArray()
    try:
        empty.pop()
    except IndexError as error:
        print(f"  빈 배열에서 pop() → IndexError: {error}")

    # 자가 점검
    check = DynamicArray(capacity=1)
    for i in range(100):
        check.append(i)
    assert len(check) == 100
    assert check.capacity == 128, check.capacity
    assert check.to_list() == list(range(100))
    assert check.get(99) == 99
    check.set(0, "바뀜")
    assert check.get(0) == "바뀜"
    for i in range(99, 0, -1):
        assert check.pop() == i
    assert len(check) == 1
    print()
    print("자가 점검 통과: 1칸에서 시작해 100개를 넣으면 칸이 128, 꺼낸 순서도 역순")


if __name__ == "__main__":
    demo()
