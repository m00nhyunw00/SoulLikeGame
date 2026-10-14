#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "Components/ActorComponent.h"
#include "Equipments/SLEquipment.h"
#include "SLCombatComponent.generated.h"


class ASLShield;
class ASLArmour;
enum class EArmourType : uint8;
class ASLWeapon;

// 전투 모드 활성 여부(bool)를 여러 구독자에게 전달하는 C++ 델리게이트 타입
DECLARE_MULTICAST_DELEGATE_OneParam(FDelegateOnChangedCombat, bool);
// 주 무기·방패 변경 알림용 C++ 델리게이트 타입
DECLARE_MULTICAST_DELEGATE(FDelegateOnChangedWeapon);
// 방어구 변경 알림용 C++ 델리게이트 타입
DECLARE_MULTICAST_DELEGATE(FDelegateOnChangedArmour);

/** 주 무기·방패·부위별 방어구와 전투 모드를 관리하고 장비·모드 갱신을 알리는 전투 컴포넌트 */
UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SOULLIKEGAME_API USLCombatComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	// AnimInstance 등에서 구독할 전투 모드 갱신 알림
	FDelegateOnChangedCombat OnChangedCombat;
	
	// SetWeapon·SetShield에서 공통으로 발신하는 장비 갱신 알림
	FDelegateOnChangedWeapon OnChangedWeapon;
	
	// SetArmour에서 발신하는 방어구 갱신 알림
	FDelegateOnChangedArmour OnChangedArmour;

protected:
	// 현재 등록된 주 무기; UPROPERTY로 참조 추적
	UPROPERTY()
	ASLWeapon* MainWeapon;
	
	// 장착 부위별로 하나씩 관리하는 방어구 참조
	UPROPERTY()
	TMap<EArmourType, ASLArmour*> ArmourMap;
	
	// 주 무기와 별도로 관리하는 방패 참조
	UPROPERTY()
	ASLShield* Shield;
	
	// 무기를 꺼낸 전투 모드 여부
	UPROPERTY(EditAnywhere)
	bool bCombatEnabled = false;
	
	// 방어 모드 여부
	UPROPERTY(EditAnywhere)
	bool bBlockingEnabled = false;
	
	// 무기의 데미지 배율 계산에 사용할 마지막 공격 태그
	UPROPERTY(VisibleAnywhere)
	FGameplayTag LastAttackType;

public:	
	USLCombatComponent();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
		
public:
	// 주 무기 참조 갱신; 실제 소켓 부착은 무기에서 처리
	void SetWeapon(ASLWeapon* NewWeapon);
	// 같은 부위의 기존 방어구를 교체하고 새 방어구 등록
	void SetArmour (ASLArmour* NewArmour);
	// 방패 참조 갱신; 소켓 배치는 방패와 무기의 장착 처리에서 수행
	void SetShield (ASLShield* NewShield);
	
public:
	FORCEINLINE bool IsCombatEnabled() const { return bCombatEnabled; }
	FORCEINLINE bool IsBlockingEnabled() const { return bBlockingEnabled; }
	// 전투 모드 저장 및 구독자 알림; 소켓 부착과 몽타주 재생은 별도 처리
	void SetCombatEnabled(const bool bEnabled);
	// 방어 여부 저장; 애니메이션과 상태 태그는 캐릭터에서 별도 갱신
	FORCEINLINE void SetBlockingEnabled(const bool bEnabled) { bBlockingEnabled = bEnabled; }
	
	// 장착·해제 동작에 사용할 주 무기 조회
	FORCEINLINE ASLWeapon* GetMainWeapon() const { return MainWeapon; }
	// 해당 부위의 방어구 조회; 미등록 시 nullptr 반환
	FORCEINLINE ASLArmour* GetArmour(const EArmourType ArmourType)
	{
		if (ArmourMap.Contains(ArmourType))
		{
			return ArmourMap[ArmourType];
		}
		return nullptr;
	}
	FORCEINLINE ASLShield* GetShield() const { return Shield; }
	
	// 마지막 AttackType 조회 및 설정
	FORCEINLINE FGameplayTag GetLastAttackType() const {return LastAttackType;}
	FORCEINLINE void SetLastAttackType(const FGameplayTag& NewAttackTypeTag) {LastAttackType = NewAttackTypeTag;}
	
public:
	// 지정한 장비 클래스로 소유 액터 위치에 픽업 아이템 생성
	void SpawnPickupItem(const AActor* OwnerActor, const TSubclassOf<ASLEquipment>& NewEquipmentClass) const;
};
