#include "Animation/AnimNotify_SLEquipWeapon.h"

#include "SLGameplayTags.h"
#include "Components/SLCombatComponent.h"
#include "Equipments/SLShield.h"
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
				// 장착/해제 대상이 무기인 경우
				if (EquipmentType == EEquipmentType::Weapon)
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
				
					// 소켓 부착 전에 전투 모드 갱신과 구독자 알림 처리
					CombatComponent->SetCombatEnabled(bCombatEnabled);
					MainWeapon->AttachToOwner(WeaponSocketName);
				}
				
				// 장착/해제 대상이 방패인 경우
				if (EquipmentType == EEquipmentType::Shield)
				{
					// 검·방패 전투 스타일에서만 방패의 장착·보관 소켓 전환
					if (MainWeapon->GetCombatType() == ECombatType::SwordShield)
					{
						if (ASLShield* Shield = CombatComponent->GetShield())
						{
							FName ShieldSocketName;
							
							if (MontageActionTag == SLGameplayTags::Character_Action_Equip)
							{
								ShieldSocketName = Shield->GetEquipSocketName();
							}
							else if (MontageActionTag == SLGameplayTags::Character_Action_Unequip)
							{
								ShieldSocketName = Shield->GetUnequipSocketName();
							}
							
							// 전투 모드는 유지하고 방패의 부착 위치만 변경
							Shield->AttachToOwner(ShieldSocketName);
						}
					}
				}
			}
		}
	}
}
