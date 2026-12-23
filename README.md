# 몽탱이월드 · PoE 2 시즌 노트

[캐릭터](https://sinbumu.github.io/poe2-1.0-chayula-builds/) · [거래소](https://sinbumu.github.io/poe2-1.0-chayula-builds/trade.html) · [빌드 비교](https://sinbumu.github.io/poe2-1.0-chayula-builds/builds.html) · [빠구리 전환 수첩](https://sinbumu.github.io/poe2-1.0-chayula-builds/doedre.html) · [실전 수첩](https://sinbumu.github.io/poe2-1.0-chayula-builds/field.html) · [파밍 일지](https://sinbumu.github.io/poe2-1.0-chayula-builds/farm.html) · [변경 기록](https://sinbumu.github.io/poe2-1.0-chayula-builds/history.html)

PoE 2 1.0.0 · Conquerors of Wraeclast 일반 거래 리그. 장비와 젬, 전직, 빌드 선택, 파밍 실험을 한 시즌 동안 기록하는 개인용 공개 사이트입니다. 닌자와 거래소 데이터는 확인한 시점의 값입니다. 시세나 프로필을 자동 수집하지 않습니다.

## 기록을 갱신할 때

1. KST 기준 날짜와 레벨, 진행 구간, 전직 포인트, 남은 화폐와 불편한 점을 확인합니다. 프로필 반영이 늦으면 최신 게임 화면이나 새 PoB를 우선합니다. 사냥터의 주력 세트 저항과 정신력을 확인하고 지역 페널티를 두 번 적용하지 않습니다.
2. [현재 상태](notes/current.json)에서 장착 장비와 능력치, 다음 행동을 갱신합니다. `uncapped` 순서는 화염, 냉기, 번개, 카오스입니다. 상한 적용 전 값이 추정치라면 출처와 유의점을 기록합니다. 첫 화면과 계산기는 이 값을 공유합니다. `ascendancy`는 배정한 전직 점수, `available`은 획득한 전체 점수입니다. `gems`에는 현재 연결과 사용법을 기록합니다.
3. [거래 검색](notes/trades.json)의 그룹별 첫 검색이 첫 화면 추천입니다. `priorities` 배열은 그룹 ID를 교체 순서대로 나열합니다. 검색은 [표시 이름, 원문 번호 또는 전체 URL] 형식입니다. 번호는 [원문](notes/season.md)의 61레벨 카카오 링크 1~13이며 투구 룬 2개도 포함합니다. 새 검색은 해당 위치에 카카오 거래소의 전체 `?q=` URL을 한 번만 입력합니다. 장비의 요구 레벨 상한은 현재 레벨을 사용합니다. 나중에 쓸 장비는 해당 그룹의 `maxLevel`에 상한을 따로 지정하고 실제 매물과 환율을 다시 확인합니다. 조건 표시는 URL에서 생성되며 새 옵션 ID는 `season.py`의 `STAT_NAMES`에 추가합니다.
4. [일지](notes/journal.json)에서 `changes`에 날짜·진행·변경 전후·판단 이유를 담은 객체를 시간순으로 추가합니다. 키는 `date` (YYYY-MM-DD), `stage`, `change`, `reason`입니다. 전직이나 빌드 전환 때는 예산, 반복 조작, 맵핑, 희귀 몬스터와 보스 처리 시간도 함께 비교합니다.
5. 파밍 화면에서 복사한 JSON을 프로젝트 대화로 전달하면 `runs`에 추가할 수 있습니다. 입력값은 브라우저에 저장되지 않습니다. 이 사이트에서는 GitHub로 직접 전송하지 않습니다. 비어 있는 선택 항목은 `null`로 두고 미측정과 실제 0을 구분합니다.

지도 준비와 정리까지 포함한 총 소요 시간을 분으로 적습니다. 회수는 획득 화폐와 판매 완료 금액, 투입은 지도와 소모품 비용입니다. 같은 시점의 엑잘 기준으로 환산합니다. 시간당 순수익은 `(회수 − 투입) × 60 ÷ 총 소요 분`입니다. 고가 단발 드롭과 미판매품은 비고에 분리합니다.

## 빠구리 전환 수첩

[빠구리 수첩](doedre.py)은 인게임 구매품 기준 96레벨 전환 준비를 다룹니다. [PoB](assets/EW40-Ready-96.xml) · [가져오기 코드](assets/EW40-Ready-96.txt) · [패시브 지도](assets/EW40-Tree.svg). 기존 방패는 트리 01과 장비 01을 선택하고, 보강 전은 장비 02로 비교합니다. 잔티피를 사용할 때만 트리 02와 장비 03을 함께 선택합니다. 체크리스트는 브라우저에 저장합니다. [거래소 검색 링크](notes/doedre.json)는 대체품 검색용이며 캐릭터 실착 기록과 구분합니다.

## 이관 자료

[2026-12-13 시즌 노트](notes/season.md)는 52,747바이트의 UTF-8 원문입니다. 당시 기록은 보존하고 다음 상태를 JSON에 반영합니다. 60레벨 최초 장비·젬과 검색 16개는 변경 기록에, 61레벨 구매 조합은 변경 기록에, 당시 빌드 표본과 가이드는 빌드 비교에 표시합니다. 이미지 두 장은 사이트용으로 생성한 일러스트입니다.

## 빌드와 배포

Python 3.11 이상에서 별도 패키지 없이 실행합니다.

```sh
python build.py
python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

[로컬 미리보기](http://127.0.0.1:8000/)에서 작은 화면과 데스크톱을 점검합니다. 빌드는 원문 SHA-256, 검색 쿼리, 사이트 내부 경로와 앵커, 거래 링크 출력, 파밍 필수 수치를 확인합니다. 공개 파일에 계정 인증 정보, PC 경로, 원본 대화나 비공개 캡처를 넣지 않습니다.

큰 장비 교체, 전직, 빌드 전환, 파밍 실험 정리 등 의미 있는 변경을 묶어 검증한 뒤 커밋합니다. `main`에 push하면 [Actions](../../actions/workflows/pages.yml)가 다시 검증하고 `_site/`만 GitHub Pages에 배포합니다. 실행 결과와 공개 페이지에서 변경 사항을 확인합니다.
