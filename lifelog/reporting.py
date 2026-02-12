# path: /lifelog/lifelog/reporting.py
from __future__ import annotations

from typing import Dict, List, Tuple

from lifelog.storage import Entry


def format_entry_brief(i: int, e: Entry) -> str:
    # dict.get은 키가 없을 때 기본값을 줄 수 있다.
    eid = e.get("entry_id", "")
    d = e.get("date", "")
    mood = e.get("mood", "")
    sleep_h = e.get("sleep_hours", "")
    ex = e.get("exercise_min", "")
    tags = e.get("tags", "")
    note = e.get("note", "")

    note_short = (note[:40] + "…") if len(note) > 40 else note

    return f"[{i}] id={eid} date={d} mood={mood} sleep={sleep_h} ex={ex} tags={tags} note={note_short}"


def format_entry_full(e: Entry) -> List[str]:
    # 한 엔트리를 여러 줄 문자열(list)로 만들어 반환한다.
    lines: List[str] = []
    lines.append("----------------------------------------")
    for k in ["entry_id", "date", "mood", "sleep_hours", "exercise_min", "tags", "note"]:
        lines.append(f"{k}: {e.get(k, '')}")
    lines.append("----------------------------------------")
    return lines


def format_summary_lines(s: Dict[str, object]) -> List[str]:
    # 분석 결과(dict)를 사람이 읽기 좋은 텍스트로 바꾸는 함수이다.
    lines: List[str] = []

    lines.append(f"total_entries: {s.get('total_entries', 0)}")
    lines.append(f"avg_sleep: {s.get('avg_sleep', 0.0)}")
    lines.append(f"avg_exercise: {s.get('avg_exercise', 0.0)}")
    lines.append(f"exercise_streak: {s.get('exercise_streak', 0)}")

    mood_dist = s.get("mood_dist", {})
    lines.append("mood_dist:")
    for k in [1, 2, 3, 4, 5]:
        lines.append(f"  {k}: {mood_dist.get(k, 0)}")

    lines.append("top_tags:")
    top_tags = s.get("top_tags", [])
    if not top_tags:
        lines.append("  (none)")
    else:
        for tag, cnt in top_tags:
            lines.append(f"  {tag}: {cnt}")

    lines.append("best_mood_days(mood=5):")
    best = s.get("best_mood_days", [])
    if not best:
        lines.append("  (none)")
    else:
        for d, mood, note in best:
            lines.append(f"  {d} mood={mood} note={note}")

    lines.append("worst_mood_days(mood=1):")
    worst = s.get("worst_mood_days", [])
    if not worst:
        lines.append("  (none)")
    else:
        for d, mood, note in worst:
            lines.append(f"  {d} mood={mood} note={note}")

    return lines


def export_entries_as_text(entries: List[Entry], title: str = "export") -> List[str]:
    # 필터 결과를 TXT로 내보낼 때 쓰는 함수이다.
    lines: List[str] = []
    lines.append(f"{title}")
    lines.append("=" * len(title))

    if not entries:
        lines.append("(empty)")
        return lines

    for i, e in enumerate(entries, start=1):
        lines.append(format_entry_brief(i, e))

    return lines
