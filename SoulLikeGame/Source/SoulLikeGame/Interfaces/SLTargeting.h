#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "SLTargeting.generated.h"

// Unreal 리플렉션에서 타겟팅 인터페이스를 식별하는 클래스
UINTERFACE()
class USLTargeting : public UInterface
{
	GENERATED_BODY()
};

/** 록온 대상의 선택 가능 여부와 선택 알림을 제공하는 C++ 인터페이스 */
class SOULLIKEGAME_API ISLTargeting
{
	GENERATED_BODY()
	
public:
	// 록온 선택·해제 알림에 따른 대상 반응 구현
	virtual void OnTargeted(bool bTargeted) = 0;
	
	// 사망 등 현재 상태를 반영한 선택 가능 여부 반환
	virtual bool CanBeTargeted() = 0;
};
