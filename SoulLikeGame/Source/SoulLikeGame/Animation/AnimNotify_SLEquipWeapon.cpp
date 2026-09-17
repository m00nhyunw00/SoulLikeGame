#include "Animation/AnimNotify_SLEquipWeapon.h"

#include "SLGameplayTags.h"
#include "Components/SLCombatComponent.h"
#include "Equipments/SLWeapon.h"

UAnimNotify_SLEquipWeapon::UAnimNotify_SLEquipWeapon(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
}

void UAnimNotify_SLEquipWeapon::Notify(USkeletalMeshComponent* MeshComp, UAnimSequenceBase* Animation,
	const FAnimNotifyEventReference& EventReference)
{
	Super::Notify(MeshComp, Animation, EventReference);
	
	// NULL 체크 필수로 해야됨. 에디터에서 크래시가 날 수 있음
	if (const AActor* Owner = MeshComp->GetOwner())
	{
		if (USLCombatComponent* CombatComponent = Owner->GetComponentByClass<USLCombatComponent>())
		{
			if (ASLWeapon* MainWeapon = CombatComponent->GetMainWeapon())
			{
				bool bCombatEnabled = CombatComponent->IsCombatEnabled();
				FName WeaponSocketName;
				
				if (MontageActionTag == SLGameplayTags::Character_Action_Equip)
				{
					bCombatEnabled = true;
					WeaponSocketName = MainWeapon->GetEquipSocketName();
				}
				else if (MontageActionTag == SLGameplayTags::Character_Action_Unequip)
				{
					bCombatEnabled = false;
					WeaponSocketName = MainWeapon->GetUnequipSocketName();
				} 
				
				// AttachToPlayer 함수보다 먼저 호출해야됨
				CombatComponent->SetCombatEnabled(bCombatEnabled);
				MainWeapon->AttachToOwner(WeaponSocketName);
			}
		}
	}
}
