# MCP 및 근거 수집

아래 이름은 이 환경에서 확인된 도구다. 실행 시 현재 메타데이터를 읽는다. 별도 Unreal MCP가 제공되면 적절한 읽기 도구를 우선하고, RiderLink의 Unreal 도구도 활용할 수 있다. 없는 메서드나 자동 변경 이력을 만들어내지 않는다.

이 문서는 작성자가 사실을 확인하는 절차다. 조사에 쓴 진단 파일, 커밋 해시, 원시 로그, 측정 수치와 도구 사용 과정을 보고서에 옮기지 않는다. 최종 본문은 `SKILL.md`의 기본 형식에 맞춰 작업 결과와 문제 해결을 짧고 직관적으로 적는다.

## 다른 컴퓨터에서 실행

- 두 스킬은 프로젝트의 `.agents/skills/` 아래에 함께 둔다. 스킬 간 참조와 references 경로는 각 SKILL.md 기준의 상대 경로다.
- 현재 `.uproject`와 Git 루트에서 실제 경로를 구해 도구에 전달한다. 기존 PC의 절대 경로를 사용하지 않는다.
- Git으로 공유되는 것은 스킬 파일이다. Notion 인증과 Rider/Unreal MCP 연결은 실행하는 컴퓨터에 별도로 준비돼 있어야 한다. 현재 연결을 확인하고, 없으면 가능한 로컬 조사와 초안 작성을 진행하면서 확인하지 못한 범위를 표시한다.
- 토큰이나 PC별 MCP 설정을 이 스킬 폴더에 저장하지 않는다.

## Rider와 Git

알고 있는 프로젝트 경로는 Rider 도구의 `rootFolder`에 전달한다.

| 목적 | 도구 | 주의점 |
| --- | --- | --- |
| VCS 루트 확인 | `mcp__rider__get_repositories` | 프로젝트보다 상위일 수 있음 |
| 미커밋 변경 | `mcp__rider__git_status` | `includeUntracked: true`, hasMoreEntries 확인 |
| 코드 읽기 | `mcp__rider__read_file` | file_path, offset, limit; 잘린 구간 확인 |
| 클래스/함수 확인 | `mcp__rider__search_symbol`, `get_symbol_info` | 이름만 보고 기능을 추측하지 않음 |
| Git 이력/diff | `mcp__rider__execute_terminal_command` | 읽기 명령만 사용, 경로와 인수 안전하게 전달 |

Git 이력 전용 MCP가 없으면 Rider 터미널의 `git log`, `git show`, `git diff`, `git ls-files`를 사용한다. Rider 접근이 실패하면 로컬 셸의 Git/파일 읽기로 전환한다. 대체 도구를 쓴 과정은 보고서에 적지 않고, 중요한 사실을 확인하지 못한 경우에만 해당 작업의 불확실성을 짧게 밝힌다.

조사할 내용:

- 저장소 루트와 프로젝트 접두 경로: `git rev-parse --show-toplevel`, `git rev-parse --show-prefix`.
- 현재 브랜치에서 도달 가능한 보고 기간 커밋: 명시적인 시간대 오프셋을 포함한 기간으로 `git log --since-as-filter` 및 상한 필터를 사용하고, 반환된 `%cI` 시각이 반열린 구간에 속하는지 확인한다. 다른 브랜치 전체를 오늘 작업으로 합치지 않는다.
- 각 관련 커밋의 소스/설정 diff와 에셋 경로 목록. merge와 일반 커밋의 같은 변경을 중복 집계하지 않는다.
- `git diff`, `git diff --cached`, `git ls-files --others --exclude-standard`로 미커밋 후보 확인. 미추적 파일의 본문도 필요한 경우 읽는다.
- 삭제/이름 변경/되돌리기를 반영한다. 당일 시도한 뒤 되돌린 기능을 현재 구현 완료로 쓰지 않는다.

시각 필터는 후보 수집 수단이다. 이전 날짜에 구현한 것을 오늘 커밋했을 수 있으므로 작업 기록과 대조한다. mtime은 checkout, 동기화, 재저장에도 바뀐다. Git이 없거나 기준 이력이 없으면 비교 한계를 적고 파일 현황을 당일 변경으로 단정하지 않는다.

기본 범위는 프로젝트의 Source, Config, Content, 프로젝트 내 플러그인과 `.uproject`다. Intermediate, Binaries, DerivedDataCache, Saved의 자동 생성 파일은 기능 실적에서 제외하고 Saved/Logs는 오류 근거로만 읽는다. 관련 개발 메모/인수인계 기록은 날짜와 대상 프로젝트를 확인해서 활용한다.

## Unreal 에셋과 로그

- `mcp__rider__ue_health`: 다른 Rider `ue_*` 도구 전에 호출. 연결 여부와 프로젝트명을 확인한다.
- `mcp__rider__search_assets`: query/packagePath로 후보만 조회한다. `source: "editor"`는 연결된 에디터의 상태, `source: "cache"`는 Rider 인덱스다. 캐시를 최신 에디터 상태라고 표현하지 않는다.
- `mcp__rider__get_asset_properties`: 실제 파일 절대 경로인 assetPath로 저장된 UPROPERTY를 읽는다. `/Game/...` 패키지 경로와 디스크 경로를 구분한다.
- `mcp__rider__ue_export_blueprint_nodes`: 연결된 에디터에서 blueprintPath와 실제 graphName에 해당하는 그래프를 읽는다. 이 결과 자체는 과거 버전과의 diff가 아니다.
- `mcp__rider__get_class_hierarchy`: 필요한 경우 C++ 클래스와 파생 Blueprint 연결을 확인한다.
- `mcp__rider__ue_get_logs`: `sinceTimestampMs`로 보고 날짜 이후를 제한하고, count로 잘리는 경우 범위를 명시한다. 실시간 로그 버퍼는 하루 전체 이력이 아닐 수 있다. 정리할 때 상한 날짜도 확인한다.

직접적인 에셋 변경 이력 기능이 없으면 Git/작업 기록으로 후보를 정하고 현재 속성·그래프를 읽어 교차 확인한다. 바이너리 변경만 확인했다면 구체적인 작업 내용이나 해결 결과를 만들어내지 않는다. 확인되는 범위만 짧게 적는다. 별도 쓰기나 테스트가 요청되지 않았다면 ue_play, 노드 import, 에셋 저장, 설정 변경을 실행하지 않는다.

## 노션

공통 구조 스킬을 통해 확인한 데이터 소스와 최신 도구 설명을 사용한다. 조회 한도·pagination·truncated를 확인하고 제한된 검색 결과를 전체 데이터로 취급하지 않는다.

중복 확인의 식별 기준은 **프로젝트 소속 + 날짜 속성 + 일일보고 종류**다. SoulLikeGame의 `우선순위`는 보고 종류를 저장한다. 제목 `M/D`만으로 식별하지 않으며, 필터된 보드에서 보이지 않는 항목도 원본 데이터 소스에서 확인한다.

조회 기능이 제한되면 사용 가능한 검색으로 후보를 좁히고 각 페이지의 속성을 fetch한다. 부재를 충분히 확인하지 못하면 초안을 제공하고 중복 생성은 보류한다. 작성할 때 현재 도구가 요구하는 parent/data_source_id와 속성 표현을 사용한다. 데이터베이스 ID를 데이터 소스 ID 대신 넘기지 않는다.
