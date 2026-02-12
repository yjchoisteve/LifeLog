# path: /lifelog/lifelog/ui.py
from __future__ import annotations

from datetime import date
from typing import List

from lifelog.analytics import (
    basic_summary,
    filter_by_date_range,
    filter_by_note_keyword,
    filter_by_tag,
    monthly_summary,
    sort_entries_by_date_then_id,
    weekly_summary,
)
from lifelog.config import DEFAULT_LIST_LIMIT, DATA_FILE
from lifelog.reporting import (
    export_entries_as_text,
    format_entry_brief,
    format_entry_full,
    format_summary_lines,
)
from lifelog.sample_data import generate_sample_entries
from lifelog.storage import (
    Entry,
    append_entry,
    delete_entry_by_id,
    find_entry_by_id,
    next_entry_id,
    read_entries,
    write_entries,
)
from lifelog.utils import pause, yes_no
from lifelog.validators import (
    ask_until_valid,
    parse_date_yyyy_mm_dd,
    parse_float_range,
    parse_int_in_range,
    parse_int_min,
    parse_tags,
    safe_input,
)


def run_cli() -> None:
    # CLI는 "무한 루프"로 메뉴를 반복해서 보여준다.
    # 사용자가 0을 선택하면 break로 루프를 빠져나간다.
    while True:
        print()
        print("========================================")
        print("LifeLog 메뉴이다.")
        print("1) 기록 추가")
        print("2) 기록 목록(최근 N개)")
        print("3) 검색: 태그")
        print("4) 검색: 날짜 범위")
        print("5) 검색: 메모 키워드")
        print("6) 통계: 전체 요약")
        print("7) 통계: 주간 요약")
        print("8) 통계: 월간 요약")
        print("9) 기록 수정")
        print("10) 기록 삭제")
        print("11) 요약을 TXT로 내보내기")
        print("12) 검색 결과 TXT로 내보내기")
        print("13) 샘플 데이터 생성(덮어쓰기/추가)")
        print("0) 종료")
        print("========================================")

        choice = safe_input("선택> ").strip()

        if choice == "1":
            handle_add()
        elif choice == "2":
            handle_list()
        elif choice == "3":
            handle_search_tag()
        elif choice == "4":
            handle_search_date_range()
        elif choice == "5":
            handle_search_note()
        elif choice == "6":
            handle_summary()
        elif choice == "7":
            handle_weekly()
        elif choice == "8":
            handle_monthly()
        elif choice == "9":
            handle_edit()
        elif choice == "10":
            handle_delete()
        elif choice == "11":
            handle_export_summary()
        elif choice == "12":
            handle_export_filtered()
        elif choice == "13":
            handle_generate_sample()
        elif choice == "0":
            print("종료한다.")
            break
        else:
            print("알 수 없는 선택이다.")


def handle_add() -> None:
    entries = read_entries()
    new_id = next_entry_id(entries)

    print()
    print("기록 추가이다.")
    print("date를 비우면 오늘 날짜를 사용한다.")

    raw_date = safe_input("date(YYYY-MM-DD, 엔터=오늘)> ").strip()
    if raw_date == "":
        d = date.today().isoformat()
    else:
        d = ask_until_valid("date(YYYY-MM-DD)> ", parse_date_yyyy_mm_dd)

    mood = ask_until_valid("mood(1~5)> ", lambda s: parse_int_in_range(s, 1, 5))
    sleep_h = ask_until_valid("sleep_hours(0~24, 예: 6.5)> ", lambda s: parse_float_range(s, 0.0, 24.0))
    ex_min = ask_until_valid("exercise_min(0 이상)> ", lambda s: parse_int_min(s, 0))
    tags = ask_until_valid("tags(쉼표로 구분, 예: study, workout)> ", parse_tags, allow_empty=True)
    note = safe_input("note(메모)> ").rstrip("\n")

    entry: Entry = {
        "entry_id": str(new_id),
        "date": str(d),
        "mood": str(mood),
        "sleep_hours": str(sleep_h),
        "exercise_min": str(ex_min),
        "tags": str(tags),
        "note": note,
    }

    append_entry(entry)
    print(f"추가 완료이다. entry_id={new_id}")


def handle_list() -> None:
    entries = sort_entries_by_date_then_id(read_entries())

    if not entries:
        print("기록이 없다.")
        return

    limit_raw = safe_input(f"몇 개를 볼지 입력(엔터={DEFAULT_LIST_LIMIT})> ").strip()
    limit = DEFAULT_LIST_LIMIT
    if limit_raw.isdigit():
        limit = int(limit_raw)

    recent = entries[-limit:]

    print()
    print(f"최근 {len(recent)}개 기록이다.")
    print("----------------------------------------")

    # enumerate는 (번호, 원소)를 같이 꺼내오는 문법이다.
    # reversed(recent)는 "역순 iterator"를 만든다.
    for i, e in enumerate(reversed(recent), start=1):
        print(format_entry_brief(i, e))


def handle_search_tag() -> None:
    tag = safe_input("검색할 태그(예: study)> ").strip()
    entries = sort_entries_by_date_then_id(read_entries())
    found = filter_by_tag(entries, tag)

    print()
    print(f"태그 '{tag}' 검색 결과 {len(found)}건이다.")
    print("----------------------------------------")
    for i, e in enumerate(found, start=1):
        print(format_entry_brief(i, e))


def handle_search_date_range() -> None:
    start = ask_until_valid("시작 날짜(YYYY-MM-DD)> ", parse_date_yyyy_mm_dd)
    end = ask_until_valid("끝 날짜(YYYY-MM-DD)> ", parse_date_yyyy_mm_dd)

    entries = sort_entries_by_date_then_id(read_entries())
    found = filter_by_date_range(entries, str(start), str(end))

    print()
    print(f"날짜 범위 {start} ~ {end} 검색 결과 {len(found)}건이다.")
    print("----------------------------------------")
    for i, e in enumerate(found, start=1):
        print(format_entry_brief(i, e))


def handle_search_note() -> None:
    keyword = safe_input("메모(note)에서 찾을 키워드> ").strip()
    entries = sort_entries_by_date_then_id(read_entries())
    found = filter_by_note_keyword(entries, keyword)

    print()
    print(f"키워드 '{keyword}' 검색 결과 {len(found)}건이다.")
    print("----------------------------------------")
    for i, e in enumerate(found, start=1):
        print(format_entry_brief(i, e))


def handle_summary() -> None:
    entries = sort_entries_by_date_then_id(read_entries())
    s = basic_summary(entries)

    print()
    print("전체 요약 통계이다.")
    print("----------------------------------------")
    for line in format_summary_lines(s):
        print(line)


def handle_weekly() -> None:
    entries = sort_entries_by_date_then_id(read_entries())
    rows = weekly_summary(entries)

    if not rows:
        print("주간 요약을 만들 데이터가 없다.")
        return

    print()
    print("주간 요약이다.")
    print("----------------------------------------")
    for r in rows:
        print(
            f"{r['week']} | count={r['count']} | avg_mood={r['avg_mood']} | "
            f"avg_sleep={r['avg_sleep']} | avg_ex={r['avg_exercise']}"
        )


def handle_monthly() -> None:
    entries = sort_entries_by_date_then_id(read_entries())
    rows = monthly_summary(entries)

    if not rows:
        print("월간 요약을 만들 데이터가 없다.")
        return

    print()
    print("월간 요약이다.")
    print("----------------------------------------")
    for r in rows:
        print(
            f"{r['month']} | count={r['count']} | avg_mood={r['avg_mood']} | "
            f"avg_sleep={r['avg_sleep']} | avg_ex={r['avg_exercise']}"
        )


def handle_edit() -> None:
    entries = read_entries()
    if not entries:
        print("수정할 기록이 없다.")
        return

    raw_id = safe_input("수정할 entry_id> ").strip()
    if not raw_id.isdigit():
        print("entry_id는 정수여야 한다.")
        return

    target = find_entry_by_id(entries, int(raw_id))
    if target is None:
        print("해당 entry_id를 찾지 못했다.")
        return

    print("현재 값이다. (엔터=유지)")
    for line in format_entry_full(target):
        print(line)

    # 수정은 "빈 입력이면 유지" 규칙을 쓴다.
    new_date = safe_input(f"date({target['date']})> ").strip()
    if new_date:
        d, err = parse_date_yyyy_mm_dd(new_date)
        if err:
            print(f"날짜 오류: {err}")
            return
        target["date"] = str(d)

    new_mood = safe_input(f"mood({target['mood']})> ").strip()
    if new_mood:
        v, err = parse_int_in_range(new_mood, 1, 5)
        if err:
            print(f"mood 오류: {err}")
            return
        target["mood"] = str(v)

    new_sleep = safe_input(f"sleep_hours({target['sleep_hours']})> ").strip()
    if new_sleep:
        v, err = parse_float_range(new_sleep, 0.0, 24.0)
        if err:
            print(f"sleep_hours 오류: {err}")
            return
        target["sleep_hours"] = str(v)

    new_ex = safe_input(f"exercise_min({target['exercise_min']})> ").strip()
    if new_ex:
        v, err = parse_int_min(new_ex, 0)
        if err:
            print(f"exercise_min 오류: {err}")
            return
        target["exercise_min"] = str(v)

    new_tags = safe_input(f"tags({target['tags']})> ").strip()
    if new_tags:
        v, err = parse_tags(new_tags)
        if err:
            print(f"tags 오류: {err}")
            return
        target["tags"] = str(v)

    new_note = safe_input(f"note({target['note']})> ")
    if new_note.strip() != "":
        target["note"] = new_note.rstrip("\n")

    # write_entries는 백업을 남긴다.
    write_entries(entries, backup=True)
    print("수정 완료이다.")


def handle_delete() -> None:
    entries = read_entries()
    if not entries:
        print("삭제할 기록이 없다.")
        return

    raw_id = safe_input("삭제할 entry_id> ").strip()
    if not raw_id.isdigit():
        print("entry_id는 정수여야 한다.")
        return

    target = find_entry_by_id(entries, int(raw_id))
    if target is None:
        print("해당 entry_id를 찾지 못했다.")
        return

    print("삭제 대상이다.")
    for line in format_entry_full(target):
        print(line)

    confirm = safe_input("정말 삭제할지 확인(y/N)> ")
    if not yes_no(confirm):
        print("삭제를 취소한다.")
        return

    ok = delete_entry_by_id(entries, int(raw_id))
    if ok:
        # 삭제도 write가 필요하므로 백업이 생성된다.
        write_entries(entries, backup=True)
        print("삭제 완료이다. (trash.csv에 기록됨)")
    else:
        print("삭제 실패이다.")


def handle_export_summary() -> None:
    entries = sort_entries_by_date_then_id(read_entries())
    s = basic_summary(entries)
    lines = format_summary_lines(s)

    out_path = DATA_FILE.parent / "summary.txt"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"내보내기 완료이다: {out_path}")


def handle_export_filtered() -> None:
    print()
    print("내보낼 검색 타입을 선택한다.")
    print("1) 태그")
    print("2) 날짜 범위")
    print("3) 메모 키워드")

    kind = safe_input("선택> ").strip()

    entries = sort_entries_by_date_then_id(read_entries())
    found: List[Entry] = []
    title = "export"

    if kind == "1":
        tag = safe_input("태그> ").strip()
        found = filter_by_tag(entries, tag)
        title = f"export_by_tag:{tag}"
    elif kind == "2":
        start = ask_until_valid("시작 날짜(YYYY-MM-DD)> ", parse_date_yyyy_mm_dd)
        end = ask_until_valid("끝 날짜(YYYY-MM-DD)> ", parse_date_yyyy_mm_dd)
        found = filter_by_date_range(entries, str(start), str(end))
        title = f"export_by_date:{start}~{end}"
    elif kind == "3":
        keyword = safe_input("키워드> ").strip()
        found = filter_by_note_keyword(entries, keyword)
        title = f"export_by_keyword:{keyword}"
    else:
        print("알 수 없는 선택이다.")
        return

    lines = export_entries_as_text(found, title=title)
    out_path = DATA_FILE.parent / "export.txt"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"내보내기 완료이다: {out_path} (총 {len(found)}건)")


def handle_generate_sample() -> None:
    print()
    print("샘플 데이터 생성이다.")
    print("1) 덮어쓰기 (기존 데이터 삭제)")
    print("2) 추가 (기존 데이터 유지)")
    mode = safe_input("선택(기본=2)> ").strip()

    count_raw = safe_input("생성 개수(예: 30)> ").strip()
    count = 30
    if count_raw.isdigit():
        count = int(count_raw)

    new_entries = generate_sample_entries(count)

    if mode == "1":
        # 덮어쓰기는 ID를 1..count로 둔다.
        # write 전에 백업이 생성된다.
        write_entries(new_entries, backup=True)
        print(f"덮어쓰기 완료이다. 총 {len(new_entries)}건이다.")
        return

    # 추가 모드: 기존 entry_id와 충돌하지 않도록 재부여한다.
    entries = read_entries()
    max_id = 0
    for e in entries:
        v = e.get("entry_id", "")
        if v.isdigit():
            max_id = max(max_id, int(v))

    for idx, e in enumerate(new_entries, start=1):
        e["entry_id"] = str(max_id + idx)
        append_entry(e)

    print(f"추가 완료이다. {len(new_entries)}건을 추가했다.")
