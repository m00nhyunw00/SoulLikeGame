#pragma once

#include "SLDefine.h"
#include "SLCombatInterface.generated.h"

// 언리얼의 인터페이스 인식·캐스팅을 위한 리플렉션 타입
UINTERFACE()
class USLCombatInterface : public UInterface
{
	GENERATED_BODY()
};

// 특정 캐릭터 클래스에 의존하지 않는 무기 타격 판정 요청 인터페이스
class SOULLIKEGAME_API ISLCombatInterface
{
	GENERATED_BODY()
	
public:
	// 지정된 판정의 활성화·비활성화 처리를 구현 클래스에 위임
	virtual void ActivateWeaponCollision(EWeaponCollisionType WeaponCollisionType) = 0;
	
	virtual void DeactivateWeaponCollision(EWeaponCollisionType WeaponCollisionType) = 0;

};
