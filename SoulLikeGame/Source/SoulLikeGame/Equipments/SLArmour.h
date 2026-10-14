#pragma once

#include <Data/SLCombatStatRows.h>

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Equipments/SLEquipment.h"
#include "SLArmour.generated.h"

// 장착 부위와 방어력 데이터를 보관하는 Skeletal Mesh 방어구
UCLASS()
class SOULLIKEGAME_API ASLArmour : public ASLEquipment
{
	GENERATED_BODY()
	
protected:
	virtual void BeginPlay() override;

	// 방어구 데이터 테이블과 사용할 행
	UPROPERTY(EditDefaultsOnly, Category = "Equipment | Data")
	FDataTableRowHandle StatData;

	// 장비 등급
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Equipment | Data")
	ESLEquipmentGrade Grade = ESLEquipmentGrade::Unspecified;

protected:
	// 방어구의 장착 부위 구분
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Armour")
	EArmourType ArmourType = EArmourType::Chest;
	
	// 방어구의 방어력 설정값
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Armour")
	float DefenseAmount = 0.f;

	// 헬멧 장착 여부에 따른 소유 캐릭터의 머리카락 표시 전환
	void SetOwnerHairVisibility(bool bVisible) const;

public:
	ASLArmour();
	
	virtual void EquipItem() override;
	virtual void UnequipItem() override;
	virtual void AttachToOwner(FName SocketName) override;
	FORCEINLINE EArmourType GetArmourType() const { return ArmourType; }
	// 등급 조회
	FORCEINLINE ESLEquipmentGrade GetGrade() const { return Grade; }
	ESLEquipmentGrade GetConfiguredGrade() const;
};
