# path: /lifelog/lifelog/utils.py
from __future__ import annotations

import os
from typing import Optional, Tuple


def clear_screen() -> None:
    # 터미널 화면 지우기.
    # - Windows: cls
    # - macOS/Linux: clear
    cmd = "cls" if os.name == "nt" else "clear"
    os.system(cmd)


def pause(msg: str = "엔터를 누르면 계속한다...") -> None:
    # input()은 사용자로부터 문자열 입력을 받는다.
    # 여기서는 "대기" 용도로 사용한다.
    try:
        input(msg)
    except EOFError:
        pass


def safe_strip(s: Optional[str]) -> str:
    # None이 들어와도 안전하게 strip할 수 있도록 만든 함수이다.
    return (s or "").strip()


def to_int_safe(raw: str, default: int = 0) -> int:
    # 숫자 문자열이면 int로 변환하고, 아니면 default를 반환한다.
    r = safe_strip(raw)
    if r.isdigit():
        return int(r)
    return default


def to_float_safe(raw: str, default: float = 0.0) -> float:
    # float 변환은 예외(ValueError)가 날 수 있다.
    r = safe_strip(raw)
    try:
        return float(r)
    except ValueError:
        return default


def yes_no(raw: str) -> bool:
    # y/yes/true 등을 True로 처리한다.
    r = safe_strip(raw).lower()
    return r in ("y", "yes", "true", "1")
