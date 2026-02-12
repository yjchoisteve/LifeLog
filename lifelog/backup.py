# path: /lifelog/lifelog/backup.py
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from lifelog.config import BACKUP_DIR, DATA_FILE


def make_backup_if_exists() -> None:
    # 백업은 "덮어쓰기 전에" 하는 것이 목적이다.
    # 파일이 없으면 백업할 것도 없다.
    if not DATA_FILE.exists():
        return

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    # 파일명에 타임스탬프를 넣어서 충돌을 피한다.
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"lifelog_{ts}.csv"

    # shutil.copy2는 메타데이터(수정 시간 등)까지 최대한 보존하며 복사한다.
    shutil.copy2(DATA_FILE, backup_path)
