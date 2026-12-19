"""가짜 터미널(pty)에 main.py 를 붙여, 입력과 출력이 함께 찍힌 세션 기록을 얻는다.

파이프로 명령을 밀어 넣으면 입력이 화면에 남지 않아 출력만 줄줄이 나온다.
실제로 사람이 친 것처럼 입력까지 보이는 기록을 남기려면 pty 가 필요하다.
입력 에코는 터미널 드라이버가 해 주므로, 여기서는 한 줄 보내고
조용해질 때까지 읽는 것을 반복하기만 한다.

    python3 tools/record_session.py docs/sessions/basic.txt
"""

import os
import pty
import select
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDLE_SECONDS = 0.2


def drain(fd):
    """더 나올 것이 없을 때까지 읽는다."""
    chunks = []
    while True:
        readable, _, _ = select.select([fd], [], [], IDLE_SECONDS)
        if len(readable) == 0:
            break
        try:
            data = os.read(fd, 4096)
        except OSError:  # 자식이 끝나면 pty 가 닫힌다
            break
        if len(data) == 0:
            break
        chunks.append(data)
    return b"".join(chunks)


def record(lines):
    master, slave = pty.openpty()
    process = subprocess.Popen(
        [sys.executable, "main.py"],
        cwd=ROOT,
        stdin=slave,
        stdout=slave,
        stderr=slave,
        close_fds=True,
    )
    os.close(slave)

    transcript = bytearray()
    for line in lines:
        transcript += drain(master)
        os.write(master, line.encode("utf-8") + b"\n")
        time.sleep(0.05)
    transcript += drain(master)

    process.wait(timeout=5)
    os.close(master)
    return transcript.decode("utf-8").replace("\r\n", "\n")


def main():
    if len(sys.argv) != 2:
        print("사용법: python3 tools/record_session.py <명령 파일>", file=sys.stderr)
        return 1
    with open(sys.argv[1], encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    sys.stdout.write(record(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
