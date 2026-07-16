#!/usr/bin/env python3
"""로그 파일을 지켜보며 터미널 한 줄에 실시간 진행 바를 그린다.

사용 예:
  # 로그에서 "PASSED"가 나올 때마다 1건으로 세고, 총 120건 기준 바를 그림
  python3 progress_bar.py /tmp/test.log --total 120 --pattern "PASSED"

  # 분모를 모르면 카운트 + 로그 마지막 줄만 보여줌 (가짜 퍼센트를 만들지 않음)
  python3 progress_bar.py /tmp/install.log --pattern "^added"

  # 현재 상태를 한 번만 출력 (모델이 대화 보고에 바를 인용할 때 사용)
  python3 progress_bar.py /tmp/test.log --total 120 --pattern "PASSED" --once
"""
import argparse
import re
import sys
import time

BAR_LEN = 30


def read_state(path, pattern):
    count = 0
    last_line = ""
    try:
        with open(path, "r", errors="replace") as f:
            for line in f:
                stripped = line.strip()
                if stripped:
                    last_line = stripped
                if pattern.search(line):
                    count += 1
    except FileNotFoundError:
        pass
    return count, last_line


def render(count, total, last_line, elapsed):
    if total:
        ratio = min(count / total, 1.0)
        filled = int(BAR_LEN * ratio)
        bar = "█" * filled + "░" * (BAR_LEN - filled)
        return f"[{bar}] {count}/{total} ({ratio * 100:3.0f}%) · {elapsed}s"
    # 분모를 모르면 바 대신 사실만: 카운트, 경과, 마지막 줄
    tail = (last_line[:50] + "…") if len(last_line) > 50 else last_line
    return f"[{count}건] · {elapsed}s · {tail}"


def main():
    p = argparse.ArgumentParser(description="로그 기반 실시간 진행 바")
    p.add_argument("logfile", help="지켜볼 로그 파일 경로")
    p.add_argument("--total", type=int, default=None, help="전체 건수 (알 때만)")
    p.add_argument("--pattern", default=".", help="1건으로 셀 줄의 정규식 (기본: 모든 줄)")
    p.add_argument("--interval", type=float, default=0.5, help="갱신 주기(초)")
    p.add_argument("--once", action="store_true", help="한 번만 출력하고 종료")
    args = p.parse_args()

    pattern = re.compile(args.pattern)
    start = time.time()

    if args.once:
        count, last_line = read_state(args.logfile, pattern)
        print(render(count, args.total, last_line, 0))
        return

    stalled_since = None
    prev_count = -1
    try:
        while True:
            count, last_line = read_state(args.logfile, pattern)
            elapsed = int(time.time() - start)
            line = render(count, args.total, last_line, elapsed)

            if count == prev_count:
                if stalled_since is None:
                    stalled_since = time.time()
                elif time.time() - stalled_since > 30:
                    line += " ⚠ 30초째 변화 없음"
            else:
                stalled_since = None
            prev_count = count

            sys.stdout.write("\r\033[K" + line)
            sys.stdout.flush()

            if args.total and count >= args.total:
                sys.stdout.write("\n완료.\n")
                return
            time.sleep(args.interval)
    except KeyboardInterrupt:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
