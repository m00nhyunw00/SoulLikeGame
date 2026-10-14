#pragma once

#include "CoreMinimal.h"
#include "Components/SphereComponent.h"
#include "Components/WidgetComponent.h"
#include "GameFramework/Character.h"
#include "Interfaces/SLCombatInterface.h"
#include "Interfaces/SLTargeting.h"
#include "SLEnemy.generated.h"

class USLRotationComponent;
class USoundCue;
class ASLWeapon;
class USLCombatComponent;
class ATargetPoint;
class USLStateComponent;
class USLAttributeComponent;

/** 무기 공격, 데미지 수신, 방향별 피격 반응과 사망 처리를 담당하는 적 캐릭터 */
UCLASS()
class SOULLIKEGAME_API ASLEnemy : public ACharacter, public ISLTargeting, public ISLCombatInterface
{
	GENERATED_BODY()
	
protected:
	// LockOn 후보 탐색과 Visibility 검사에 사용할 충돌 구체
	UPROPERTY(VisibleAnywhere)
	USphereComponent* TargetingSphereComponent;
	
	// 체력 차감과 사망 알림을 담당하는 능력치 컴포넌트
	UPROPERTY(VisibleAnywhere)
	USLAttributeComponent* AttributeComponent;
	
	// 사망 등 다른 시스템에서 조회할 캐릭터 상태 관리
	UPROPERTY(VisibleAnywhere)
	USLStateComponent* StateComponent;
	
	// 주 무기와 전투 모드, 마지막 공격 종류 관리
	UPROPERTY(VisibleAnywhere)
	USLCombatComponent* CombatComponent;
	
	// 지정 대상 방향의 수평 회전을 담당하는 컴포넌트
	UPROPERTY(VisibleAnywhere)
	USLRotationComponent* RotationComponent;
	
	// LockOn 선택 시 표시할 화면 공간 위젯
	UPROPERTY(VisibleAnywhere)
	UWidgetComponent* LockOnWidgetComponent;
	
	// 머리 위에 표시할 개별 적 체력바 컴포넌트
	UPROPERTY(VisibleAnywhere)
	UWidgetComponent* HealthBarWidgetComponent;

// Effect Section
protected:
	UPROPERTY(EditAnywhere, Category="Effect")
	USoundCue* ImpactSound;
	
	UPROPERTY(EditAnywhere, Category="Effect")
	UParticleSystem* ImpactParticle;

protected:
	// 순찰 경로로 사용할 타깃 포인트 목록
	UPROPERTY(EditAnywhere, Category="AI | Patrol")
	TArray<ATargetPoint*> PatrolPoints;
	
	// 현재 순찰 목표의 배열 인덱스
	UPROPERTY(VisibleAnywhere, Category = "AI | Patrol")
	int32 PatrolIndex = 0;

// Weapon
protected:
	// 시작 시 생성해 장착할 기본 무기 클래스
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TSubclassOf<ASLWeapon> DefaultWeaponClass;
	
// Ragdoll Section
protected:
	// 맞은 부위의 질량에 곱할 속도 변화 범위(cm/s). 작은 부위가 과하게 튀는 것을 방지한다.
	UPROPERTY(EditDefaultsOnly, Category="Ragdoll|Death Impulse", meta=(ClampMin="0", Units="cm/s"))
	FVector2D DeathImpulseSpeedRange = FVector2D(100.f, 180.f);

	// 마지막 공격 방향을 중심으로 허용할 무작위 방향 편차(도).
	UPROPERTY(EditDefaultsOnly, Category="Ragdoll|Death Impulse", meta=(ClampMin="0", ClampMax="45", Units="deg"))
	float DeathImpulseConeHalfAngle = 10.f;

private:
	// 사망 충격 계산에 사용할 마지막 타격 정보
	FVector LastHitLocation = FVector::ZeroVector;
	FVector LastHitDirection = FVector::ZeroVector;
	FName LastHitBoneName = NAME_None;
	bool bHasDeathHit = false;
	// 사망 처리와 래그돌 충격의 중복 실행 방지
	bool bDeathHandled = false;
	FTransform EncounterStartTransform;
	
protected:
	// 패링 경직 종료 예약과 액터 종료 시 취소에 사용할 타이머 핸들
	FTimerHandle ParriedDelayTimerHandle;
	// 피격 스턴 종료 예약과 액터 종료 시 취소에 사용할 타이머 핸들
	FTimerHandle StunnedDelayTimerHandle;

	// 피격 시 추가 스턴이 발생할 확률(%)
	UPROPERTY(EditAnywhere)
	float StunnedRate = 0;
	// 피해량 1당 추가되는 스턴 확률(%p)
	UPROPERTY(EditAnywhere)
	float StunChancePerDamage = 1.f;
	// 피해량 1당 추가되는 경직 시간(초)
	UPROPERTY(EditAnywhere)
	float StunTimePerDamage = 0.035f;
	// 양손무기 스턴 확률 증가 계수
	UPROPERTY(EditAnywhere)
	float StunChanceBuffRate = 1.5f;
	
public:
	ASLEnemy();

	// 플레이어 사망 시 살아 있는 적의 전투 상태와 시작 위치 복구
	virtual void ResetEncounter();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void Tick(float DeltaTime) override;
	
	// 데미지를 체력에 반영하고 포인트 데미지의 피격 연출 처리
	virtual float TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;
	
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	
protected:
	// 사망 알림 수신 후 캡슐 충돌 해제 및 래그돌 전환
	virtual void OnDeath();
	// 사망 상태 등록과 AI 타깃·체력바 정리
	void SetDeathState();
	// 능력치 변경 델리게이트 수신 콜백
	void OnAttributeChanged(ESLAttributeType AttributeType, float InValue);
	// 머리 위 체력바의 색상과 최초 표시 비율 초기화
	void SetupHealthBar();
	
protected:
	// 래그돌 전환 후 마지막 피격 부위에 한 번만 충격을 준다.
	void ApplyDeathImpulse();

	// 타격 위치에 사운드와 파티클 재생
	void ImpactEffect(const FVector& Location);
	// 방향별 피격 몽타주 재생과 가한 데미지에 비례한 확률 스턴 처리
	void HitReaction(const AActor* Attacker, float DamageAmount);
	
public:
	// 록온 선택 여부에 따라 표시 위젯 갱신
	virtual void OnTargeted(bool bTargeted) override;
	// 상태 컴포넌트가 존재하고 사망 상태가 아닌 경우 선택 허용
	virtual bool CanBeTargeted() override;
	
	// Notify의 주·보조 타격 판정 요청을 현재 무기로 중계
	virtual void ActivateWeaponCollision(EWeaponCollisionType WeaponCollisionType) override;
	virtual void DeactivateWeaponCollision(EWeaponCollisionType WeaponCollisionType) override;
	// 공격 몽타주 재생과 종료 델리게이트 연결 성공 여부 반환
	virtual bool PerformAttack(FGameplayTag& AttackTypeTag, FOnMontageEnded& MontageEndedDelegate) override;
	// 공격이 패링당했을 때 경직 반응과 지연 복구 시작
	virtual void Parried() override;
	
	// 머리 위 체력바 표시 여부 제어
	void ToggleHealthBarVisibility(bool bVisibility);
	// AI의 타깃 감지 알림에 파생 클래스의 전용 반응을 연결하는 확장 지점
	virtual void SeeTarget(AActor* InTargetActor);
public:
	// 순찰 지점 미등록 또는 인덱스 상한 초과 시 nullptr 반환
	FORCEINLINE ATargetPoint* GetPatrolPoint()
	{
		return PatrolPoints.Num() >= (PatrolIndex + 1) ? PatrolPoints[PatrolIndex] : nullptr;
	}
	// 다음 순찰 지점으로 순환; 비어 있지 않은 PatrolPoints 전제
	FORCEINLINE void IncrementPatrolPointIndex()
	{
		PatrolIndex = (PatrolIndex + 1) % PatrolPoints.Num();
	}
};
