#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "SLDefine.h"
#include "Components/SLWeaponCollisionComponent.h"
#include "Equipments/SLEquipment.h"
#include "Data/SLCombatStatRows.h"
#include "SLWeapon.generated.h"

class USLMontageActionData;

class USLCombatComponent;

class UParticleSystemComponent;

UCLASS()
class SOULLIKEGAME_API ASLWeapon : public ASLEquipment
{
	GENERATED_BODY()
	
protected:
	virtual void BeginPlay() override;
	
protected:
	// 무기를 꺼냈을 때 사용할 장착 소켓
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Socket")
	FName EquipSocketName;
	
	// 무기를 보관할 때 사용할 소켓
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Socket")
	FName UnequipSocketName;
	
	// 장착 시 애니메이션 그래프에 전달할 무기의 전투 스타일
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment")
	ECombatType CombatType = ECombatType::SwordShield;
	
// Montage Section
protected:
	UPROPERTY(EditAnywhere, Category="Montage | HitReact")
	UAnimMontage* HitReactAnimFront;
	
	UPROPERTY(EditAnywhere, Category="Montage | HitReact")
	UAnimMontage* HitReactAnimBack;
	
	UPROPERTY(EditAnywhere, Category="Montage | HitReact")
	UAnimMontage* HitReactAnimLeft;

	UPROPERTY(EditAnywhere, Category="Montage | HitReact")
	UAnimMontage* HitReactAnimRight;
	
	// 무기별 행동 태그와 몽타주 목록을 연결하는 데이터 에셋
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Equipment | Animation")
	USLMontageActionData* MontageActionData;
	
// Component Section
protected:
	// 주 무기의 소켓 트레이스와 타격 대상 검출 담당
	UPROPERTY(VisibleAnywhere)
	USLWeaponCollisionComponent* WeaponCollision;	
	// 쌍수 무기 등에서 사용할 독립적인 보조 타격 판정
	UPROPERTY(VisibleAnywhere)
	USLWeaponCollisionComponent* SecondWeaponCollision;
	
protected:
	// 소유 액터의 전투 컴포넌트 참조 캐싱
	UPROPERTY()
	USLCombatComponent* CombatComponent;
	
// Data Section
protected:
	// 데이터 테이블과 사용할 행
	UPROPERTY(EditDefaultsOnly, Category = "Equipment | Data")
	FDataTableRowHandle StatData;

	// 테이블에서 가져온 장비 등급
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Equipment | Data")
	ESLEquipmentGrade Grade = ESLEquipmentGrade::Unspecified;

	// 공격별 소모 스태미나 데이터
	UPROPERTY(EditAnywhere)
	TMap<FGameplayTag, float> StaminaCostMap;
	
	// 기본 데미지
	UPROPERTY(EditAnywhere)
	float BaseDamage = 15.f;
	
	// 공격 태그별 기본 데미지 배율
	UPROPERTY(EditAnywhere)
	TMap<FGameplayTag, float> DamageMultiplierMap; 
	
	// AI가 공격을 시작할 거리
	UPROPERTY(EditDefaultsOnly, BlueprintReadWrite, Category = "Equipment | AI")
	float AttackDistance = 15.f;
	
protected:
	// 무기 메시의 소켓을 따라 생성할 잔상
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Equipment | Trail")
	TObjectPtr<UParticleSystemComponent> WeaponTrail;

	// 잔상의 시작점과 끝점
	UPROPERTY(EditAnywhere, Category = "Equipment | Trail")
	FName TrailStartSocket = TEXT("WeaponStart");

	UPROPERTY(EditAnywhere, Category = "Equipment | Trail")
	FName TrailEndSocket = TEXT("WeaponEnd");
	
public:
	ASLWeapon();
	
public:
	// 무기 소켓 사이의 잔상 생성 시작
	void BeginWeaponTrail();

	// 새 잔상 생성 종료
	void EndWeaponTrail();
	
public:
	// 주 무기로 등록하고 현재 전투 모드에 맞는 소켓에 부착
	virtual void EquipItem() override;
	
	// 행동 태그와 인덱스로 무기별 몽타주 조회
	UAnimMontage* GetMontageForTag(const FGameplayTag& Tag, const int32 Index = 0) const;
	// 무기에 설정된 행동 태그별 몽타주 중 하나를 무작위로 조회
	UAnimMontage* GetRandomMontageForTag(const FGameplayTag& Tag) const;
	// 무기 기준 공격자 방향에 대응하는 피격 몽타주 조회
	UAnimMontage* GetHitReactMontage(const AActor* Attacker) const;
	// 
	FORCEINLINE float GetAttackDistance() const { return AttackDistance; }
	
	// 공격별 소모 스태미나 조회
	float GetStaminaCost(const FGameplayTag& InTag) const;
	// 마지막 공격 태그의 배율을 적용한 데미지 조회
	float GetAttackDamage() const;
	
	// 외부 장착·해제 처리에서 사용할 소켓 이름 조회
	FORCEINLINE FName GetEquipSocketName() const {return EquipSocketName;}
	FORCEINLINE FName GetUnequipSocketName() const {return UnequipSocketName;}
	// AnimNotifyState에서 주 무기의 타격 구간을 제어할 컴포넌트 조회
	FORCEINLINE USLWeaponCollisionComponent* GetCollision() const {return WeaponCollision;}
	// 무기에 지정된 전투 스타일 조회; 전투 모드 활성 여부와는 별개
	FORCEINLINE ECombatType GetCombatType() const {return CombatType;}
	// 등급 조회
	FORCEINLINE ESLEquipmentGrade GetGrade() const { return Grade; }
	// 액터 생성 전에도 데이터 테이블 기준 등급 조회
	ESLEquipmentGrade GetConfiguredGrade() const;
	
public:
	// 지정한 주·보조 판정의 타격 기록 초기화 후 트레이스 시작
	virtual void ActivateCollision(EWeaponCollisionType InCollisionType);
	// 지정한 주·보조 판정의 트레이스 중단
	virtual void DeactivateCollision(EWeaponCollisionType InCollisionType);
	
public:
	// 무기의 Collision에 검출된 Actor에 Damage를 전달
	void OnHitActor(const FHitResult& Hit);
};
