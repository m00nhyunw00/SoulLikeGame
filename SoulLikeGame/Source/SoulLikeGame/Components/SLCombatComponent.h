#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SLCombatComponent.generated.h"


class ASLWeapon;

/** 소유 캐릭터의 주 무기 참조를 관리하는 전투 컴포넌트 */
UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SOULLIKEGAME_API USLCombatComponent : public UActorComponent
{
	GENERATED_BODY()
	
protected:
	// 현재 등록된 주 무기; UPROPERTY로 참조 추적
	UPROPERTY()
	ASLWeapon* MainWeapon;

public:	
	USLCombatComponent();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

		
public:
	// 주 무기 참조 갱신; 실제 소켓 부착은 무기에서 처리
	void SetWeapon(ASLWeapon* NewWeapon);
};
