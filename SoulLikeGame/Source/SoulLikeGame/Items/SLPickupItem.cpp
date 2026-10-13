#include "Items/SLPickupItem.h"

#include "SLDefine.h"

ASLPickupItem::ASLPickupItem()
{
	PrimaryActorTick.bCanEverTick = true;

	// 월드에 표시할 아이템 메시를 루트 컴포넌트로 구성
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PickupItemMesh"));
	SetRootComponent(Mesh);
	
	// 상호작용 검출 대상으로 지정하고 카메라·캐릭터 이동 방해 방지
	Mesh->SetCollisionObjectType(COLLISION_OBJECT_INTERACTION);
	Mesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
}

void ASLPickupItem::BeginPlay()
{
	Super::BeginPlay();

	if (!Mesh)
	{
		return;
	}

	// 픽업 아이템의 회전 감쇠
	Mesh->SetAngularDamping(2.f);

	// 픽업 아이템의 이동 감쇠
	Mesh->SetLinearDamping(0.2f);

	// 질량 증가 비교 시 활성화: 자동 계산 질량의 2배
	Mesh->SetMassScale(NAME_None, 2.f);
}

void ASLPickupItem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

}

void ASLPickupItem::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	
	if (EquipmentClass)
	{
		// 실제 장비를 스폰하지 않고 클래스 기본 객체(CDO)에서 메시 에셋 조회
		if (ASLEquipment* CDO = EquipmentClass->GetDefaultObject<ASLEquipment>())
		{
			// 장비 외형 적용 및 바닥에 떨어지는 물리 동작 활성화
			Mesh->SetStaticMesh(CDO->MeshAsset);
			Mesh->SetSimulatePhysics(bSimulatePickupPhysics);
		}
	}
}

void ASLPickupItem::Interact(AActor* InteractionActor)
{
	// 장비가 소유 캐릭터의 컴포넌트와 소켓을 찾도록 Owner 지정
	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = InteractionActor;
	
	ASLEquipment* SpawnItem = GetWorld()->SpawnActor<ASLEquipment>(EquipmentClass, GetActorTransform(), SpawnParams);
	
	if (SpawnItem)
	{
		// 장비 생성 성공 시 장착 처리 후 월드의 픽업 액터 제거
		SpawnItem->EquipItem();
		Destroy();
	}
}

