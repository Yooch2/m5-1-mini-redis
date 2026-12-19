# 실행 화면 (산출물 2)

`main.py` 를 실행해 명령어 여섯 종과 오류 두 종이 어떻게 응답하는지 확인한 기록이다.
스크린샷이 아니라 표준 출력 원문을 그대로 붙였다.

화면에 보이는 입력 줄(`mini-redis>` 뒤)은 실제로 친 글자가 터미널에 에코된 것이다.
명령을 파이프로 밀어 넣으면 입력이 화면에 남지 않고 출력만 줄줄이 나오기 때문에,
가짜 터미널(pty)에 프로그램을 붙여 기록했다. 그 도구가 `tools/record_session.py` 이고
입력 줄은 `docs/sessions/*.txt` 에 그대로 들어 있다.

## 실행 환경

- macOS (Darwin 27.2), Python 3.14.8 · 3.12.14 양쪽에서 같은 결과
- 외부 라이브러리 없음, 표준 라이브러리만 사용

## 1. 명령어 여섯 종

얻은 명령

```
$ python3 tools/record_session.py docs/sessions/commands.txt
```

직접 칠 때는 `python3 main.py` 를 실행하고 프롬프트에 같은 줄을 입력하면 된다.

출력

```
mini-redis> SET city Busan
OK
mini-redis> GET city
"Busan"
mini-redis> EXISTS town
(integer) 0
mini-redis> DBSIZE
(integer) 1
mini-redis> LOOKUP
(error) ERR unknown command 'LOOKUP'
mini-redis> SET river Nakdong
OK
mini-redis> SET port Gadeok
OK
mini-redis> KEYS
1. "river"
2. "city"
3. "port"
mini-redis> DEL river
(integer) 1
mini-redis> DBSIZE
(integer) 2
mini-redis> GET river
(nil)
mini-redis> EXISTS river
(integer) 0
mini-redis> KEYS
1. "city"
2. "port"
mini-redis> exit
```

이 화면에서 확인한 것

| 명령어 | 친 줄 | 돌아온 값 | 규약 |
|---|---|---|---|
| `SET` | `SET city Busan` | `OK` | 저장 성공 |
| `GET` | `GET city` | `"Busan"` | 값이 있으면 큰따옴표로 감싸 반환 |
| `GET` | `GET river` | `(nil)` | 지운 뒤라 값이 없음 |
| `EXISTS` | `EXISTS town` | `(integer) 0` | 없는 키 |
| `EXISTS` | `EXISTS river` | `(integer) 0` | 지운 뒤 |
| `DBSIZE` | `DBSIZE` | `(integer) 1` → `(integer) 2` | 세 개 넣고 하나 지운 뒤 두 개 |
| `KEYS` | `KEYS` | `1. "river"` … | 번호를 붙여 한 줄씩 |
| `DEL` | `DEL river` | `(integer) 1` | 삭제 성공 |

`KEYS` 의 출력 순서가 넣은 순서(`city` → `river` → `port`)와 다르다.
키 목록은 버킷 배열을 0번 칸부터 훑어 모으기 때문에, 순서는 해시값이 정한 버킷 번호를 따른다.
미션이 "출력 순서는 자유" 라고 둔 것이 이 때문이다.

`DEL river` 뒤에 `DBSIZE` 가 2로 줄고 `GET river` 가 `(nil)`, `EXISTS river` 가 0,
`KEYS` 에서도 빠진 것까지 한 화면에서 같이 확인했다.

## 2. 오류 두 종

얻은 명령

```
$ python3 tools/record_session.py docs/sessions/errors.txt
```

출력

```
mini-redis> LOOKUP
(error) ERR unknown command 'LOOKUP'
mini-redis> lookup city
(error) ERR unknown command 'lookup'
mini-redis> GETALL city
(error) ERR unknown command 'GETALL'
mini-redis> SET
(error) ERR wrong number of arguments for 'SET' command
mini-redis> SET only
(error) ERR wrong number of arguments for 'SET' command
mini-redis> SET a b c
(error) ERR wrong number of arguments for 'SET' command
mini-redis> GET
(error) ERR wrong number of arguments for 'GET' command
mini-redis> GET a b
(error) ERR wrong number of arguments for 'GET' command
mini-redis> DEL
(error) ERR wrong number of arguments for 'DEL' command
mini-redis> EXISTS
(error) ERR wrong number of arguments for 'EXISTS' command
mini-redis> DBSIZE extra
(error) ERR wrong number of arguments for 'DBSIZE' command
mini-redis> KEYS extra
(error) ERR wrong number of arguments for 'KEYS' command
mini-redis> exit
```

이 화면에서 확인한 것

- **지원하지 않는 명령어**: `LOOKUP`, `lookup`, `GETALL` 세 가지로 확인했다.
  `lookup city` 처럼 소문자로 쳤을 때 오류 문구에도 `'lookup'` 이 소문자 그대로 나온다.
  명령 이름은 대소문자를 가리지 않고 비교하되(`upper()` 로 맞춰 비교),
  오류 문구에는 사용자가 친 글자를 그대로 넣기 때문이다 (`main.py` 의 `execute`).
- **인자 개수 오류**: 여섯 명령 전부에서 확인했다.
  모자랄 때(`SET`, `SET only`, `GET`, `DEL`, `EXISTS`)와
  남을 때(`SET a b c`, `GET a b`, `DBSIZE extra`, `KEYS extra`) 둘 다 같은 문구가 나온다.
- 오류 문구는 이 두 가지뿐이다. 그 밖의 상황(없는 키 조회, 삭제 실패)은
  오류가 아니라 `(nil)` 과 `(integer) 0` 으로 답한다.

## 3. 그 밖에 확인한 것

얻은 명령

```
$ python3 tools/record_session.py docs/sessions/extras.txt
```

출력

```
mini-redis> KEYS
(empty array)
mini-redis> sEt city Busan
OK
mini-redis> get city
"Busan"
mini-redis> SET city Seoul
OK
mini-redis> GET city
"Seoul"
mini-redis> DBSIZE
(integer) 1
mini-redis> set motto "sea and mountain"
OK
mini-redis> GET motto
"sea and mountain"
mini-redis> DBSIZE
(integer) 2
mini-redis> KEYS
1. "city"
2. "motto"
mini-redis> DEL motto
(integer) 1
mini-redis> DBSIZE
(integer) 1
mini-redis> quit
```

이 화면에서 확인한 것

- 저장된 키가 없을 때 `KEYS` 는 `(empty array)` 를 낸다.
- `sEt`, `get`, `set` 처럼 대소문자를 섞어 쳐도 같은 명령으로 동작한다.
- 같은 키 `city` 에 `Seoul` 을 덮어쓴 뒤 값은 바뀌었지만 `DBSIZE` 는 1 그대로다.
  해시맵의 `set` 이 기존 노드를 찾으면 값만 갈아 끼우고 키 개수를 건드리지 않는다.
- 큰따옴표로 감싼 `"sea and mountain"` 이 공백을 포함한 값 하나로 저장된다.
  (미션에서 선택 사항으로 둔 부분이지만 구현했다. 직접 만든 토크나이저가 처리한다.)
- `quit` 으로도 종료된다. `exit` 은 1·2번 화면에서 확인했다.

## 종료 방법

- `exit` 또는 `quit` 입력
- `Ctrl-D`(입력 끝) 또는 `Ctrl-C` 도 줄을 하나 띄우고 조용히 끝난다.
  트레이스백이 뜨지 않게 `EOFError` 와 `KeyboardInterrupt` 를 잡아 두었다.
