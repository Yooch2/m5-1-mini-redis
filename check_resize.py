"""로드 팩터가 0.75 를 넘을 때 버킷이 넓어지는 과정을 확인한다.

제출 산출물은 아니고, docs/verification.md 의 출력을 얻는 데 쓴 스크립트다.
"""

from hash_map import HashMap, fnv1a_32

KEYS = ["city", "river", "port", "mount", "island", "beach", "harbor"]


def main():
    store = HashMap()
    for key in KEYS[:6]:
        store.set(key, key.upper())

    capacity_before = store.capacity
    index_before = [(key, store.bucket_index(key)) for key in KEYS[:6]]
    print(f"버킷 {capacity_before} · 저장 {len(store)}개 · 로드 팩터 {store.load_factor:.3f}")

    seventh = KEYS[6]
    store.set(seventh, seventh.upper())
    print(f"일곱째({seventh})를 넣어 로드 팩터 {7 / capacity_before:.3f} 로 0.75 를 넘김")
    print(f"버킷 {store.capacity} · 저장 {len(store)}개 · 로드 팩터 {store.load_factor:.3f}")

    found = 0
    for key in KEYS:
        if store.get(key) == key.upper():
            found += 1
    print(f"조회 확인 {found} / {len(KEYS)}")

    # 버킷 수가 바뀌면 같은 키라도 번호가 달라진다. 재배치가 필요한 이유가 이것이다.
    print()
    print(f"키별 버킷 번호 ({capacity_before}칸 → {store.capacity}칸)")
    moved = 0
    for key, before in index_before:
        after = store.bucket_index(key)
        if before != after:
            moved += 1
        print(f"  {key}: {before} → {after}")
    print(f"  {seventh}: {fnv1a_32(seventh) % capacity_before} → {store.bucket_index(seventh)}")
    print(f"번호가 바뀐 키: {moved} / 6")


if __name__ == "__main__":
    main()
