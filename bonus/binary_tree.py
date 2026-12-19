"""이진 트리와 순회 네 가지 (보너스 3).

자식이 둘뿐인 트리를 노드로 엮고, 전위·중위·후위·레벨 순서로 읽는다.
레벨 순회에는 큐가 필요해서 보너스 2에서 만든 덱을 그대로 썼다.

맨 끝에서는 이 트리와 요구사항 3의 최소 힙을 나란히 놓고,
힙의 저장 배열이 곧 완전 이진 트리의 레벨 순회라는 것을 확인한다.

    python3 bonus/binary_tree.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from min_heap import MinHeap  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from deque import Deque  # noqa: E402


class TreeNode:
    """값 하나와 왼쪽·오른쪽 자식을 가리키는 참조."""

    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class BinaryTree:
    """뿌리 노드 하나를 들고 네 가지 순서로 읽어 주는 이진 트리."""

    def __init__(self, root=None):
        self.root = root

    # ------------------------------------------------------------------
    # 깊이 우선 세 가지. 뿌리를 언제 담느냐만 다르다.
    # ------------------------------------------------------------------
    def preorder(self):
        """전위: 뿌리 → 왼쪽 → 오른쪽. 트리 모양을 그대로 받아 적을 때 쓴다."""
        collected = []
        self._preorder(self.root, collected)
        return collected

    def _preorder(self, node, collected):
        if node is None:
            return
        collected.append(node.value)
        self._preorder(node.left, collected)
        self._preorder(node.right, collected)

    def inorder(self):
        """중위: 왼쪽 → 뿌리 → 오른쪽. 탐색 트리에서는 이게 정렬된 순서가 된다."""
        collected = []
        self._inorder(self.root, collected)
        return collected

    def _inorder(self, node, collected):
        if node is None:
            return
        self._inorder(node.left, collected)
        collected.append(node.value)
        self._inorder(node.right, collected)

    def postorder(self):
        """후위: 왼쪽 → 오른쪽 → 뿌리. 자식을 다 치운 뒤 부모를 치울 때 쓴다."""
        collected = []
        self._postorder(self.root, collected)
        return collected

    def _postorder(self, node, collected):
        if node is None:
            return
        self._postorder(node.left, collected)
        self._postorder(node.right, collected)
        collected.append(node.value)

    # ------------------------------------------------------------------
    # 너비 우선
    # ------------------------------------------------------------------
    def levelorder(self):
        """레벨: 위에서 아래로, 같은 줄에서는 왼쪽에서 오른쪽.

        깊이 우선 셋과 달리 재귀로는 안 되고 큐가 필요하다.
        꺼낸 노드의 자식을 뒤에 넣으면, 먼저 들어간 줄이 먼저 나오면서
        자연히 줄 단위로 읽힌다.
        """
        collected = []
        if self.root is None:
            return collected
        queue = Deque()
        queue.push_back(self.root)
        while not queue.is_empty():
            node = queue.pop_front()
            collected.append(node.value)
            if node.left is not None:
                queue.push_back(node.left)
            if node.right is not None:
                queue.push_back(node.right)
        return collected

    def height(self):
        """뿌리에서 가장 깊은 잎까지의 줄 수. 빈 트리는 0."""
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0
        left = self._height(node.left)
        right = self._height(node.right)
        return 1 + (left if left > right else right)


def from_level_order(values):
    """레벨 순서로 늘어놓은 값으로 완전 이진 트리를 만든다.

    i 번째 값의 자식은 2i+1 과 2i+2 자리에 있다. 힙이 배열 하나로 트리를
    표현할 때 쓰는 바로 그 규칙이라, 여기서도 같은 식을 쓴다.
    """
    if len(values) == 0:
        return BinaryTree()
    nodes = []
    for value in values:
        nodes.append(TreeNode(value))
    for i in range(len(nodes)):
        left = i * 2 + 1
        right = left + 1
        if left < len(nodes):
            nodes[i].left = nodes[left]
        if right < len(nodes):
            nodes[i].right = nodes[right]
    return BinaryTree(nodes[0])


def demo():
    print("손으로 엮은 트리")
    print("        A")
    print("       / \\")
    print("      B   C")
    print("     / \\   \\")
    print("    D   E   F")
    root = TreeNode("A")
    root.left = TreeNode("B")
    root.right = TreeNode("C")
    root.left.left = TreeNode("D")
    root.left.right = TreeNode("E")
    root.right.right = TreeNode("F")
    tree = BinaryTree(root)
    print(f"  전위 (뿌리→왼→오): {' '.join(tree.preorder())}")
    print(f"  중위 (왼→뿌리→오): {' '.join(tree.inorder())}")
    print(f"  후위 (왼→오→뿌리): {' '.join(tree.postorder())}")
    print(f"  레벨 (줄 단위)    : {' '.join(tree.levelorder())}")
    print(f"  높이: {tree.height()}")

    print()
    print("힙의 저장 배열과 완전 이진 트리의 레벨 순회 대조")
    heap = MinHeap()
    for priority, value in [(5, "e"), (1, "a"), (9, "x"), (3, "c"), (8, "h")]:
        heap.push(priority, value)
    stored = heap.to_level_order()
    priorities = [pair[0] for pair in stored]
    print(f"  힙에 (5,e) (1,a) (9,x) (3,c) (8,h) 를 넣은 뒤 저장 배열: {priorities}")
    rebuilt = from_level_order(priorities)
    print(f"  그 배열로 세운 완전 이진 트리의 레벨 순회: {rebuilt.levelorder()}")
    print(f"  두 결과가 같은가: {priorities == rebuilt.levelorder()}")
    print(f"  그 트리를 전위로 읽으면: {rebuilt.preorder()}")
    print("  (전위가 오름차순으로 보이는 것은 우연이다. 힙은 정렬 구조가 아니라")
    print("   부모가 자식보다 작다는 것만 지킨다. 쌍을 더 넣으면 바로 드러난다)")
    bigger = MinHeap()
    for priority in [5, 1, 9, 3, 8, 2, 7, 4, 6]:
        bigger.push(priority, str(priority))
    bigger_priorities = [pair[0] for pair in bigger.to_level_order()]
    bigger_tree = from_level_order(bigger_priorities)
    print(f"   9개를 넣은 힙의 배열: {bigger_priorities}")
    print(f"   그 트리의 전위: {bigger_tree.preorder()} ← 정렬이 아니다")
    print(f"   그 트리의 중위: {bigger_tree.inorder()} ← 이것도 아니다")
    print("  → 힙은 트리를 따로 엮지 않고 배열 자리로만 표현한 완전 이진 트리다.")
    print("    0번이 뿌리, i번의 자식이 2i+1·2i+2 라는 약속이 참조를 대신한다.")
    print("    레벨 순회가 곧 배열을 앞에서부터 읽는 것이라 둘이 늘 같다.")

    print()
    print("한쪽으로만 자란 트리")
    skewed_root = TreeNode(1)
    cursor = skewed_root
    for value in [2, 3, 4]:
        cursor.right = TreeNode(value)
        cursor = cursor.right
    skewed = BinaryTree(skewed_root)
    print(f"  1 → 2 → 3 → 4 로 오른쪽만 이은 트리의 높이: {skewed.height()} (노드 4개)")
    print(f"  중위: {skewed.inorder()} · 레벨: {skewed.levelorder()}")
    print("  → 노드 수가 같아도 모양이 치우치면 높이가 노드 수만큼 된다.")
    print("    순회는 어차피 전부 보므로 O(n) 으로 같지만, 탐색은 이때 O(n) 이 된다.")

    # 자가 점검
    assert tree.preorder() == ["A", "B", "D", "E", "C", "F"]
    assert tree.inorder() == ["D", "B", "E", "A", "C", "F"]
    assert tree.postorder() == ["D", "E", "B", "F", "C", "A"]
    assert tree.levelorder() == ["A", "B", "C", "D", "E", "F"]
    assert tree.height() == 3
    empty = BinaryTree()
    assert empty.preorder() == [] and empty.levelorder() == [] and empty.height() == 0
    full = from_level_order([1, 2, 3, 4, 5, 6, 7])
    assert full.levelorder() == [1, 2, 3, 4, 5, 6, 7]
    assert full.inorder() == [4, 2, 5, 1, 6, 3, 7]
    assert full.height() == 3
    print()
    print("자가 점검 통과: 순회 네 가지와 빈 트리·포화 트리 결과가 예상과 같음")


if __name__ == "__main__":
    demo()
