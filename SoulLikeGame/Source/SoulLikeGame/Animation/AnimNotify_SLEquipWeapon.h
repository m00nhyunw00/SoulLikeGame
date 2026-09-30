#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "SLDefine.h"
#include "Animation/AnimNotifies/AnimNotify.h"
#include "AnimNotify_SLEquipWeapon.generated.h"

// 애니메이션의 지정 시점에 무기·방패를 장착 또는 보관 소켓으로 이동하는 Notify
UCLASS(meta=(DisplayName="Equip Weapon"))
class SOULLIKEGAME_API UAnimNotify_SLEquipWeapon : public UAnimNotify
{
	GENERATED_BODY()
	
protected:
	// 장착·보관 소켓을 선택할 Equip 또는 Unequip 행동 태그
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FGameplayTag MontageActionTag;
	
	// 소켓 변경 대상 선택; Weapon·Shield만 처리
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	EEquipmentType EquipmentType = EEquipmentType::Weapon;
	
public:
	UAnimNotify_SLEquipWeapon(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());
	virtual void Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation, const FAnimNotifyEventReference& EventReference) override;
};
