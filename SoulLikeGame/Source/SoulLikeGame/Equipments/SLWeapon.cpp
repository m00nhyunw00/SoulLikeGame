#include "Equipments/SLWeapon.h"

#include "Components/SLCombatComponent.h"

ASLWeapon::ASLWeapon()
{
	
}

void ASLWeapon::EquipItem()
{
	Super::EquipItem();
	
	// Owner 지정이 완료된 상태에서 전투 컴포넌트 조회
	CombatComponent = GetOwner()->GetComponentByClass<USLCombatComponent>();
	
	if (CombatComponent)
	{
		// 이 무기를 소유 캐릭터의 주 무기로 등록
		CombatComponent->SetWeapon(this);
		
		// 최초 장착 시 손이 아닌 보관 소켓에 배치
		AttachToOwner(UnequipSocketName);
	}
}

void ASLWeapon::UnequipItem()
{
	Super::UnequipItem();
}
