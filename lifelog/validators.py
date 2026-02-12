# path: /lifelog/lifelog/validators.py
from __future__ import annotations

from datetime import datetime
from typing import Callable, Optional, Tuple


# (값, 오류메시지) 형태로 반환한다.
# tuple을 쓰면 "함수 결과 2개"를 깔끔하게 돌려줄 수 있다.
# - 성공: (정상값, None)
# - 실패: (None, "오류 설명")
ParseResultStr = Tuple[Optional[str], Optional[str]]
ParseResultInt = Tuple[Optional[int], Optional[str]]
ParseResultFloat = Tuple[Optional[float], Optional[str]]


def parse_date_yyyy_mm_dd(raw: str) -> ParseResultStr:
    raw = raw.strip()
    if not raw:
        return None, "날짜가 비어 있다."

    try:
        dt = datetime.strptime(raw, "%Y-%m-%d")
        return dt.date().isoformat(), None
    except ValueError:
        return None, "날짜 형식이 올바르지 않다. 예) 2026-02-12"


def parse_int_in_range(raw: str, min_v: int, max_v: int) -> ParseResultInt:
    raw = raw.strip()
    if not raw:
        return None, "값이 비어 있다."

    try:
        v = int(raw)
    except ValueError:
        return None, "정수로 변환할 수 없다."

    if v < min_v or v > max_v:
        return None, f"범위를 벗어났다. 허용: {min_v}~{max_v}"

    return v, None


def parse_int_min(raw: str, min_v: int) -> ParseResultInt:
    raw = raw.strip()
    if not raw:
        return None, "값이 비어 있다."

    try:
        v = int(raw)
    except ValueError:
        return None, "정수로 변환할 수 없다."

    if v < min_v:
        return None, f"최소값 {min_v}보다 작다."

    return v, None


def parse_float_range(raw: str, min_v: float, max_v: float) -> ParseResultFloat:
    raw = raw.strip()
    if not raw:
        return None, "값이 비어 있다."

    try:
        v = float(raw)
    except ValueError:
        return None, "실수로 변환할 수 없다."

    if v < min_v or v > max_v:
        return None, f"범위를 벗어났다. 허용: {min_v}~{max_v}"

    return v, None


def parse_tags(raw: str) -> ParseResultStr:
    # 입력 예: study, workout, coffee
    # 내부 저장: study|workout|coffee
    text = raw.strip()
    if not text:
        return "", None

    # split으로 list를 만든다.
    parts = [p.strip() for p in text.split(",")]

    # dict을 "중복 제거 + 입력 순서 유지" 용도로 쓴다.
    # (파이썬 3.7+에서 dict은 삽입 순서를 유지한다.)
    seen = {}
    for p in parts:
        if p:
            seen[p.lower()] = True

    return "|".join(seen.keys()), None


def safe_input(prompt: str) -> str:
    # 입력 스트림이 끊기면 EOFError가 발생할 수 있다.
    # 예외를 잡고 빈 문자열을 반환하면 프로그램이 덜 터진다.
    try:
        return input(prompt)
    except EOFError:
        return ""


def ask_until_valid(
    prompt: str,
    parser: Callable[[str], Tuple[Optional[object], Optional[str]]],
    allow_empty: bool = False,
) -> object:
    # while True는 "유효한 입력이 들어올 때까지 반복" 패턴이다.
    while True:
        raw = safe_input(prompt)

        # allow_empty=True이면 엔터(빈 값)를 허용한다.
        if allow_empty and raw.strip() == "":
            return ""

        value, err = parser(raw)

        # err가 None이고 value가 None이 아니면 성공으로 본다.
        if err is None and value is not None:
            return value

        # 실패면 이유를 출력하고 다시 입력받는다.
        if err is None:
            err = "값이 올바르지 않다."
        print(f"입력 오류: {err}")
