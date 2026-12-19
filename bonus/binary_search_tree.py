"""이진 탐색 트리 (보너스 4).

"왼쪽은 나보다 작고 오른쪽은 나보다 크다" 를 모든 노드가 지키는 트리다.
그 약속 하나로 탐색할 때마다 한쪽 가지를 통째로 버릴 수 있고,
중위로 읽으면 정렬된 순서가 그냥 나온다.

순회 네 가지는 보너스 3의 BinaryTree 를 물려받아 그대로 쓴다.

    python3 bonus/binary_search_tree.py
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from binary_tree import BinaryTree, TreeNode  # noqa: E402


class BinarySearchTree(BinaryTree):
    """값을 크기 순서대로 자리 잡게 넣는 이진 트리."""

    def insert(self, value):
        """값을 넣는다. 이미 있으면 넣지 않고 False.

        뿌리에서 시작해 작으면 왼쪽, 크면 오른쪽으로 내려가다
        빈자리를 만나면 거기 단다. 내려간 횟수가 곧 비교 횟수다.
        같은 값을 또 넣지 않기로 한 것은 저장소의 키처럼 쓰려는 것이고,
        중복을 허용하려면 한쪽을 "같거나 큰" 쪽으로 정해 두면 된다.
        """
        if self.root is None:
            self.root = TreeNode(value)
            return True
        cursor = self.root
        while True:
            if value == cursor.value:
                return False
            if value < cursor.value:
                if cursor.left is None:
                    cursor.left = TreeNode(value)
                    return True
                cursor = cursor.left
            else:
                if cursor.right is None:
                    cursor.right = TreeNode(value)
                    return True
                cursor = cursor.right

    def search_path(self, value):
        """값을 찾아 내려가며 거친 노드 값을 순서대로 모은다.

        길이가 곧 비교 횟수다. 찾지 못하면 마지막 값은 찾던 값이 아니다.
        """
        path = []
        cursor = self.root
        while cursor is not None:
            path.append(cursor.value)
            if value == cursor.value:
                return path
            cursor = cursor.left if value < cursor.value else cursor.right
        return path

    def search(self, value):
        """값이 있으면 True."""
        path = self.search_path(value)
        return len(path) > 0 and path[len(path) - 1] == value

    def delete(self, value):
        """값을 지운다. 지웠으면 True, 없던 값이면 False.

        세 경우로 갈린다.
          - 자식이 없으면 부모의 그 자리를 비운다.
          - 자식이 하나면 그 자식을 자기 자리로 끌어올린다.
          - 자식이 둘이면 오른쪽 가지에서 가장 작은 값(중위 후계자)을
            가져와 덮어쓰고, 그 후계자를 대신 지운다. 후계자는 왼쪽 자식이
            없는 노드라 위 두 경우로 떨어진다. 후계자를 고르는 이유는
            "나보다 큰 것 중 가장 작은 값" 이라야 좌우 약속이 그대로 유지되기 때문이다.
        """
        parent = None
        cursor = self.root
        while cursor is not None and cursor.value != value:
            parent = cursor
            cursor = cursor.left if value < cursor.value else cursor.right
        if cursor is None:
            return False

        if cursor.left is not None and cursor.right is not None:
            successor_parent = cursor
            successor = cursor.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            cursor.value = successor.value
            cursor = successor
            parent = successor_parent

        child = cursor.left if cursor.left is not None else cursor.right
        if parent is None:
            self.root = child
        elif parent.left is cursor:
            parent.left = child
        else:
            parent.right = child
        return True

    def render(self):
        """트리를 옆으로 눕혀 그린다. 오른쪽 가지가 위, 왼쪽 가지가 아래."""
        lines = []
        self._render(self.root, 0, lines)
        return "\n".join(lines)

    def _render(self, node, depth, lines):
        if node is None:
            return
        self._render(node.right, depth + 1, lines)
        lines.append("    " * depth + str(node.value))
        self._render(node.left, depth + 1, lines)


def build(values):
    tree = BinarySearchTree()
    for value in values:
        tree.insert(value)
    return tree


def demo():
    balanced_order = [7, 3, 11, 1, 5, 9, 13]
    tree = build(balanced_order)
    print(f"넣은 순서: {balanced_order}")
    print("트리 모양 (옆으로 누움, 위가 오른쪽 가지)")
    print(tree.render())
    print(f"  중위 순회: {tree.inorder()}  ← 정렬된 순서")
    print(f"  레벨 순회: {tree.levelorder()}")
    print(f"  높이: {tree.height()}")

    print()
    print("같은 값을 오름차순으로 넣으면 모양이 달라진다")
    skewed = build(sorted(balanced_order))
    print(f"넣은 순서: {sorted(balanced_order)}")
    print(skewed.render())
    print(f"  중위 순회: {skewed.inorder()}  ← 모양이 달라도 정렬 결과는 같다")
    print(f"  높이: {skewed.height()} (노드 {len(skewed.inorder())}개)")
    print("  → 미리 정렬된 순서로 넣으면 한쪽으로만 자라 사실상 연결 리스트가 된다.")

    print()
    print("모양이 탐색 비용을 가른다")
    for label, target in [("균형 잡힌 쪽", tree), ("치우친 쪽", skewed)]:
        path = target.search_path(13)
        print(f"  {label}: 13 을 찾는 경로 {path} → 비교 {len(path)}번")
    print(f"  없는 값 6 을 찾는 경로 (균형 잡힌 쪽): {tree.search_path(6)}")
    print(f"  search(13) → {tree.search(13)} · search(6) → {tree.search(6)}")

    print()
    print("삭제 세 경우")
    work = build(balanced_order)
    work.insert(10)  # 9 < 10 < 11 이라 9 의 오른쪽 자식이 된다 → 9 가 자식 하나짜리
    print(f"  시작: {work.inorder()}  (9 에 자식 10 을 달아 둔 상태)")
    work.delete(1)
    print(f"  자식 없는 1 을 지운 뒤    : {work.inorder()}")
    work.delete(9)
    print(f"  자식 하나인 9 를 지운 뒤  : {work.inorder()}  (10 이 9 자리로 올라옴)")
    work.delete(7)
    print(f"  자식 둘인 뿌리 7 을 지운 뒤: {work.inorder()}  (9 가 없으니 후계자는 10)")
    print("  뿌리를 지운 뒤 모양")
    print(work.render())
    print(f"  중위가 여전히 정렬인가: {work.inorder() == sorted(work.inorder())}")
    print(f"  없는 값 삭제: delete(99) → {work.delete(99)}")
    print(f"  같은 값 다시 넣기: insert(3) → {work.insert(3)} (이미 있음)")

    # 자가 점검: 무작위로 넣고 지워도 중위는 늘 정렬이어야 한다
    rng = random.Random(20261220)
    values = []
    tree_check = BinarySearchTree()
    for _ in range(300):
        value = rng.randrange(0, 1000)
        if tree_check.insert(value):
            values.append(value)
    assert tree_check.inorder() == sorted(values)
    for value in values[:150]:
        assert tree_check.delete(value) is True
        assert tree_check.search(value) is False
    remaining = sorted(values[150:])
    assert tree_check.inorder() == remaining
    for value in remaining:
        assert tree_check.search(value) is True
    while len(remaining) > 0:
        tree_check.delete(remaining[0])
        remaining = remaining[1:]
    assert tree_check.inorder() == []
    assert tree_check.root is None
    print()
    print("자가 점검 통과: 무작위 300개를 넣고 절반씩 지워도 중위 순회가 늘 정렬")


if __name__ == "__main__":
    demo()
