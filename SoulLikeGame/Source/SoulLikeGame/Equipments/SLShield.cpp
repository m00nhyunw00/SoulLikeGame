#include "Equipments/SLShield.h"

#include "SLWeapon.h"
#include "Components/SLAttributeComponent.h"
#include "Components/SLCombatComponent.h"

class USLAttributeComponent;

ESLEquipmentGrade ASLShield::GetConfiguredGrade() const
{
	const FSLDefenceStatRow* Row = StatData.GetRow<FSLDefenceStatRow>(TEXT("BossStartingLoadout"));
	return Row ? Row->Grade : Grade;
}

ASLShield::ASLShield()
{
	// 방패 데이터 테이블 로드
	static ConstructorHelpers::FObjectFinder<UDataTable> ShieldTable(TEXT("/Game/_Game/Data/DT_ShieldStats.DT_ShieldStats"));

	if (ShieldTable.Succeeded())
	{
		StatData.DataTable = ShieldTable.Object;
	}
}

void ASLShield::BeginPlay()
{
	// BP에서 선택한 방패 데이터 조회
	const FSLDefenceStatRow* Row = StatData.GetRow<FSLDefenceStatRow>(TEXT("ASLShield::BeginPlay"));

	if (Row)
	{
		// 기존 기본값을 데이터 테이블 값으로 교체
		DefenseAmount = Row->DefenseAmount;
		Grade = Row->Grade;
	}
	else
	{
		// 조회 실패 시 생성자·BP 기본값 유지
		UE_LOG(LogTemp, Warning, TEXT("%s: 방패 데이터 조회 실패. 기존 기본값 유지. RowName=%s"), *GetName(), *StatData.RowName.ToString());
	}

	Super::BeginPlay();
}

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

void ASLShield::AttachToOwner(FName SocketName)
{
	Super::AttachToOwner(SocketName);

	AActor* OwnerActor = GetOwner();
	
	if (!IsValid(OwnerActor))
	{
		return;
	}

	USLAttributeComponent* AttributeComponent = OwnerActor->GetComponentByClass<USLAttributeComponent>();
	check(AttributeComponent)
	
	// 실제로 소유자의 등 소켓에 부착됐는지 확인
	const bool bOnBack = !UnequipSocketName.IsNone()
		&& GetAttachParentActor() == OwnerActor
		&& GetAttachParentSocketName() == UnequipSocketName;

	const float NewDefenseAmount = bOnBack ? FMath::Max(0.f, DefenseAmount) : 0.f;

	// 기존 기여분을 제거하고 현재 상태의 방어력 반영
	AttributeComponent->DecreaseDefence(AppliedDefenseAmount);
	AttributeComponent->IncreaseDefence(NewDefenseAmount);

	AppliedDefenseAmount = NewDefenseAmount;
}

void ASLShield::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// 교체 등으로 방패가 제거될 때 남은 방어력 보너스 회수
	if (AActor* OwnerActor = GetOwner(); IsValid(OwnerActor))
	{
		if (USLAttributeComponent* AttributeComponent = OwnerActor->GetComponentByClass<USLAttributeComponent>())
		{
			AttributeComponent->DecreaseDefence(AppliedDefenseAmount);
		}
	}

	AppliedDefenseAmount = 0.f;

	Super::EndPlay(EndPlayReason);
}
