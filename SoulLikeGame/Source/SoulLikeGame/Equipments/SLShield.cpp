#include "Equipments/SLShield.h"

#include "SLWeapon.h"
#include "Components/SLCombatComponent.h"

void ASLShield::EquipItem()
{
	Super::EquipItem();
	
	if (const AActor* OwnActor = GetOwner())
	{
		if (USLCombatComponent* CombatComponent = OwnActor->GetComponentByClass<USLCombatComponent>())
		{
			// 기존 방패를 픽업으로 교체하고 소유자의 전투 컴포넌트에 등록
			CombatComponent->SetShield(this);
			
			FName AttachSocketName = UnequipSocketName;
			
			// 검·방패 스타일의 전투 모드에서만 장착 소켓 선택
			const ASLWeapon* MainWeapon = CombatComponent->GetMainWeapon();
			if (IsValid(MainWeapon))
			{
				const ECombatType CombatType = MainWeapon->GetCombatType();
				
				if (CombatType == ECombatType::SwordShield)
				{
					if (CombatComponent->IsCombatEnabled())
					{
						AttachSocketName = EquipSocketName;
					}
				}
			}
			
			AttachToOwner(AttachSocketName);
		}
	}
}
