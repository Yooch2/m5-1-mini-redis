# m5-1 — mini-redis

찾는 데이터를 바로바로 꺼내 주는 메모리 저장소.
**이중 연결 리스트 · 해시맵 · 최소 힙을 직접 구현**하고, 그 위에 문자열 명령어 여섯 종과
명령행 인터페이스를 얹었다. 파이썬 `dict` · `set` · `collections` 와 내장 `hash()` 는 쓰지 않았다.

```
mini-redis> SET city Busan
OK
mini-redis> GET city
"Busan"
```

## 어디에 무엇이 있는지

평가나 질문에서 물어볼 만한 것과, 그 설명이 어디 적혀 있는지를 먼저 적어 둔다.

| 물어볼 만한 것 | 설명 위치 | 직접 확인하는 법 |
|---|---|---|
| 해시 함수가 어떻게 인덱스를 만드는가 | [해시 함수를 왜 이렇게 설계했는가](docs/verification.md#5-해시-함수를-왜-이렇게-설계했는가) | `hash_map.py` 의 `fnv1a_32` |
| 충돌을 왜 체이닝으로, 버킷 안은 왜 연결 리스트인가 | [해시 충돌](docs/verification.md#2-해시-충돌--같은-버킷에-떨어진-키-둘) | `python3 check_collision.py` |
| 버킷을 넓히는 절차와 값을 잃지 않는 이유 | [버킷 확장](docs/verification.md#3-버킷-확장--넓히기-전과-뒤) | `python3 check_resize.py` |
| 삽입·삭제·이동이 왜 한 번에 끝나는가 | [이중 연결 리스트](docs/verification.md#1-이중-연결-리스트--가운데-삭제와-맨-앞-이동) | `python3 check_structure.py` |
| 힙이 최소 성질을 어떻게 유지하는가 | [최소 힙](docs/verification.md#4-최소-힙--꺼낸-순서) | `python3 check_structure.py` |
| 명령어를 어떻게 구현했고 잘못된 입력에 어떻게 답하는가 | [실행 화면](docs/run.md) | `python3 main.py` |
| 연산마다 비용이 얼마인가 | [시간 복잡도](docs/verification.md#6-연산별-시간-복잡도) · [실측](docs/verification.md#7-저장된-키-수에-따른-조회-비용-실측) | `python3 tools/bench_lookup.py` |
| 보너스를 어떻게 했는가 | [보너스 과제 4가지](docs/bonus.md) | `python3 bonus/<파일>.py` |
| 금지된 자료형을 정말 안 썼는가 | [제약 지키기](#제약-지키기) | `python3 tools/check_constraints.py` |

## 빠른 시작

```
$ python3 main.py
mini-redis> SET city Busan
OK
mini-redis> KEYS
1. "city"
mini-redis> exit
```

- **필요한 것**: Python 3.10 이상. 외부 라이브러리는 설치할 것이 없다.
- **확인한 환경**: macOS (Darwin 27.2), Python 3.14.8 · 3.12.14
  (미션 요구는 3.10 이상이다. 손에 3.10·3.11 이 없어 그 둘은 확인하지 못했고,
  참고로 3.9.6 에서도 테스트 28개가 통과한다 — 3.10 전용 문법을 쓴 곳이 없어서다)
- **끝내기**: `exit` 또는 `quit`. `Ctrl-D` 와 `Ctrl-C` 도 트레이스백 없이 끝난다.

## 명령어 여섯 종

명령 이름은 대소문자를 가리지 않는다. 값에 공백이 있으면 큰따옴표로 감싸면 된다.

| 명령어 | 하는 일 | 돌려주는 값 |
|---|---|---|
| `SET key value` | 저장. 같은 키면 값만 덮어쓰고 키 개수는 그대로 | `OK` |
| `GET key` | 조회 | `"value"` / 없으면 `(nil)` |
| `DEL key` | 삭제 | `(integer) 1` / 없으면 `(integer) 0` |
| `EXISTS key` | 있는지 확인 | `(integer) 1` / `(integer) 0` |
| `DBSIZE` | 전체 키 개수 | `(integer) N` |
| `KEYS` | 모든 키를 한 줄씩 | `N. "키"` / 없으면 `(empty array)` |

오류는 두 가지뿐이다. `<cmd>` 에는 사용자가 친 글자가 대소문자 그대로 들어간다.

```
(error) ERR unknown command '<cmd>'
(error) ERR wrong number of arguments for '<cmd>' command
```

없는 키를 조회하거나 삭제하는 것은 오류가 아니라 `(nil)` 과 `(integer) 0` 으로 답한다.

## 폴더 구조

```
.
├── main.py                     진입점 — 토크나이저, 명령어 6종, 프롬프트 루프
├── linked_list.py              이중 연결 리스트 (LinkedList)
├── hash_map.py                 해시맵 체이닝 (HashMap) + 해시 함수 fnv1a_32
├── min_heap.py                 최소 힙 (MinHeap)
├── test_mini_redis.py          회귀 테스트 28개 (표준 unittest)
├── check_structure.py          확인용 — 양방향 순회와 힙 추출 순서
├── check_collision.py          확인용 — 같은 버킷에 떨어진 키 둘
├── check_resize.py             확인용 — 버킷 넓히기 전과 뒤
├── bonus/
│   ├── dynamic_array.py        보너스 1 — 동적 배열
│   ├── deque.py                보너스 2 — 덱 (LinkedList 재사용)
│   ├── binary_tree.py          보너스 3 — 이진 트리와 순회 4종
│   └── binary_search_tree.py   보너스 4 — 이진 탐색 트리
├── tools/                      문서에 넣을 출력을 얻은 도구들
│   ├── record_session.py       pty 로 실제 터미널 세션 기록
│   ├── check_exit.py           Ctrl-D · SIGINT 종료 확인
│   ├── bench_lookup.py         조회 비용 실측
│   └── check_constraints.py    미션 제약 구문 트리 검사
└── docs/
    ├── run.md                  산출물 2 — 실행 화면
    ├── verification.md         산출물 3 — 자료구조 동작 확인 기록
    ├── bonus.md                보너스 과제 4가지
    └── sessions/*.txt          실행 화면을 얻을 때 넣은 입력 줄
```

`check_*.py` 세 개는 미션이 산출물로 요구한 파일은 아니지만(미션 8절),
문서의 출력을 다시 뽑아 볼 수 있도록 함께 두었다.

## 미션 요구사항이 어디에 있는지

### 산출물 (미션 2절)

| 미션이 요구한 산출물 | 어디에 |
|---|---|
| 자료구조 3종 모듈 파일 + 진입점 | `linked_list.py` · `hash_map.py` · `min_heap.py` · `main.py` |
| 명령어 6종 실행 화면 | [docs/run.md 1절](docs/run.md) |
| 잘못된 명령어와 인자 개수 오류 2종 출력 | [docs/run.md 2절](docs/run.md) |
| 자료구조 동작 확인 기록 1장 | [docs/verification.md](docs/verification.md) |

### 기능 요구사항 (미션 4절)

| 요구 | 어디에 | 확인 |
|---|---|---|
| 1. 이중 연결 리스트 (`LinkedList`), 앞뒤 삽입·삭제·제거·맨 앞 이동 O(1), 양방향 순회 | `linked_list.py` | `python3 check_structure.py` |
| 1. 가운데 삭제·맨 앞 이동 뒤 양방향이 역순으로 일치 | [verification 1절](docs/verification.md#1-이중-연결-리스트--가운데-삭제와-맨-앞-이동) | 같음 |
| 2. 해시맵 (`HashMap`), 직접 만든 해시 함수, 체이닝 | `hash_map.py` | `python3 check_collision.py` |
| 2. 로드 팩터 0.75 **초과** 시 2배 확장, 저장 뒤 판단 | `hash_map.py` 의 `set` · `_resize` | `python3 check_resize.py` |
| 2. 같은 키 재저장 시 값만 갱신, 키 개수 유지 | `hash_map.py` 의 `set` | [run.md 3절](docs/run.md) |
| 2. 충돌 키 2개의 인덱스와 조회, 하나 삭제 뒤 나머지 조회 | [verification 2절](docs/verification.md#2-해시-충돌--같은-버킷에-떨어진-키-둘) | `python3 check_collision.py` |
| 3. 최소 힙 (`MinHeap`), 삽입·최소 확인·추출·개수 | `min_heap.py` | `python3 check_structure.py` |
| 3. 서로 다른 우선순위 5개가 오름차순으로 반환 | [verification 4절](docs/verification.md#4-최소-힙--꺼낸-순서) | 같음 |
| 4. 명령어 6종, 대소문자 무관, 반환 규약 | `main.py` 의 `execute` | [run.md 1절](docs/run.md) |
| 5. `mini-redis>` 프롬프트, `exit`/`quit`, 큰따옴표 값 | `main.py` 의 `run` · `tokenize` | [run.md](docs/run.md) |
| 6. 오류 출력 2종, 사용자가 친 대소문자 유지 | `main.py` 의 `error_unknown` · `error_arity` | [run.md 2절](docs/run.md) |

### 산출물 3에 요구된 항목 (미션 2절)

| 요구된 항목 | 어디에 |
|---|---|
| 가운데 삭제·맨 앞 이동 뒤 양방향 순회 결과 | [1절](docs/verification.md#1-이중-연결-리스트--가운데-삭제와-맨-앞-이동) |
| 확장 전 같은 버킷에 떨어진 키 둘 + 인덱스 + 둘 다 조회 | [2절](docs/verification.md#2-해시-충돌--같은-버킷에-떨어진-키-둘) |
| 확장 전후 버킷 수 + 확장 뒤 모든 키 조회 | [3절](docs/verification.md#3-버킷-확장--넓히기-전과-뒤) |
| 넣은 쌍을 전부 꺼낸 결과가 우선순위 오름차순 | [4절](docs/verification.md#4-최소-힙--꺼낸-순서) |
| 출력마다 그것을 얻은 실행 명령을 위에 함께 | 각 절의 "얻은 명령" 블록 |
| 해시 함수를 왜 그렇게 설계했는지 직접 작성한 설명 | [5절](docs/verification.md#5-해시-함수를-왜-이렇게-설계했는가) |
| 저장·조회·삭제·버킷 확장·`KEYS` 의 시간 복잡도 | [6절](docs/verification.md#6-연산별-시간-복잡도) |
| AI의 도움을 받은 부분 한 줄 | [8절](docs/verification.md#8-ai의-도움을-받은-부분) |

## 설계에서 고른 것들

미션이 "직접 설계한다" 고 둔 자리에서 고른 것과 그 이유다.

| 고른 것 | 왜 |
|---|---|
| 해시 함수 **FNV-1a 32비트** | XOR 을 먼저 해 입력이 하위 비트에 바로 닿고, 소수 곱으로 상위까지 퍼진다. 바이트 단위라 한글 키도 같은 방식으로 섞인다 ([설명](docs/verification.md#5-해시-함수를-왜-이렇게-설계했는가)) |
| 버킷 안은 **이중 연결 리스트** | 체인을 훑어 노드를 찾으면 앞 노드를 되찾을 필요 없이 바로 떼어낼 수 있다. `DEL` 이 명령어로 있어서 삭제 쪽을 택했다 |
| 버킷 칸을 **미리 깔아 둠** | `[None] * n` 으로 만든 뒤 칸마다 연결 리스트를 하나씩 둔다. 저장할 때마다 "이 칸에 체인이 있나" 를 묻지 않아도 된다 |
| 새 키를 체인 **맨 앞**에 | 방금 넣은 키를 다시 찾을 때 가장 빨리 걸린다 |
| 버킷 번호를 `해시 % 버킷 수` | 버킷 수가 늘 2의 거듭제곱이라 `& (n-1)` 과 같지만, 2의 거듭제곱이 아닌 수로 바꿔도 그대로 동작한다 |
| 힙은 **우선순위만** 비교 | 튜플끼리 비교하면 우선순위가 같을 때 값까지 비교하게 되는데, 값이 비교 불가능하면 터진다 |
| 명령 디스패치는 **if/elif** | 명령이 여섯 개뿐이고, 이름→함수 표를 만들려면 `dict` 가 필요한데 미션이 금지했다 |
| 큰따옴표 값 **지원** | 미션에서 선택 사항이지만, 토크나이저를 어차피 직접 쓰므로 같이 넣었다 |

## 제약 지키기

미션 7절이 금지한 것을 정말 안 썼는지 구문 트리로 전수 검사한다.
문자열 찾기로는 주석 속 글자까지 걸리고, 반대로 `for x in y`(반복)와 `x in y`(포함 검사)를
구분하지 못해서 AST 를 직접 훑는다.

```
$ python3 tools/check_constraints.py
검사한 파이썬 파일: 16개
  ...
위반 0건
```

검사 항목: `dict`/`set` 리터럴·내포·호출, `frozenset()`, `collections` 임포트,
내장 `hash()`, 포함 검사 `in`/`not in`, `.index()`/`.count()`.

`list` 사용도 제약이 있어서 따로 확인했다.

- **해시맵의 버킷 배열**은 `[None] * capacity` 로 만들고 **인덱스 접근과 `len()` 만** 쓴다.
  `append` · `pop` · `insert` · `remove` 를 쓴 곳이 없다 (`grep -n "_buckets" hash_map.py` 로 전수 확인).
- **버킷 확장은 새 배열을 만들어 모든 키를 재배치**한다 (`_resize`).
- **최소 힙의 저장 배열**에서만 끝에 붙이기(`append`)와 끝에서 떼기(`pop()`)를 쓴다.
  미션이 명시적으로 허용한 범위다.
- **키 조회는 체인을 처음부터 훑어 키를 직접 비교**한다 (`_find_in_chain`).

## 테스트

```
$ python3 test_mini_redis.py
Ran 28 tests in 0.003s
OK
```

Python 3.14.8 과 3.12.14 양쪽에서 통과한다. 표준 `unittest` 만 쓴다.
확장 뒤에도 키 200개가 전부 남는지, 로드 팩터 0.75 에서는 넓히지 않고 넘어서야 넓히는지,
충돌한 두 키가 둘 다 조회되고 하나를 지워도 나머지가 남는지, 무작위 300개를 넣은 힙이
정렬되어 나오는지, 명령 여섯 종과 오류 두 종의 반환 형식이 규약과 글자까지 같은지를 본다.

보너스 네 개는 각 파일을 실행하면 데모 끝에 자가 점검(assert)이 함께 돈다.

```
$ for f in dynamic_array deque binary_tree binary_search_tree; do python3 bonus/$f.py; done
```

## 보너스 과제 4가지

미션 5절의 보너스를 전부 구현했다. 자세한 것은 **[docs/bonus.md](docs/bonus.md)** 에 있다.

| 보너스 | 구현 | 얻은 것 |
|---|---|---|
| 1. 동적 배열 | `bonus/dynamic_array.py` | 칸이 4→8→16 으로 넓어지는 자리를 눈으로 봤다. 버킷 넓히기와 달리 **배열은 앞에서부터 그대로 옮기면 된다** — 자리가 곧 인덱스라서 |
| 2. 덱 | `bonus/deque.py` | `LinkedList` 를 감싸기만 하면 덱이 된다. 같은 덱으로 스택처럼도 큐처럼도 써 보였다. [스택·큐·덱 비교표](docs/bonus.md#세-구조는-무엇이-다른가) |
| 3. 이진 트리와 순회 4종 | `bonus/binary_tree.py` | 힙의 저장 배열과 완전 이진 트리의 레벨 순회가 **같다**는 것을 대조해 확인했다. 레벨 순회에는 보너스 2의 덱을 큐로 썼다 |
| 4. 이진 탐색 트리 | `bonus/binary_search_tree.py` | 같은 7개 값도 넣는 순서에 따라 높이가 3과 7로 갈린다. 13을 찾는 비교가 3번과 7번으로 달라진다 |

## 한계와 솔직히 적어 둘 것

- **해시 함수가 공개돼 있어 일부러 충돌시키는 것은 막지 못한다.** `check_collision.py` 가
  하는 일이 정확히 그것이다. 실제 Redis 가 SipHash 를 쓰는 이유인데 미션 범위 밖이라 안 했다.
- **확장을 한 번에 몰아서 한다.** 실제 Redis 는 요청 사이사이 조금씩 나눠 옮긴다(점진적 rehash).
  그래서 확장이 걸린 저장 한 번만 수천 배 튀는 것이 [실측](docs/verification.md#7-저장된-키-수에-따른-조회-비용-실측)에 그대로 보인다.
- **값은 문자열만** 저장한다. 만료 시간, 메모리 제한, 영속성, 동시성은 미션이 제외한 범위다.
- **`KEYS` 는 패턴 검색을 지원하지 않는다.** 인자를 붙이면 인자 개수 오류가 난다.
- **덱의 `peek_front`/`peek_back` 은 O(n)이다.** 전체를 모아 첫 값을 보기 때문인데,
  `LinkedList` 가 머리 노드를 밖에 내보이지 않아 그대로 두었다. 양 끝에서 넣고 빼는
  주 연산은 O(1)이다.
- **순회를 재귀로 두었다** (보너스 3·4의 전위·중위·후위). 몹시 치우친 트리에서는
  파이썬 재귀 한계에 걸릴 수 있다.
- **동적 배열은 칸을 줄이지 않는다.** 미션 요구가 넓히기뿐이고, 줄이기는 경계에서
  넓히기와 줄이기가 번갈아 일어나는 문제가 따로 있어서다.
- `Ctrl-C` 종료는 키 입력이 아니라 **SIGINT 를 직접 보내** 확인했다. 확인에 쓴 pty 가
  제어 터미널로 잡혀 있지 않아 키 입력으로는 신호가 생기지 않는다
  ([경위](docs/run.md)).
