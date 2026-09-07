#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "SLInteract.generated.h"

// Unreal 리플렉션에서 인터페이스를 식별하는 U 접두사 클래스
UINTERFACE(MinimalAPI)
class USLInteract : public UInterface
{
	GENERATED_BODY()
};

/** 대상 종류와 무관하게 상호작용을 요청하기 위한 C++ 인터페이스 */
class SOULLIKEGAME_API ISLInteract
{
	GENERATED_BODY()

public:
	// 구현 클래스에서 정의할 순수 가상 함수; Interactor는 상호작용 요청자
	virtual void Interact(AActor* Interactor) = 0;
};
