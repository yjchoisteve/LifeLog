# path: /lifelog/lifelog/sample_data.py
from __future__ import annotations

import random
from datetime import date, timedelta
from typing import List

from lifelog.config import SAMPLE_SEED
from lifelog.storage import Entry


def generate_sample_entries(count: int) -> List[Entry]:
    # random.Random(seed)는 "시드 고정" 랜덤 생성기이다.
    # 같은 seed면 같은 결과가 나온다.
    rng = random.Random(SAMPLE_SEED)

    base = date.today()
    tag_pool = ["study", "workout", "coffee", "project", "reading", "family", "work", "rest", "music", "walk"]

    note_candidates = [
        "평범한 하루였다.",
        "컨디션이 좋았다.",
        "집중이 잘 안 됐다.",
        "산책을 했다.",
        "공부 진도가 나갔다.",
        "프로젝트를 조금 정리했다.",
        "일이 많았다.",
        "휴식을 많이 했다.",
    ]

    entries: List[Entry] = []
    for i in range(1, count + 1):
        # 최근 count일을 채우는 방식으로 생성한다.
        day = base - timedelta(days=(count - i))

        mood = rng.randint(1, 5)
        sleep = round(rng.uniform(4.5, 8.5), 1)
        exercise = rng.choice([0, 0, 15, 20, 30, 40, 50, 60])

        # 태그는 0~3개
        k = rng.randint(0, 3)
        tags = rng.sample(tag_pool, k=k) if k else []
        tags_field = "|".join(tags)

        note = rng.choice(note_candidates)

        e: Entry = {
            "entry_id": str(i),
            "date": day.isoformat(),
            "mood": str(mood),
            "sleep_hours": str(sleep),
            "exercise_min": str(exercise),
            "tags": tags_field,
            "note": note,
        }
        entries.append(e)

    return entries
