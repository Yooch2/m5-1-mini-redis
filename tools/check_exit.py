"""exit·quit 말고 입력이 끊기거나 신호가 왔을 때도 조용히 끝나는지 확인한다.

Ctrl-D 는 pty 에 0x04 를 그대로 써서 확인한다.
Ctrl-C 는 키 입력(0x03)을 흘려보내는 것만으로는 확인되지 않는다.
여기서 만든 pty 는 자식의 제어 터미널로 잡혀 있지 않아 신호 자체가 생기지 않고
'^C' 가 에코되기만 한다. 실제 터미널에서 Ctrl-C 가 하는 일이 SIGINT 전송이므로
SIGINT 를 직접 보내 같은 경로를 확인한다.

    python3 tools/check_exit.py
"""

import os
import pty
import select
import signal
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_case(label, keystroke=None, send_signal=None):
    master, slave = pty.openpty()
    process = subprocess.Popen(
        [sys.executable, "main.py"],
        cwd=ROOT,
        stdin=slave,
        stdout=slave,
        stderr=slave,
        start_new_session=True,
    )
    os.close(slave)
    time.sleep(0.3)
    os.write(master, b"SET a 1\n")
    time.sleep(0.2)
    if keystroke is not None:
        os.write(master, keystroke)
    if send_signal is not None:
        process.send_signal(send_signal)
    time.sleep(0.4)

    captured = bytearray()
    while len(select.select([master], [], [], 0.2)[0]) > 0:
        try:
            data = os.read(master, 4096)
        except OSError:
            break
        if len(data) == 0:
            break
        captured += data
    try:
        code = process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        code = "종료 안 됨"
    os.close(master)

    transcript = captured.decode("utf-8", errors="replace").replace("\r\n", "\n")
    print(f"[{label}] 종료 코드: {code}")
    print(f"[{label}] 화면: {transcript!r}")
    print()


if __name__ == "__main__":
    run_case("Ctrl-D 키 입력", keystroke=b"\x04")
    run_case("Ctrl-C 키 입력", keystroke=b"\x03")
    run_case("SIGINT 직접 전송", send_signal=signal.SIGINT)
