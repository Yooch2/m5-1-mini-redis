"""버킷을 넓히기 전에 같은 버킷에 떨어진 키 둘을 찾아 확인한다.

제출 산출물은 아니고, docs/verification.md 의 출력을 얻는 데 쓴 스크립트다.
"""

from hash_map import HashMap, fnv1a_32

ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def find_colliding_pair(capacity):
    """같은 인덱스에 떨어지는 두 글자 키 한 쌍을 찾는다.

    사전식으로 훑다가 처음 만나는 쌍을 쓴다. 해시 함수가 결정적이라
    몇 번을 돌려도 같은 쌍이 나온다. 버킷이 8칸이니 아홉 번째 키 안에
    반드시 겹치는 칸이 생긴다(비둘기집).
    """
    seen = []  # (인덱스, 키) 를 모아 둔다. dict 를 못 쓰니 그대로 훑는다
    for first in ALPHABET:
        for second in ALPHABET:
            key = first + second
            index = fnv1a_32(key) % capacity
            for index_seen, key_seen in seen:
                if index_seen == index:
                    return key_seen, key, index
            seen.append((index, key))
    return None


def main():
    store = HashMap()
    left, right, index = find_colliding_pair(store.capacity)

    store.set(left, "1")
    store.set(right, "2")
    print(f"버킷 {store.capacity} · 저장 {len(store)}개 · 로드 팩터 {store.load_factor:.3f}")
    print(f"{left}는 버킷 {store.bucket_index(left)}")
    print(f"{right}는 버킷 {store.bucket_index(right)}")
    print(f"버킷 {index}의 체인 길이: {store.bucket_length(left)}")
    print(f'GET {left} 는 "{store.get(left)}"')
    print(f'GET {right} 는 "{store.get(right)}"')

    # 충돌한 둘 중 하나를 지워도 나머지가 체인에 남아 있어야 한다.
    removed = store.delete(left)
    print()
    print(f"DEL {left} 는 (integer) {1 if removed else 0}")
    print(f"버킷 {index}의 체인 길이: {store.bucket_length(right)}")
    print(f"GET {left} 는 {'(nil)' if store.get(left) is None else store.get(left)}")
    print(f'GET {right} 는 "{store.get(right)}"')
    print(f"저장 {len(store)}개")


if __name__ == "__main__":
    main()
