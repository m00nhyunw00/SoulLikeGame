#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "Equipments/SLEquipment.h"
#include "SLWeapon.generated.h"

class USLMontageActionData;

class USLCombatComponent;
/** 전투 컴포넌트에 등록하고 장착·보관 소켓으로 배치할 무기 */
UCLASS()
class SOULLIKEGAME_API ASLWeapon : public ASLEquipment
{
	GENERATED_BODY()
	
protected:
	// 무기를 꺼냈을 때 사용할 장착 소켓
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Socket")
	FName EquipSocketName;
	
	// 무기를 보관할 때 사용할 소켓
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Socket")
	FName UnequipSocketName;
	
	// 무기별 행동 태그와 몽타주 목록을 연결하는 데이터 에셋
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Animation")
	USLMontageActionData* MontageActionData;
	
protected:
	// 소유 액터의 전투 컴포넌트 참조 캐싱
	UPROPERTY()
	USLCombatComponent* CombatComponent;
	
// Data Section
protected:
	// 공격별 소모 스태미나 데이터
	UPROPERTY(EditAnywhere)
	TMap<FGameplayTag, float> StaminaCostMap;
	
public:
	ASLWeapon();
	
public:
	// 주 무기로 등록하고 현재 전투 모드에 맞는 소켓에 부착
	virtual void EquipItem() override;
	
	// 행동 태그와 인덱스로 무기별 몽타주 조회
	UAnimMontage* GetMontageForTag(const FGameplayTag& Tag, const int32 Index = 0) const;
	
	// 공격별 소모 스태미나 조회
	float GetStaminaCost(const FGameplayTag& InTag) const;
	
	// 외부 장착·해제 처리에서 사용할 소켓 이름 조회
	FORCEINLINE FName GetEquipSocketName() const {return EquipSocketName;}
	FORCEINLINE FName GetUnequipSocketName() const {return UnequipSocketName;}
};
