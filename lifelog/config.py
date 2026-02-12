# path: /lifelog/lifelog/config.py
from pathlib import Path

# 앱 제목(출력용)
APP_TITLE = "LifeLog CLI"

# Path는 문자열 경로보다 안전하다.
# OS가 달라도 `/` 결합을 자동으로 처리해준다.
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "lifelog.csv"

# 삭제된 항목을 보관하는 파일(간단한 휴지통)
TRASH_FILE = DATA_DIR / "trash.csv"

# write(덮어쓰기) 전에 백업을 쌓아두는 폴더
BACKUP_DIR = DATA_DIR / "backups"

CSV_HEADERS = [
    "entry_id",
    "date",
    "mood",
    "sleep_hours",
    "exercise_min",
    "tags",
    "note",
]

DEFAULT_LIST_LIMIT = 10

# 샘플 데이터 생성 시드를 고정한다.
# 같은 시드 -> 같은 샘플(재현 가능)
SAMPLE_SEED = 20260212
