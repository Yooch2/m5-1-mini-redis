"""이중 연결 리스트의 삭제·이동과 최소 힙의 추출 순서를 눈으로 확인한다.

제출 산출물은 아니고, docs/verification.md 의 출력을 얻는 데 쓴 스크립트다.
"""

from linked_list import LinkedList
from min_heap import MinHeap


def show(label, values):
    print(f"{label}: {' '.join(values)}")


def check_linked_list():
    names = ["A", "B", "C", "D"]
    chain = LinkedList()
    handles = []
    for name in names:
        handles.append(chain.push_back(name))

    show("처음 앞에서부터", chain.forward())
    show("처음 뒤에서부터", chain.backward())

    # 가운데(B) 를 지운다. 양옆 노드를 서로 잇기만 하므로 O(1)이다.
    chain.remove(handles[1])
    forward_after_remove = chain.forward()
    backward_after_remove = chain.backward()
    show("가운데를 지운 뒤 앞에서부터", forward_after_remove)
    show("가운데를 지운 뒤 뒤에서부터", backward_after_remove)

    # 이제 가운데가 된 C 를 맨 앞으로 옮긴다. 값을 복사하지 않고 노드를 다시 꽂는다.
    chain.move_to_front(handles[2])
    forward_after_move = chain.forward()
    backward_after_move = chain.backward()
    show("맨 앞으로 옮긴 뒤 앞에서부터", forward_after_move)
    show("맨 앞으로 옮긴 뒤 뒤에서부터", backward_after_move)

    remove_ok = forward_after_remove == backward_after_remove[::-1]
    move_ok = forward_after_move == backward_after_move[::-1]
    print(f"양방향이 서로 역순인가: 삭제 뒤 {remove_ok} · 이동 뒤 {move_ok}")
    print(f"노드 개수: {len(chain)}")


def check_min_heap():
    pairs = [(5, "e"), (1, "a"), (9, "x"), (3, "c"), (8, "h")]
    heap = MinHeap()
    for priority, value in pairs:
        heap.push(priority, value)
    print(f"넣은 쌍: {pairs}")
    print(f"넣은 개수: {len(heap)} · 맨 앞: {heap.peek()}")

    drained = []
    while not heap.is_empty():
        drained.append(heap.pop())
    priorities = [str(pair[0]) for pair in drained]
    values = [pair[1] for pair in drained]
    show("힙에서 꺼낸 순서", priorities)
    show("함께 꺼낸 값", values)
    ascending = all(
        drained[i][0] <= drained[i + 1][0] for i in range(len(drained) - 1)
    )
    print(f"우선순위 오름차순인가: {ascending}")


if __name__ == "__main__":
    check_linked_list()
    print()
    check_min_heap()
