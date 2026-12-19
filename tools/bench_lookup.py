"""저장된 키 수와 충돌 정도에 따라 조회 비용이 어떻게 변하는지 재 본다.

미션 소개 글이 던진 두 질문에 숫자로 답하려고 만들었다.
  - 왜 어떤 데이터는 빠른데 특정 데이터는 유독 느린가
  - 저장 공간이 부족해질 때마다 왜 전체 작업이 잠시 느려지는가

제출 산출물은 아니고 docs/verification.md 의 측정값을 얻은 스크립트다.

    python3 tools/bench_lookup.py
"""

import gc
import os
import sys
import time

# 이 스크립트는 tools/ 안에 있어서, 루트의 모듈을 찾으려면 경로를 한 칸 올려 줘야 한다.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hash_map import HashMap, fnv1a_32  # noqa: E402

REPEAT = 20000


def measure(callable_once, repeat=REPEAT):
    """같은 호출을 여러 번 해서 1회당 마이크로초를 돌려준다."""
    start = time.perf_counter()
    for _ in range(repeat):
        callable_once()
    elapsed = time.perf_counter() - start
    return elapsed / repeat * 1_000_000


def part1_size_vs_lookup():
    print("[1] 저장된 키 수를 늘려 가며 GET 1회 시간")
    print("    키 수      버킷      로드 팩터   체인 길이   GET 1회(마이크로초)")
    for size in [100, 1000, 10000, 100000]:
        store = HashMap()
        for i in range(size):
            store.set(f"key{i}", f"value{i}")
        probe = f"key{size - 1}"
        per_call = measure(lambda: store.get(probe))
        print(
            f"    {size:>8}  {store.capacity:>8}  {store.load_factor:>10.3f}"
            f"  {store.bucket_length(probe):>9}  {per_call:>18.3f}"
        )
    print("    → 키가 1000배 늘어도 GET 시간은 거의 그대로다.")
    print("      버킷이 같이 늘어나 체인 길이가 한두 개로 유지되기 때문이다.")
    print()


def collect_colliding(capacity, count):
    """같은 버킷 인덱스에 떨어지는 키를 원하는 개수만큼 모은다."""
    target = fnv1a_32("key0") % capacity
    keys = []
    candidate = 0
    while len(keys) < count:
        key = f"key{candidate}"
        if fnv1a_32(key) % capacity == target:
            keys.append(key)
        candidate += 1
    return keys


def part2_collision_vs_lookup():
    print("[2] 같은 수의 키라도 한 버킷에 몰리면 얼마나 느려지는가")
    capacity = 1024
    count = 200

    spread = HashMap(capacity)
    for i in range(count):
        spread.set(f"spread{i}", "v")
    spread_probe = f"spread{count - 1}"

    piled = HashMap(capacity)
    piled_keys = collect_colliding(capacity, count)
    for key in piled_keys:
        piled.set(key, "v")
    piled_probe = piled_keys[0]  # 체인 맨 끝에 남은 키 (가장 먼저 넣은 것)

    print(f"    버킷 {capacity}칸에 키 {count}개씩, 로드 팩터 {spread.load_factor:.3f} (확장 없음)")
    print("    경우            조회한 키의 체인 길이   GET 1회(마이크로초)")
    for label, store, probe in [
        ("흩어진 키", spread, spread_probe),
        ("한 버킷에 몰린 키", piled, piled_probe),
    ]:
        per_call = measure(lambda: store.get(probe), repeat=2000)
        print(f"    {label:<16}{store.bucket_length(probe):>14}{per_call:>22.3f}")
    print("    → 저장된 키 수가 같아도 체인이 길면 그만큼 키를 하나씩 비교해야 한다.")
    print("      '특정 데이터만 유독 느린' 까닭이 이것이고, 해시 함수가 키를 고르게")
    print("      흩뿌려야 하는 이유이기도 하다.")
    print()


def part3_resize_spike():
    """확장 한 번의 비용을 잰다.

    앞 단계가 만들었다 버린 객체를 먼저 치우고 시작한다.
    치우지 않으면 확장 도중 파이썬의 세대 수집이 겹쳐 그 한 번만
    20배 넘게 더 튀어나온다. 해시맵이 치르는 비용이 아니라
    측정이 앞 단계에 오염된 것이라, 재기 전에 걷어 낸다.
    """
    print("[3] 버킷이 넓어지는 그 한 번의 저장은 얼마나 오래 걸리는가")
    gc.collect()
    store = HashMap()
    slowest = []
    normal_total = 0.0
    normal_count = 0
    for i in range(20000):
        before = store.capacity
        start = time.perf_counter()
        store.set(f"key{i}", "v")
        elapsed = (time.perf_counter() - start) * 1_000_000
        if store.capacity != before:
            slowest.append((i + 1, before, store.capacity, elapsed))
        else:
            normal_total += elapsed
            normal_count += 1
    average = normal_total / normal_count
    print(f"    확장이 없던 저장 {normal_count}번의 평균: {average:.3f} 마이크로초")
    print("    확장이 일어난 저장   버킷 변화        그 1회 걸린 시간   평균 대비")
    for order, before, after, elapsed in slowest[-6:]:
        print(
            f"    {order:>12}번째  {before:>6} → {after:<6}"
            f"  {elapsed:>12.1f} 마이크로초  {elapsed / average:>8.0f}배"
        )
    print("    → 확장되는 그 한 번만 저장한 키 전부를 다시 배치하느라 튄다.")
    print("      '공간이 부족해질 때 전체가 잠시 느려지는' 것이 이 지점이다.")
    print("      걸린 시간이 확장마다 거의 2배씩 늘어나는데, 그때 옮겨야 할 키 수가")
    print("      꼭 2배씩 늘기 때문이다. 재배치가 키 수에 비례한다는 증거다.")
    print("      다만 다음 확장까지 키 수가 두 배로 늘어야 하므로, 저장 한 번당으로")
    print("      나눠 보면 여전히 상수 시간이다(분할 상환).")


if __name__ == "__main__":
    part1_size_vs_lookup()
    part2_collision_vs_lookup()
    part3_resize_spike()
