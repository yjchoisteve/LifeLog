# path: /lifelog/lifelog/analytics.py
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Tuple

from lifelog.storage import Entry
from lifelog.utils import to_float_safe, to_int_safe


def parse_tags(tags_field: str) -> List[str]:
    # tags는 내부적으로 "a|b|c"로 저장한다.
    text = (tags_field or "").strip()
    if not text:
        return []
    return [t for t in text.split("|") if t]


def sort_entries_by_date_then_id(entries: List[Entry]) -> List[Entry]:
    # 날짜가 YYYY-MM-DD이면 문자열 정렬만으로도 날짜 순서가 맞는다.
    # 같은 날짜일 때는 entry_id로 정렬해서 출력이 흔들리지 않게 한다.
    return sorted(entries, key=lambda e: (e.get("date", ""), to_int_safe(e.get("entry_id", "0"))))


def basic_summary(entries: List[Entry]) -> Dict[str, object]:
    total = len(entries)

    # 데이터가 없을 때도 "형태가 고정된 dict"를 반환한다.
    # 이렇게 하면 UI에서 key가 없어서 터지는 일이 줄어든다.
    if total == 0:
        return {
            "total_entries": 0,
            "avg_sleep": 0.0,
            "avg_exercise": 0.0,
            "mood_dist": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
            "top_tags": [],
            "best_mood_days": [],
            "worst_mood_days": [],
            "exercise_streak": 0,
        }

    sum_sleep = 0.0
    sum_ex = 0
    mood_dist: Dict[int, int] = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    tag_freq: Dict[str, int] = defaultdict(int)

    best_days: List[Tuple[str, int, str]] = []
    worst_days: List[Tuple[str, int, str]] = []

    for e in entries:
        mood = to_int_safe(e.get("mood", "0"))
        if mood in mood_dist:
            mood_dist[mood] += 1

        sum_sleep += to_float_safe(e.get("sleep_hours", "0"))
        sum_ex += to_int_safe(e.get("exercise_min", "0"))

        for t in parse_tags(e.get("tags", "")):
            tag_freq[t] += 1

        d = e.get("date", "")
        note = e.get("note", "")

        # tuple로 (date, mood, note) 묶어서 저장한다.
        # note는 너무 길면 줄여서 담는다.
        note_short = (note[:30] + "…") if len(note) > 30 else note

        if mood == 5:
            best_days.append((d, mood, note_short))
        if mood == 1:
            worst_days.append((d, mood, note_short))

    avg_sleep = sum_sleep / total
    avg_ex = sum_ex / total

    # tag_freq.items()는 (tag, count) 튜플의 iterable이다.
    # 정렬 기준을 (-count, tag)로 두면 count 내림차순, tag 오름차순이 된다.
    top_tags = sorted(tag_freq.items(), key=lambda kv: (-kv[1], kv[0]))[:10]

    return {
        "total_entries": total,
        "avg_sleep": round(avg_sleep, 2),
        "avg_exercise": round(avg_ex, 2),
        "mood_dist": mood_dist,
        "top_tags": top_tags,
        "best_mood_days": best_days[:10],
        "worst_mood_days": worst_days[:10],
        "exercise_streak": exercise_streak_days(entries),
    }


def weekly_summary(entries: List[Entry]) -> List[Dict[str, object]]:
    # ISO 주차 기준(예: 2026-W07)으로 묶는다.
    buckets: Dict[str, Dict[str, object]] = {}

    for e in entries:
        d = e.get("date", "")
        if not d:
            continue

        try:
            dt = datetime.strptime(d, "%Y-%m-%d").date()
        except ValueError:
            continue

        iso_year, iso_week, _ = dt.isocalendar()
        key = f"{iso_year}-W{iso_week:02d}"

        if key not in buckets:
            buckets[key] = {"week": key, "count": 0, "sum_sleep": 0.0, "sum_ex": 0, "sum_mood": 0}

        b = buckets[key]
        b["count"] = int(b["count"]) + 1
        b["sum_sleep"] = float(b["sum_sleep"]) + to_float_safe(e.get("sleep_hours", "0"))
        b["sum_ex"] = int(b["sum_ex"]) + to_int_safe(e.get("exercise_min", "0"))
        b["sum_mood"] = int(b["sum_mood"]) + to_int_safe(e.get("mood", "0"))

    rows: List[Dict[str, object]] = []
    for key in sorted(buckets.keys()):
        b = buckets[key]
        cnt = int(b["count"])

        rows.append(
            {
                "week": b["week"],
                "count": cnt,
                "avg_sleep": round(float(b["sum_sleep"]) / cnt, 2) if cnt else 0.0,
                "avg_exercise": round(int(b["sum_ex"]) / cnt, 2) if cnt else 0.0,
                "avg_mood": round(int(b["sum_mood"]) / cnt, 2) if cnt else 0.0,
            }
        )

    return rows


def monthly_summary(entries: List[Entry]) -> List[Dict[str, object]]:
    # YYYY-MM(월) 기준으로 묶는다.
    buckets: Dict[str, Dict[str, object]] = {}

    for e in entries:
        d = e.get("date", "")
        if len(d) < 7:
            continue
        month_key = d[:7]  # "YYYY-MM"

        if month_key not in buckets:
            buckets[month_key] = {"month": month_key, "count": 0, "sum_sleep": 0.0, "sum_ex": 0, "sum_mood": 0}

        b = buckets[month_key]
        b["count"] = int(b["count"]) + 1
        b["sum_sleep"] = float(b["sum_sleep"]) + to_float_safe(e.get("sleep_hours", "0"))
        b["sum_ex"] = int(b["sum_ex"]) + to_int_safe(e.get("exercise_min", "0"))
        b["sum_mood"] = int(b["sum_mood"]) + to_int_safe(e.get("mood", "0"))

    rows: List[Dict[str, object]] = []
    for key in sorted(buckets.keys()):
        b = buckets[key]
        cnt = int(b["count"])

        rows.append(
            {
                "month": b["month"],
                "count": cnt,
                "avg_sleep": round(float(b["sum_sleep"]) / cnt, 2) if cnt else 0.0,
                "avg_exercise": round(int(b["sum_ex"]) / cnt, 2) if cnt else 0.0,
                "avg_mood": round(int(b["sum_mood"]) / cnt, 2) if cnt else 0.0,
            }
        )

    return rows


def exercise_streak_days(entries: List[Entry]) -> int:
    # "최근 날짜부터" 연속으로 exercise_min > 0인 날의 개수를 센다.
    # 날짜별로 운동 여부를 True/False로 압축한 뒤 역순으로 계산한다.
    sorted_entries = sort_entries_by_date_then_id(entries)
    if not sorted_entries:
        return 0

    day_has_ex: Dict[str, bool] = {}
    for e in sorted_entries:
        d = e.get("date", "")
        if not d:
            continue

        ex = to_int_safe(e.get("exercise_min", "0"))
        if d not in day_has_ex:
            day_has_ex[d] = False
        if ex > 0:
            day_has_ex[d] = True

    days = sorted(day_has_ex.keys(), reverse=True)
    streak = 0
    for d in days:
        if day_has_ex[d]:
            streak += 1
        else:
            break
    return streak


def filter_by_tag(entries: List[Entry], tag: str) -> List[Entry]:
    t = (tag or "").strip().lower()
    if not t:
        return []

    out: List[Entry] = []
    for e in entries:
        tags = parse_tags(e.get("tags", ""))
        if t in [x.lower() for x in tags]:
            out.append(e)
    return out


def filter_by_date_range(entries: List[Entry], start: str, end: str) -> List[Entry]:
    s = (start or "").strip()
    ed = (end or "").strip()
    if not s or not ed:
        return []

    out: List[Entry] = []
    for e in entries:
        d = (e.get("date", "") or "").strip()
        if s <= d <= ed:
            out.append(e)
    return out


def filter_by_note_keyword(entries: List[Entry], keyword: str) -> List[Entry]:
    # 메모(note)에 keyword가 포함되는 항목을 찾는다.
    # 대소문자 무시(소문자로 통일 후 비교)
    k = (keyword or "").strip().lower()
    if not k:
        return []

    out: List[Entry] = []
    for e in entries:
        note = (e.get("note", "") or "").lower()
        if k in note:
            out.append(e)
    return out
