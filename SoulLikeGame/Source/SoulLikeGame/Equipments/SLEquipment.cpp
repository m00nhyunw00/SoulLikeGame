#include "Equipments/SLEquipment.h"

#include "GameFramework/Character.h"

ASLEquipment::ASLEquipment()
{
	PrimaryActorTick.bCanEverTick = true;

	// 장비 메시를 루트로 구성하고 기본 충돌 비활성화
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("EquipmentMesh"));
	SetRootComponent(Mesh);
	Mesh->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
}

void ASLEquipment::BeginPlay()
{
	Super::BeginPlay();
	
}

void ASLEquipment::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

}

void ASLEquipment::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	
	// Static Mesh 컴포넌트에만 에셋을 적용하여 Skeletal Mesh 방어구 제외
	if (UStaticMeshComponent* StaticMesh = Cast<UStaticMeshComponent>(Mesh))
	{
		StaticMesh->SetStaticMesh(MeshAsset);
	}
}

void ASLEquipment::EquipItem()
{
}

void ASLEquipment::UnequipItem()
{
}

void ASLEquipment::AttachToOwner(FName SocketName)
{
	// 사전에 지정된 Owner에서 부착 대상 캐릭터 메시 조회
	if (ACharacter* OwnerCharacter = Cast<ACharacter>(GetOwner()))
	{
		if (USkeletalMeshComponent* CharacterMesh = OwnerCharacter->GetMesh())
		{
			// 장비의 위치·회전·스케일을 지정 소켓에 맞춰 부착
			AttachToComponent(CharacterMesh, FAttachmentTransformRules(EAttachmentRule::SnapToTarget, true), SocketName);
		}
	}
}

