# 언리얼 구현 참고

필요한 항목만 읽는다. 아래는 UE 5.8에서 확인한 경로이며 현재 엔진·도구 규격이 다르면 해당 부분만 확인한다. 고정 에셋·수치·보정 함수를 다른 모델에 그대로 적용하지 않는다.

## 연결·실행·대상 식별

- 사용 가능한 `mcp__unreal_mcp__call_tool`의 현재 스키마를 확인해 도구를 호출한다. 연결된 Unreal MCP가 있으면 끊긴 Rider 엔드포인트를 반복 탐색하지 않는다.
- `EditorToolset.EditorAppToolset`의 `IsPIERunning`, `StartPIE`, `StopPIE`를 사용할 수 있다. 확인된 StartPIE 옵션은 `bSimulate:false`, `playMode:"PlayMode_InViewPort"`, `warmupSeconds:1`, `startTransform:null`이다. 원래 플레이 중인지 먼저 확인한다.
- Python 직접 실행 도구가 없을 때는 Slate Inspector의 `Observe`·`Snapshot`으로 현재 콘솔 입력란을 찾고 `Type`에 `py "스크립트의 절대 경로"`를 넣어 실행할 수 있다. 위젯 ref는 매 세션 관찰로 얻으며 과거의 `tb3` 같은 값을 고정하지 않는다. 큰 트리는 필요한 콘솔·뷰포트 줄만 출력하고, 자신이 등록한 observer는 해제한다.
- SoulLikeGame의 개념적 장비 이름은 레벨 Pickup의 `equipment_class` → 해당 장비 BP → `ArmourMesh.skeletal_mesh_asset`처럼 실제 연결을 따라 확인할 수 있다. 플레이 중 장착 여부는 플레이어를 owner로 가진 장비 액터와 그 메시로 확인한다. 특정 신발 번호·클래스 이름은 새 요청에서 재확인한다.
- PIE 중 `EditorAssetLibrary.load_blueprint_class`가 제한되면 이미 생성된 액터나 사전에 확인한 클래스를 사용한다. C++ 일반 함수는 Python에 노출되지 않을 수 있으므로 UFUNCTION/API 노출 여부를 확인한다. 이 프로젝트의 실제 장착 검사는 PIE Pickup을 가까이 옮겨 C 입력으로 재현할 수 있었으며, 이동은 원본 레벨이 아닌 PIE 액터에만 적용했다.
- 런타임 변경 스크립트는 `UnrealEditorSubsystem.get_game_world()`와 월드 경로의 `UEDPIE_`를 확인한다. 에디터 월드의 액터를 잘못 이동시키지 않는다. 위젯 좌클릭이 공격을 유발할 수 있으므로 뷰포트 포커스와 실제 입력을 구별한다.

## 스켈레탈 메시의 관통·형상 검사

- 원본 형상은 `GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh`로 읽고, 실제 포즈는 `GeometryScript_SceneUtils.copy_mesh_from_component`로 읽는다. 원본 공간 바운드가 맞아도 실제 장착 포즈·각도에서는 관통할 수 있다.
- Leader Pose를 사용하는 장비에서 SourceModel 복사가 `Unable to pose the source mesh`로 실패할 수 있다. 확인된 실제 렌더 메시 추출 방식은 다음과 같다. 컴포넌트별 유효 LOD를 사용한다.

```python
options = unreal.GeometryScriptCopyMeshFromComponentOptions(
    requested_lod=unreal.GeometryScriptMeshReadLOD(
        lod_type=unreal.GeometryScriptLODType.RENDER_DATA,
        lod_index=component.get_predicted_lod_level()))
_, local_to_world, outcome = unreal.GeometryScript_SceneUtils.copy_mesh_from_component(
    component, dynamic_mesh, options, False)
assert outcome == unreal.GeometryScriptOutcomePins.SUCCESS
```

- 서로 다른 컴포넌트를 비교할 때 좌표계를 통일한다. 본 공간으로 되돌리는 계산이 필요하면 `get_all_bones_info`의 기준 변환과 `get_socket_transform(..., RTS_COMPONENT)`의 현재 변환을 구별한다. 달리기처럼 다리가 겹치는 자세에서 **가까운 X 좌표로 좌우 다리를 추정하지 말고 스킨 웨이트와 본 계층으로 구분**한다.
- 버클·안쪽 앞면·끝단은 전체 바운드 검사로 놓치기 쉽다. 필요한 겹침 높이에서 실제 표면의 단면이나 정점·면 내부 표본을 확인한다. 열린 밑단 아래의 정상 노출과 천을 뚫는 관통을 구분하고, 표본 검사 수치를 전체 표면·모든 포즈의 증명으로 표현하지 않는다.
- 바지 핏을 수정한다면 원본 형상에서 시작해 신발이 요구하는 최소 여유, 위쪽부터 아래로 이어지는 실루엣, 밑단의 둘레·높이를 함께 설계한다. 가우시안 팽창이나 구간별 이동량을 검증 없이 반복하지 않는다. 특정 신발에 맞춘 타원 반경·높이·스무딩 값을 다른 의상에 복사하지 않는다.
- 편집에는 원본 LOD의 DynamicMesh를 사용한다. `set_all_mesh_vertex_positions`와 `copy_mesh_to_skeletal_mesh`의 `use_original_vertex_order=True`를 쓴 경우에도 정점·삼각형·웨이트·UV·재질·스켈레톤 보존을 확인한다. 노멀·탄젠트 재계산 필요성은 변형에 맞춰 정한다.
- LOD0 수정 뒤 `regenerate_lod`가 성공해도 별도 소스가 있는 LOD1~3은 그대로일 수 있다. 실제 LOD 데이터를 한 번씩 대조하고, 필요한 경우 각 원본 LOD에 같은 형상 규칙을 적용한다. 정점 수·순서가 다른 LOD에 인덱스를 그대로 대입하지 않는다.
- 한 개 LOD만 있는 신발과 다중 LOD 몸체를 검사할 때, 몸체 LOD를 낮추면서 필요한 본이 줄어들어 장비가 틀어지는 경우가 있었다. 형상 검사는 몸체의 필요한 본을 유지하고 의상 LOD만 따로 바꾼다. 실제 런타임 LOD 문제와 검사 설정이 만든 문제를 구별하고, 강제 LOD 설정은 반드시 복구한다.
- 로드된 `.uasset` 파일은 잠겨 있을 수 있다. 바이트 덮어쓰기·권한 변경을 반복하지 않는다. 에디터가 지원하는 복원/리로드를 사용한다. 과거 원본을 읽기 위한 임시 참조 에셋이 필요하면 이름·참조·생성 경로를 기록하고 읽은 뒤 제거한다. 기존 미저장 내용이 있는 패키지는 보호 없이 리로드하지 않는다.

## 사진과 복구

- 조명 방향이 고정된 테스트 레벨에서는 PIE의 대상만 회전하고 카메라를 유지하면 앞뒤 모두 같은 밝은 방향에서 찍을 수 있다. 회전이 동작에 영향을 주는 대상이면 별도의 임시 프리뷰나 촬영 조명을 사용한다. 원본 BP/레벨의 조명·스케일·카메라 기본값을 사진 때문에 저장하지 않는다.
- 캐릭터 근접 촬영에 SpringArm 길이·오프셋·충돌 검사를 임시 조정할 수 있다. 프레이밍 수치는 대상 크기에 맞춘다. 촬영용 LOD·무적·배경 Pickup 숨김은 필요할 때만 쓰고, 맞물림을 검사하는 에셋 자체는 숨기지 않는다.
- 캡처 설정과 촬영을 분리해 카메라·포즈가 실제로 갱신된 뒤 캡처한다. 기존 스크립트는 출력 파일명·대상·구도 설정으로 재사용하고, 사진마다 새 스크립트를 작성하지 않는다.
- 뷰포트 캡처 도구가 없으면 게임 월드에서 아래처럼 실제 스크린샷을 저장할 수 있다. `output`은 작업 폴더의 절대 PNG 경로, 크기는 현재 뷰포트에 맞춘 값이다. 캡처 직후 플레이를 끄지 말고 파일 생성·해상도·내용을 확인한다.

```python
unreal.SystemLibrary.execute_console_command(
    world, f'HighResShot {width}x{height} filename="{output.as_posix()}"')
```

- 이미지 도구의 바이너리 응답은 네이티브 이미지로 전달한다. 로컬 파일은 `view_image`로 직접 확인하고 절대 경로로 표시한다. Base64를 텍스트로 출력하지 않는다. 링크가 표시되지 않아도 파일이 읽히면 임의로 만료됐다고 단정하지 않는다.
- 저장은 승인된 개별 에셋만 수행한다. 저장 완료는 저장 API 성공, 재조회/안전한 재로딩 후 결과 유지, 대상 외 변경 없음으로 확인한다. 파일 해시만 비교해 에디터의 dirty 패키지를 놓치지 않는다.
- `get_dirty_content_packages`, `get_dirty_map_packages`, 실제 PIE 상태와 작업 전 기록을 대조한다. 촬영 목적으로 바꾼 플레이 세션을 끝내면 런타임 변경은 사라지지만, 원본 에디터 월드·BP·에셋을 직접 건드린 변경은 별도로 복구해야 한다.
- 백업·사진은 남겨도 되며 프로젝트 Content 안의 검사 자원과 구별한다. 임시 폴더 삭제는 소유한 정확한 경로인지 확인하고, 폴더 전체 초기화나 Git reset으로 사용자 변경을 지우지 않는다.
