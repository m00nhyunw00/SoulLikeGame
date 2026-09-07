#pragma once

#include "CoreMinimal.h"
#include "Equipments/SLEquipment.h"
#include "SLWeapon.generated.h"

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
	
protected:
	// 소유 액터의 전투 컴포넌트 참조 캐싱
	UPROPERTY()
	USLCombatComponent* CombatComponent;
public:
	ASLWeapon();
	
public:
	// 주 무기로 등록하고 보관 소켓에 부착
	virtual void EquipItem() override;
	// 장착 해제 처리 확장 지점; 현재 부모 호출만 수행
	virtual void UnequipItem() override;
};
