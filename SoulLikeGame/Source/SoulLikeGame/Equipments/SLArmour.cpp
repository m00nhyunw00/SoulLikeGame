#include "Equipments/SLArmour.h"

#include "Components/SLAttributeComponent.h"
#include "Components/SLCombatComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"

class USLCombatComponent;

ESLEquipmentGrade ASLArmour::GetConfiguredGrade() const
{
	const FSLDefenceStatRow* Row = StatData.GetRow<FSLDefenceStatRow>(TEXT("BossStartingLoadout"));
	return Row ? Row->Grade : Grade;
}

ASLArmour::ASLArmour()
{
	// 기본 장비 메시와 루트를 방어구용 Skeletal Mesh 컴포넌트로 교체
	if (USkeletalMeshComponent* SkeletalMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("ArmourMesh")))
	{
		// 부모가 생성한 기본 Static Mesh 컴포넌트 제거
		Mesh->DestroyComponent();

		Mesh = SkeletalMesh;
		RootComponent = SkeletalMesh;
	}

	// 방어구 데이터 테이블 로드
	static ConstructorHelpers::FObjectFinder<UDataTable> ArmourTable(TEXT("/Game/_Game/Data/DT_ArmourStats.DT_ArmourStats"));

	if (ArmourTable.Succeeded())
	{
		StatData.DataTable = ArmourTable.Object;
	}
}

void ASLArmour::BeginPlay()
{
	// BP에서 선택한 방어구 데이터 조회
	const FSLDefenceStatRow* Row = StatData.GetRow<FSLDefenceStatRow>(TEXT("ASLArmour::BeginPlay"));

	if (Row)
	{
		// 기존 기본값을 데이터 테이블 값으로 교체
		DefenseAmount = Row->DefenseAmount;
		Grade = Row->Grade;
	}
	else
	{
		// 조회 실패 시 생성자·BP 기본값 유지
		UE_LOG(LogTemp, Warning, TEXT("%s: 방어구 데이터 조회 실패. 기존 기본값 유지. RowName=%s"), *GetName(), *StatData.RowName.ToString());
	}

	Super::BeginPlay();
}

void ASLArmour::EquipItem()
{
	Super::EquipItem();
	
	if (USLCombatComponent* CombatComponent = GetOwner()->GetComponentByClass<USLCombatComponent>())
	{
		// 같은 부위의 기존 방어구 교체 후 캐릭터 메시에 부착
		CombatComponent->SetArmour(this);
		
		AttachToOwner(NAME_None);
		SetOwnerHairVisibility(false);
	}
	
	// 장착한 방어구의 방어력을 소유 캐릭터 능력치에 합산
	if (USLAttributeComponent* AttributeComponent = GetOwner()->GetComponentByClass<USLAttributeComponent>())
	{
		AttributeComponent->IncreaseDefence(DefenseAmount);
	}
}

void ASLArmour::UnequipItem()
{
	Super::UnequipItem();
	SetOwnerHairVisibility(true);
	
	// 해제할 방어구의 기여분을 소유 캐릭터 방어력에서 차감
	if (USLAttributeComponent* AttributeComponent = GetOwner()->GetComponentByClass<USLAttributeComponent>())
	{
		AttributeComponent->DecreaseDefence(DefenseAmount);
	}
	
	if (USkeletalMeshComponent* SkeletalMesh = Cast<USkeletalMeshComponent>(Mesh))
	{
		if (const ACharacter* Character = Cast<ACharacter>(GetOwner()))
		{
			// 장착 중 사용하던 캐릭터 본 포즈 연동 해제
			SkeletalMesh->SetLeaderPoseComponent(nullptr);
		}
	}
	
	// 부모 기준의 상대 Transform 값을 유지하며 부착 해제
	DetachFromActor(FDetachmentTransformRules::KeepRelativeTransform);
}

void ASLArmour::SetOwnerHairVisibility(bool bVisible) const
{
	if (ArmourType != EArmourType::Helmet)
	{
		return;
	}

	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (!Character || !Character->GetMesh())
	{
		return;
	}

	// 캐릭터 Mesh 아래 Face에 부착된 Hair 컴포넌트만 표시 전환
	for (USceneComponent* Face : Character->GetMesh()->GetAttachChildren())
	{
		if (!IsValid(Face) || Face->GetFName() != FName(TEXT("Face")))
		{
			continue;
		}

		for (USceneComponent* Hair : Face->GetAttachChildren())
		{
			if (IsValid(Hair) && Hair->GetFName() == FName(TEXT("Hair")))
			{
				Hair->SetVisibility(bVisible);
			}
		}
	}
}

void ASLArmour::AttachToOwner(FName SocketName)
{
	Super::AttachToOwner(SocketName);
	
	if (USkeletalMeshComponent* SkeletalMesh = Cast<USkeletalMeshComponent>(Mesh))
	{
		if (const ACharacter* Character = Cast<ACharacter>(GetOwner()))
		{
			// 방어구가 캐릭터의 본 포즈를 따라가도록 Leader Pose 연결
			SkeletalMesh->SetLeaderPoseComponent(Character->GetMesh());
		}
	}
}
