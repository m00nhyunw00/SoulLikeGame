#include "Equipments/SLArmour.h"

ASLArmour::ASLArmour()
{
	// 기본 장비 메시와 루트를 방어구용 Skeletal Mesh 컴포넌트로 교체
	if (USkeletalMeshComponent* SkeletalMesh = CreateDefaultSubobject<USkeletalMeshComponent>("ArmourMesh"))
	{
		// 부모가 생성한 기본 Static Mesh 컴포넌트 제거
		Mesh->DestroyComponent();
		
		Mesh = SkeletalMesh;
		RootComponent = SkeletalMesh;
	}
}

void ASLArmour::EquipItem()
{
	Super::EquipItem();
}

void ASLArmour::UnequipItem()
{
	Super::UnequipItem();
}

void ASLArmour::AttachToOwner(FName SocketName)
{
	Super::AttachToOwner(SocketName);
}
