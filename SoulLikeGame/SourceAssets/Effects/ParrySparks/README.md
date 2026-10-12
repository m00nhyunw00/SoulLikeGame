# 패링 금속 불꽃

콘텐츠 브라우저에서 **P_Parry_Sparks**를 검색한다.
`/Game/_Assets/Particle/Parry/P_Parry_Sparks`는 기존 `P_Wood`,
`P_Blood_Splat_Cone`과 같은 Cascade `ParticleSystem`이다.
기존 ParticleSystem 슬롯에 선택하면 되며 Niagara 컴포넌트나 별도 파라미터가 필요 없다.
무기·캐릭터 BP의 영구 연결은 변경하지 않았다.

한 번의 버스트 설정은 금속 조각 52~70개이며 0.18~0.50초 사이에 식는다.
일반 플레이 거리에서 잘 보이도록 주요 불꽃의 폭을 약 3배, 길이를 약 2배로 늘렸다.
보조 불꽃도 함께 키우고 퍼지는 속도를 소폭 높였으며 발광 세기는 유지했다.
중력, 약한 항력, 낮은 반발을 사용하며 목재 파편·먼지·지속 화염·추가 라이트는 없다.
목재 효과의 GPU 이동·충돌 구조를 참고하고 수량·크기·속도·수명·재질은 새로 조정했다.

`M_Parry_Spark`는 Unlit Additive 재질이며 Emissive Color에 연결되어 있다.
`SparkIntensity` 기본값은 4.0이다. 밝은 금빛에서 어두운 주황빛으로 식고,
어두운 곳의 자동 노출이 발광을 과장하지 않도록 재질 안에서 보정한다.
별도 비트맵 텍스처 없이 수학적으로 부드러운 불꽃 모양을 만든다.

`Preview/VisibilityRevision`은 크기·수량 수정 후 실제 Unreal 낮·밤 화면이다.
약 4.5m 거리와 80도 화각에서 방패 접촉 위치에 기본 크기로 재생했다.
시점별 사진은 느린 재생으로 촬영했고 정상 시간 배율에서 3회 재생·자동 제거와
BlockingParticle 슬롯 호환도 별도로 확인했다. 전투 입력을 통한 패링 판정 검증은
이번 범위에 포함하지 않는다. 그 밖의 `Preview` 사진은 초기 버전의 기록이다.
세부 설정·검증 범위는 `validation.json`을 참조한다.

`build_parry_sparks.py`는 PIE 밖에서 에디터 Python으로 실행하는 제작 스크립트다.
`prepare_preview.py`, `capture_burst.py`, `verify_runtime.py`는 별도의 검사용 PIE에서만
실행한다. PIE 종료로 임시 조명·카메라·방패 배치를 복구한다.
`P_Parry_Sparks.t3d`는 최종 에디터 텍스트 내보내기다.
