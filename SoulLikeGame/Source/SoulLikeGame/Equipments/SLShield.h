#pragma once

#include <Data/SLCombatStatRows.h>

#include "CoreMinimal.h"
#include "Equipments/SLEquipment.h"
#include "SLShield.generated.h"

// 전투 컴포넌트에 등록하고 무기 전투 스타일에 맞춰 배치하는 방패
UCLASS()
class SOULLIKEGAME_API ASLShield : public ASLEquipment
{
	GENERATED_BODY()
	
public:
	ASLShield();

protected:
	virtual void BeginPlay() override;

	// 방패 데이터 테이블과 사용할 행
	UPROPERTY(EditDefaultsOnly, Category = "Equipment | Data")
	FDataTableRowHandle StatData;

	// 장비 등급
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Equipment | Data")
	ESLEquipmentGrade Grade = ESLEquipmentGrade::Unspecified;

protected:

	// 검·방패 스타일의 전투 모드에서 사용할 장착 소켓
	UPROPERTY(EditAnywhere, BlueprintReadOnly)
	FName EquipSocketName;
	
	// 비전투 모드 또는 다른 무기 스타일에서 사용할 보관 소켓
	UPROPERTY(EditAnywhere, BlueprintReadOnly)
	FName UnequipSocketName;
	
	// 등에 보관 중일 때 적용할 방어력
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Shield")
	float DefenseAmount = 0.f;

	// 현재 능력치에 반영된 방패 방어력
	float AppliedDefenseAmount = 0.f;

protected:
	// 방패 교체·제거 시 방어력 보너스 정리
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	
public:
	virtual void EquipItem() override;
	
	virtual void AttachToOwner(FName SocketName) override;
	
	FORCEINLINE FName GetEquipSocketName() const { return EquipSocketName; }
	FORCEINLINE FName GetUnequipSocketName() const { return UnequipSocketName; }

	// 등급 조회
	FORCEINLINE ESLEquipmentGrade GetGrade() const { return Grade; }
	ESLEquipmentGrade GetConfiguredGrade() const;
};
