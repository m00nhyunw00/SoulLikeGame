#include "Equipments/SLFistWeapon.h"

#include "Animation/SLAnimInstance.h"
#include "Character/SLCharacter.h"
#include "Components/SLCombatComponent.h"

ASLFistWeapon::ASLFistWeapon()
{
}

void ASLFistWeapon::EquipItem()
{
	CombatComponent = GetOwner()->GetComponentByClass<USLCombatComponent>();
	
	if (CombatComponent)
	{
		CombatComponent->SetWeapon(this);
		
		if (ASLCharacter* OwnerCharacter = Cast<ASLCharacter>(GetOwner()))
		{
			// 주먹을 무기로 사용하기 때문에 캐릭터의 스켈레탈 매시로 설정해줌
			// MainCollision
			WeaponCollision->SetWeaponMesh(OwnerCharacter->GetMesh());
			// SecondCollision
			SecondWeaponCollision->SetWeaponMesh(OwnerCharacter->GetMesh());
			
			// 주먹이 무기이기 때문에 여기서 세팅
			// 실제로 장착되는 무기들은 애니메이션의 Notify로 처리
			CombatComponent->SetCombatEnabled(true);
			
			// 장착한 무기의 CombatType으로 업데이트
			if (USLAnimInstance* Anim = Cast<USLAnimInstance>(OwnerCharacter->GetMesh()->GetAnimInstance()))
			{
				Anim->UpdateCombatMode(CombatType);
			}
			
			// 무기를 소유한 OwnerActor를 충돌에서 무시
			WeaponCollision->AddIgnoredActor(OwnerCharacter);
			SecondWeaponCollision->AddIgnoredActor(OwnerCharacter);
		}
	}
}
