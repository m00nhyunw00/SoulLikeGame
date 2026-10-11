#pragma once

#include "SLDefine.h"
#include "SLCombatInterface.generated.h"

struct FGameplayTag;
// 언리얼의 인터페이스 인식·캐스팅을 위한 리플렉션 타입
UINTERFACE()
class USLCombatInterface : public UInterface
{
	GENERATED_BODY()
};

// 특정 캐릭터 클래스에 의존하지 않는 공격 실행·무기 타격 판정·패링 피격 반응 요청 인터페이스
class SOULLIKEGAME_API ISLCombatInterface
{
	GENERATED_BODY()
	
public:
	// 지정된 판정의 활성화·비활성화 처리를 구현 클래스에 위임
	virtual void ActivateWeaponCollision(EWeaponCollisionType WeaponCollisionType) = 0;
	virtual void DeactivateWeaponCollision(EWeaponCollisionType WeaponCollisionType) = 0;

	// 공격 시작 성공 여부 반환; 미구현 캐릭터는 실패로 처리
	virtual bool PerformAttack(FGameplayTag& AttackTypeTag, FOnMontageEnded& MontageEndedDelegate) { return false; }
	// 공격이 패링당했을 때 피격 반응을 요청하는 확장 지점; 기본 구현은 동작 없음
	virtual void Parried() {}
	// 무적 판정 활성화/비활성화 지점; 기본 구현은 동작 없음
	virtual void ToggleIFrames(const bool bEnabled) {}
};
