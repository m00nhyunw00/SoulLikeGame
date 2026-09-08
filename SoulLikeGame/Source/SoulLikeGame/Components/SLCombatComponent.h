#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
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
	
	// 무기를 꺼낸 전투 모드 여부
	UPROPERTY(EditAnywhere)
	bool bCombatEnabled = false;
	
	// 마지막 AttackType
	UPROPERTY(VisibleAnywhere)
	FGameplayTag LastAttackType;

public:	
	USLCombatComponent();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
		
public:
	// 주 무기 참조 갱신; 실제 소켓 부착은 무기에서 처리
	void SetWeapon(ASLWeapon* NewWeapon);
	
public:
	// 전투 모드 조회 및 상태 값 갱신; 소켓 부착과 몽타주 재생은 별도 처리
	FORCEINLINE bool IsCombatEnabled() const { return bCombatEnabled; }
	FORCEINLINE void SetCombatEnabled(bool bEnabled) { bCombatEnabled = bEnabled; }
	// 장착·해제 동작에 사용할 주 무기 조회
	FORCEINLINE ASLWeapon* GetMainWeapon() const { return MainWeapon; }
	
	// 마지막 AttackType 조회 및 설정
	FORCEINLINE FGameplayTag GetLastAttackType() const {return LastAttackType;}
	FORCEINLINE void SetLastAttackType(const FGameplayTag& NewAttackTypeTag) {LastAttackType = NewAttackTypeTag;}
};
