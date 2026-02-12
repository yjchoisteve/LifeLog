# LifeLog CLI — CSV 기록 + 검색 + 통계 + 백업

데이터를 `data/lifelog.csv`에 저장하고, 터미널 메뉴로 **추가/수정/삭제/검색/통계/내보내기**를 수행하는 프로젝트이다.

## 바로 실행

```bash
cd lifelog
python main.py
```

처음 실행하면 `data/lifelog.csv`가 자동 생성된다.

## 기능 요약

- 기록 추가(자동 ID)
- 최근 N개 목록 출력(번호 붙이기)
- 수정(엔터=유지)
- 삭제(삭제 전 확인 + 삭제 내역은 `data/trash.csv`로 이동)
- 검색
  - 태그 검색
  - 날짜 범위 검색
  - 메모(note) 키워드 검색
- 통계
  - 전체 요약(평균 수면, 평균 운동, 기분 분포, 상위 태그)
  - 주간 요약(ISO week 기준)
  - 월간 요약(YYYY-MM 기준)
  - 최근 연속 운동 일수(단순 streak)
- 내보내기
  - `data/summary.txt`로 요약 저장
  - 필터 결과를 `data/export.txt`로 저장
- 자동 백업
  - 파일을 덮어쓰기(write)하기 전에 `data/backups/`에 타임스탬프 파일로 백업한다.

## CSV 스키마

- entry_id: 정수(자동 증가)
- date: YYYY-MM-DD
- mood: 1~5
- sleep_hours: 0~24 실수
- exercise_min: 0 이상 정수
- tags: `|`로 구분된 문자열(예: `study|workout`)
- note: 메모(쉼표/공백 포함 가능)

## 학습 포인트

- dict: 한 행(row)을 dict 하나로 표현한다.
- list: 여러 행을 list로 들고 정렬/필터한다.
- tuple: (값, 오류) 반환 패턴으로 입력 검증을 단순화한다.
- enumerate: 목록을 보기 좋게 번호 붙여 출력한다.
- csv 모듈: 쉼표/따옴표/줄바꿈이 포함된 note도 안전하게 저장한다.
