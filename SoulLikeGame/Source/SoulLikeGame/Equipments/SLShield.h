#pragma once

#include "CoreMinimal.h"
#include "Equipments/SLEquipment.h"
#include "SLShield.generated.h"

// 전투 컴포넌트에 등록하고 무기 전투 스타일에 맞춰 배치하는 방패
UCLASS()
class SOULLIKEGAME_API ASLShield : public ASLEquipment
{
	GENERATED_BODY()
	
protected:
	// 검·방패 스타일의 전투 모드에서 사용할 장착 소켓
	UPROPERTY(EditAnywhere, BlueprintReadOnly)
	FName EquipSocketName;
	
	// 비전투 모드 또는 다른 무기 스타일에서 사용할 보관 소켓
	UPROPERTY(EditAnywhere, BlueprintReadOnly)
	FName UnequipSocketName;
	
public:
	virtual void EquipItem() override;
	
	FORCEINLINE FName GetEquipSocketName() const { return EquipSocketName; }
	FORCEINLINE FName GetUnequipSocketName() const { return UnequipSocketName; }
};
