# 프로젝트 경로와 제작 참고

해당 기술을 실제로 사용할 때 필요한 절만 읽는다. 아래는 SoulLikeGame의 UE 5.8에서 확인한 방법이다. 현재 API·에셋 상태가 다르면 그 부분을 재확인하고 과거 숫자·포즈·실루엣을 새 종류에 고정하지 않는다.

## 기준 경로

Unreal 프로젝트 루트는 저장소 안의 `SoulLikeGame/`이다. `/Game/`은 그 프로젝트의 `Content/`에 대응한다.

| 종류 | 기준 패키지 |
| --- | --- |
| 한손 무기 | `/Game/_Assets/Weapons/Mesh/Weapons/Swords/SM_Sword_1` ~ `SM_Sword_3` |
| 두손 무기 | `/Game/_Assets/Weapons/Mesh/Weapons/Polearm/SM_Polearm_1`, `SM_Polearm_2` |
| 방패 | `/Game/_Assets/Weapons/Mesh/Weapons/Shields/SM_Shield_1`, `SM_Shield_2` |

경로가 없으면 Asset Registry에서 이름을 좁혀 찾고 클래스·실제 참조를 확인한다. 방패 요청의 `Shield_1/2`는 현재 파일명이 `SM_Shield_1/2`다.

과거 두손 무기의 소스는 프로젝트 `SourceAssets/Weapons/Polearm/`의 `build_polearm3.py`, `SM_Polearm_3.blend`, `SM_Polearm_3.fbx`, `setup_polearm3_materials.py`에 있다. 설계·UV·전용 재질 참고용이다. **Polearm 3을 대상으로 하는 스크립트이므로 새 요청에서 그대로 실행하지 않는다.** 필요한 구조만 새 이름·경로에 맞춰 재사용한다. 원본 텍스처 아틀라스 좌표도 다른 종류에서는 새로 측정한다.

## 장착과 공격 방향 확인

- 장비 BP와 `Source/SoulLikeGame/Equipments/SLWeapon.*`, `SLShield.*`, 공통 장비의 `AttachToOwner`를 필요한 범위에서 확인한다. 메시 피벗·컴포넌트 상대 변환·소켓 변환·런타임 보정을 합친 최종 방향이 기준이다. 방패는 등 보관 보정도 확인한다.
- 두손 무기의 과거 검사에는 플레이어 `SkeletalMeshComponent`의 `TwoHanded_Equip_Socket`을 사용했다. Sword·Shield나 다른 캐릭터에 이 이름을 대입하지 말고 해당 BP의 실제 소켓을 읽는다.
- Polearm 1/2는 양날 형상이므로 외날 방향까지 증명하지 못했다. 현재 두손 공격의 주요 베기 구간에서는 새 외날의 로컬 `-X`가 맞았지만 다른 종류·장착 설정의 보편 규칙은 아니다.
- 가능하면 실제 장착 상태에서 애니메이션을 재생해 본다. 수치 비교를 위해 포즈를 고정할 때는 `set_play_rate(0)` 등으로 자동 진행을 멈춘 뒤 `set_position(t, False)`를 적용한다. 본 변환이 갱신된 다음 프레임에서 읽는다. 위치 설정 직후 같은 호출에서 읽은 오래된 변환을 쓰지 않는다.
- 칼날 중앙 월드 위치 `p(t)`와 날 방향 `e(t)`를 같은 장착 변환으로 구한다. `v(t) ≈ (p(t+h)-p(t-h))/(2h)`와 `dot(normalize(v), normalize(e))`는 베는 방향의 참고 지표다. 큰 시간 간격·한쪽 차분은 빠른 회전에서 부호를 왜곡할 수 있으므로 의심스러운 구간만 촘촘히 확인한다.
- 준비·회수 동작과 타격 구간을 섞어 최고 속도 몇 개만으로 합격 처리하지 않는다. 실제 타격 노티파이 구간과 화면을 함께 확인한다. 찌르기는 끝 방향을 본다. 포즈 검사는 데미지 로직 전체의 검증이 아니다.

## 모델링·노멀·텍스처

- Blender 단위와 FBX 축 변환을 명시하고 UE에서 임포트된 크기·피벗·방향을 다시 읽는다. 봉과 그립을 기준으로 형상을 설계해 별도 장착 보정을 줄인다.
- 사진의 픽셀별 흔들림을 따라 칼날을 만들지 않는다. 큰 곡선과 의도적인 돌기를 따로 재구성한다. 넓은 면·베벨의 경계를 정리하고 평균 노멀이 평면을 울퉁불퉁하게 보이게 하지 않는지 확인한다.
- 단면을 이어 만드는 칼날은 단면 사이의 굽은 하이라이트가 형상 문제인지 노멀 문제인지 먼저 구분한다. Polearm 4의 연마면은 서로 다른 길이 방향 면의 노멀을 분리하고 각 면 안에서 이어 주는 방식이 유효했다. 평평한 큰 면과 의도적으로 굴곡진 부조에 같은 스무딩 처리를 일괄 적용하지 않는다.
- 복잡한 오목 외곽선은 경계를 보존하는 삼각분할이 유용하다. 이번에는 `mathutils.geometry.delaunay_2d_cdt`로 내부를 만들고 앞뒤 면과 외곽 두께를 닫았다. 연마면/몸체 재질을 삼각형 중심만으로 나누면 경계가 톱니처럼 보였으므로, 필요한 경우 그 경계에서 삼각형을 실제로 분할한다. 베벨 모디파이어도 작은 뿔·오목 모서리 때문에 전체 폭이 줄어들 수 있어 결과를 확인한다.
- 분리된 스트립·단면 메시·얕은 상감은 앞뒤 면 방향을 각각 확인한다. 열린 면은 노멀 재계산만으로 바깥 방향이 보장되지 않는다. 소켓 표면의 깊이를 따라 고정판·리벳을 배치해 묻히거나 떠 보이지 않게 한다.
- 기존 Polearm은 `Textures/Weapons/Polearms/Clean/`의 `T_Polearm_BaseColor`, `T_Polearm_Normal`, `T_Polearm_OcclusionRoughnessMetallic`을 사용하는 4K 아틀라스였다. 원본 재질의 실제 채널 연결과 압축·sRGB를 읽고 사용한다. 다른 무기도 같다고 가정하지 않는다.
- 아틀라스에서 재질이 맞는 내부 영역을 선택하고 반복 이음매·과도한 확대·주변 UV 섬의 문양/베이크된 노멀 유입을 검사한다. 가죽·목재와 칼날 금속에 같은 영역을 사용하지 않는다.
- UE 재질 노드의 현재 입력/출력 이름을 조회한다. 일부 단일 입력 이름은 `Input`이 아니라 `None`이었다. Vector Parameter 기본 출력은 RGB이므로 알파까지 마스크하려면 `RGBA` 출력을 사용한다. 기존 ORM 텍스처는 `Linear Color` 샘플러를 요구했으며 `Masks`를 강제하면 컴파일에 실패했다.
- 입력이 여러 개인 노드에서도 무명 입력을 확인한다. 이번 `MaterialExpressionDesaturation`은 `None`, `Fraction`을 노출했다. 이름을 추측해 반복 실패하지 말고 `get_material_expression_input_names` 결과로 연결한다. 다른 조회 API도 현재 엔진에 실제로 있는지 확인한다.
- Vertex Color를 마모·광택 마스크로 쓰는 경우 Blender의 색 속성, FBX 색 공간, Unreal 임포트 정책까지 맞춘다. 이번에는 `colors_type='LINEAR'`와 `VertexColorImportOption.REPLACE`로 R=색감, G=돌출부 광택 마스크를 전달했다. 기존 사용자 버텍스 페인트를 덮어도 되는 대상인지 확인하고, BMesh 수정·재임포트 후에도 색 속성이 유지됐는지 검사한다.
- 재질 편집 후 컴파일·로그·실제 적용 화면을 확인한다. 최종 조명에서 날의 반사, 몸체의 금속감, 손잡이 질감이 읽히는지 비교한다. 색·노멀 강도·노이즈만 근거 없이 반복 조절하지 않는다.

## Rider에서 안전한 FBX 임포트

Rider `ue_execute_python`의 TaskGraph 호출 안에서 Interchange FBX 임포트를 직접 실행해 재진입 크래시가 발생한 적이 있다. 같은 환경에서는 아래 확인된 경로를 사용한다. 다른 도구의 정상 경로까지 일괄 바꾸지는 않는다.

1. 사용자 PIE를 존중하며 임포트 가능한 에디터 상태를 확보한다. `AssetImportTask`에 `FbxFactory`를 명시하고 메시 종류·결합·재질/텍스처 자동 생성 여부·노멀/탄젠트·충돌 옵션을 정한다.
2. 임포트 스크립트를 작업 폴더에 저장한다. 독립 Python 컨텍스트에서 일회성 Slate post-tick 콜백을 등록하고 **작업 실행 전에 콜백 자신부터 해제**한다. 이전 도구 호출의 로컬 변수가 다음 프레임에도 남아 있다고 가정하지 않는다.
3. 현재 `Interchange.FeatureFlags.Import.FBX` 값을 기록하고 레거시 FBX 경로를 쓸 때만 임시로 `0`으로 바꾼다. 임포트 스크립트 안의 `try/finally`로 원래 값을 복구한다. 완료·오류를 작업 파일로 기록한다.
4. 신규 메시 임포트는 `replace_existing=False`가 기본이다. 같은 작업의 기존 산출물 수정일 때만 백업·미저장 상태 확인 후 `True`를 사용한다. 이름만 같다고 사용자 에셋을 덮지 않는다.
5. 실제 임포트 완료 파일·로그·메시를 확인한 뒤 후속 작업을 한다. 완료 전 재임포트·촬영을 겹쳐 실행하지 않는다. 예외 원인을 확인해 필요한 부분만 고친다.

검증된 콜백 구조의 예다. `script_path`, `error_path`는 이번 작업의 절대 경로 `Path`로 준비한다. 임포트 스크립트에는 성공 기록과 CVar 복구를 별도로 구현한다.

```python
ctx = {
    '__name__': 'weapon_import_once',
    'unreal': unreal,
    'script_path': script_path,
    'error_path': error_path,
}
exec('''
def run(dt):
    unreal.unregister_slate_post_tick_callback(handle)
    import traceback
    try:
        exec(script_path.read_text(encoding='utf-8'), globals(), globals())
    except Exception:
        error_path.write_text(traceback.format_exc(), encoding='utf-8')
handle = unreal.register_slate_post_tick_callback(run)
''', ctx, ctx)
```

성공 여부는 콜백 등록 응답이 아니라 실제 임포트 결과로 판단한다. 종료·중단 시 남아 있는 자신의 콜백을 정리한다.

## 설정 검사·촬영·복구

- `StaticMeshEditorSubsystem`의 일부 LOD/충돌 조회는 PIE 중 `-1`과 “Editor is currently in a play mode” 오류를 반환한다. 실제 데이터가 없다는 뜻으로 해석하지 않는다. 자신이 시작한 PIE를 마친 뒤 조회한다.
- `BodySetup` 충돌 복잡도·응답·기본 BodyInstance·물리 재질·물리 종류, 필요한 렌더/스트리밍/라이트맵 설정, 소켓 위치·회전·스케일을 대조한다. 이 엔진에서 충돌 응답 속성은 `collision_reponse`로 노출됐으므로 현재 API 이름을 확인한다.
- 원본과 충돌 정책을 맞추되 새 실루엣을 감싸게 만든다. 기존 Polearm 1/2는 LOD 1개·볼록 충돌체 1개였고, Sword·Shield도 그런지는 직접 확인한다. 자동 질량은 형상에 따라 달라진다.
- 임시 FBX로 임포트했으면 성공 후 영구 소스를 보관하고 `AssetImportData.scripted_add_filename(path, index, source_file_label)` 등 지원 API로 출처·해시를 갱신한다.
- 임시 프리뷰나 자신의 PIE에서 실제 장착 변환을 재현한다. 기존 Pickup을 임시 사용하면 해당 인스턴스의 메시·변환·물리·충돌·가시성을 기록하고 세션 종료로 복구되는 변경인지 확인한다. 원본 BP·레벨을 촬영 때문에 저장하지 않는다.
- 카메라 설정과 캡처를 별도 갱신 단계로 나눈다. 과거에는 SpringArm이 카메라를 덮어써 PIE에서만 분리·절대 변환을 쓰고 종료로 복구했다. 고정 촬영 좌표를 다른 크기에 복사하지 않는다.
- 뷰포트 도구 또는 `HighResShot WIDTHxHEIGHT filename="ABSOLUTE_PATH"`로 실제 화면을 저장한다. 파일을 직접 열고 끝이 잘리거나 그림자만 보이는 사진은 최종 전달에서 제외한다.
- 여러 장을 찍는 Slate 콜백은 완료·오류 기록을 확인한 뒤 PIE를 종료한다. 중간에 세션을 끝내면 콜백이 파괴된 World를 참조할 수 있다. 취소해야 하면 자신의 콜백부터 해제한다. 최종 사진은 새 파일명이나 별도 최종 경로로 전달해 이전 이미지와 혼동하지 않게 한다.
- 물리를 켠 자식 메시 컴포넌트는 루트에서 분리될 수 있다. 낙하 검사는 Actor 위치만 보지 말고 실제 `StaticMeshComponent`의 월드 위치·선속도·각속도와 바닥 안착을 확인한다. 이번에는 자신의 PIE 안의 Pickup을 임시 사용했으며, 원본 레벨 액터의 영구 변경은 하지 않았다.
- 저장 후 대상 패키지를 다시 읽어 메시·재질 연결·소켓·임포트 출처가 유지되는지 확인한다. 보호 대상 파일 지문과 사용자 미저장 상태를 최초 기록과 대조한다. Blender 자동 백업 `.blend1` 등 임시 산출물은 작업 세션의 백업 폴더에 두고 영구 소스와 혼동하지 않는다.
- 복구 검사가 필요하면 새 PIE에서 기본 카메라·장비·애니메이션 모드·피해 가능 상태와 임시 메시/액터 부재를 확인하고 종료한다. 원래 사용자 변경까지 초기화하지 않는다.
