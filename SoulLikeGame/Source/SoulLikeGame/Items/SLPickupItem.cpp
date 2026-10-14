#include "Items/SLPickupItem.h"

#include "SLDefine.h"
#include "Components/SLPotionInventoryComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Equipments/SLEquipment.h"
#include "Items/SLPotion.h"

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

	if (!IsValid(Mesh))
	{
		return;
	}

	UStaticMesh* DisplayMesh = nullptr;

	if (ItemClass)
	{
		// 액터 생성 없이 클래스 기본 객체(CDO)에서 외형 조회
		const AActor* CDO = ItemClass->GetDefaultObject<AActor>();

		if (const ASLEquipment* Equipment = Cast<ASLEquipment>(CDO))
		{
			DisplayMesh = Equipment->MeshAsset;
		}
		else if (const ASLPotion* Potion = Cast<ASLPotion>(CDO))
		{
			DisplayMesh = Potion->GetMeshAsset();
		}
	}

	// 포션 픽업은 2배, 나머지는 기본 크기 적용
	const float PickupScale = ItemClass && ItemClass->IsChildOf(ASLPotion::StaticClass()) ? 2.f : 1.f;

	// 메시 교체 후 픽업 자체의 충돌과 물리 설정 적용
	Mesh->SetSimulatePhysics(false);
	Mesh->SetStaticMesh(DisplayMesh);
	Mesh->SetRelativeScale3D(FVector(PickupScale));
	Mesh->SetCollisionEnabled(DisplayMesh ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	Mesh->SetSimulatePhysics(DisplayMesh && bSimulatePickupPhysics);
}

void ASLPickupItem::Interact(AActor* InteractionActor)
{
	if (!IsValid(InteractionActor) || !ItemClass || bCollected || IsActorBeingDestroyed())
	{
		return;
	}

	if (ItemClass->IsChildOf(ASLPotion::StaticClass()))
	{
		USLPotionInventoryComponent* PotionInventory = InteractionActor->GetComponentByClass<USLPotionInventoryComponent>();

		if (!IsValid(PotionInventory))
		{
			return;
		}

		// 수량 변경 알림 전에 중복 획득 차단
		bCollected = true;
		PotionInventory->SetPotionQuantity(PotionInventory->GetPotionQuantity() + 1);
		Destroy();
		return;
	}

	// 지원하는 장비 클래스만 생성
	if (!ItemClass->IsChildOf(ASLEquipment::StaticClass()) || !GetWorld())
	{
		return;
	}

	bCollected = true;

	// 장비가 소유 캐릭터의 컴포넌트와 소켓을 찾도록 Owner 지정
	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = InteractionActor;
	
	ASLEquipment* SpawnItem = GetWorld()->SpawnActor<ASLEquipment>(ItemClass.Get(), GetActorTransform(), SpawnParams);
	
	if (!IsValid(SpawnItem))
	{
		// 생성 실패 시 재시도 허용
		bCollected = false;
		return;
	}

	// 장비 생성 성공 시 장착 처리 후 월드의 픽업 액터 제거
	SpawnItem->EquipItem();
	Destroy();
}

