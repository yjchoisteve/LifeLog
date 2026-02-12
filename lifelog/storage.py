# path: /lifelog/lifelog/storage.py
from __future__ import annotations

import csv
from typing import Dict, List, Optional

from lifelog.backup import make_backup_if_exists
from lifelog.config import CSV_HEADERS, DATA_DIR, DATA_FILE, TRASH_FILE

# Entry는 "CSV 한 줄"을 dict로 표현한 타입이다.
# 예: {"entry_id": "1", "date": "2026-02-12", ...}
Entry = Dict[str, str]


def ensure_data_file() -> None:
    # data 폴더가 없으면 만든다.
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # lifelog.csv가 없으면 헤더가 있는 빈 CSV를 만든다.
    if not DATA_FILE.exists():
        with DATA_FILE.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writeheader()

    # trash.csv도 동일한 헤더를 사용한다.
    if not TRASH_FILE.exists():
        with TRASH_FILE.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writeheader()


def read_entries() -> List[Entry]:
    ensure_data_file()

    entries: List[Entry] = []
    with DATA_FILE.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        # DictReader는 각 행을 dict로 준다.
        for row in reader:
            normalized: Entry = {}
            for h in CSV_HEADERS:
                # get으로 안전하게 가져오고, 없으면 ""로 처리한다.
                normalized[h] = (row.get(h) or "").strip()
            entries.append(normalized)

    return entries


def write_entries(entries: List[Entry], backup: bool = True) -> None:
    ensure_data_file()

    # 덮어쓰기 전에 백업을 만든다.
    # (원치 않으면 backup=False로 호출한다.)
    if backup:
        make_backup_if_exists()

    with DATA_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()

        for e in entries:
            row: Entry = {}
            for h in CSV_HEADERS:
                row[h] = str(e.get(h, ""))
            writer.writerow(row)


def append_entry(entry: Entry) -> None:
    ensure_data_file()

    # append 모드는 파일 끝에 한 줄 추가한다.
    with DATA_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        row: Entry = {}
        for h in CSV_HEADERS:
            row[h] = str(entry.get(h, ""))
        writer.writerow(row)


def append_to_trash(entry: Entry) -> None:
    # 삭제된 항목을 trash.csv에 저장한다.
    ensure_data_file()

    with TRASH_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        row: Entry = {}
        for h in CSV_HEADERS:
            row[h] = str(entry.get(h, ""))
        writer.writerow(row)


def next_entry_id(entries: List[Entry]) -> int:
    # 기존 entry_id들 중 최댓값을 찾아 +1 한다.
    # entry_id는 문자열로 들어 있으니, 숫자인지 확인(isdigit) 후 int로 변환한다.
    max_id = 0
    for e in entries:
        raw = e.get("entry_id", "")
        if raw.isdigit():
            v = int(raw)
            if v > max_id:
                max_id = v
    return max_id + 1


def find_entry_by_id(entries: List[Entry], entry_id: int) -> Optional[Entry]:
    target = str(entry_id)
    for e in entries:
        if e.get("entry_id", "") == target:
            return e
    return None


def delete_entry_by_id(entries: List[Entry], entry_id: int) -> bool:
    # 삭제는 실제 파일에서 제거하되,
    # 삭제된 항목을 trash.csv에 남긴다(간단한 복구/기록용).
    target = str(entry_id)

    found: Optional[Entry] = None
    for e in entries:
        if e.get("entry_id", "") == target:
            found = e
            break

    if found is None:
        return False

    append_to_trash(found)

    # list에서 원소 제거는 보통 "필터링 후 재할당"이 안전하다.
    entries[:] = [e for e in entries if e.get("entry_id", "") != target]
    return True
