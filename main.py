# path: /lifelog/main.py
from lifelog.config import APP_TITLE
from lifelog.storage import ensure_data_file
from lifelog.ui import run_cli


def main() -> None:
    # 프로그램 시작 시점에 데이터 파일/폴더가 준비되어 있도록 보장한다.
    # (없으면 생성한다.)
    ensure_data_file()

    print(f"{APP_TITLE} 시작이다.")
    run_cli()


if __name__ == "__main__":
    main()
