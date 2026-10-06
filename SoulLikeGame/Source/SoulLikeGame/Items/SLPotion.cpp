#include "Items/SLPotion.h"

ASLPotion::ASLPotion()
{
	PrimaryActorTick.bCanEverTick = false;

	// 캐릭터에 부착할 연출용 메시 구성 및 충돌 비활성화
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PotionMesh"));
	SetRootComponent(Mesh);
	Mesh->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
}
