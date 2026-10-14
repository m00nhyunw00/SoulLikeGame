#pragma once

#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "GameFramework/Character.h"
#include "Interfaces/SLCombatInterface.h"
#include "Data/SLStartingLoadout.h"
// Unreal Header Tool 생성 코드. 항상 마지막 include로 유지
#include "SLCharacter.generated.h"

class ASLChest;
class USoundCue;
class USLPotionInventoryComponent;
class ASLArmour;
class ASLFistWeapon;
class USLTargetingComponent;
class USLStateComponent;
class USLPlayerHUDWidget;
struct FInputActionValue;
class UInputAction;
class UInputMappingContext;
class USpringArmComponent;
class UCameraComponent;
class USLAttributeComponent;
class USLCombatComponent;

/** 카메라와 Enhanced Input을 구성하는 3인칭 플레이어 캐릭터 */
UCLASS()
class SOULLIKEGAME_API ASLCharacter : public ACharacter, public ISLCombatInterface
{
	GENERATED_BODY()
	
protected:
	// 게임 시작 시 장착할 부위별 기본 방어구
	UPROPERTY(EditDefaultsOnly, Category = "Equipment | Armour")
	TArray<TSubclassOf<ASLArmour>> DefaultArmourClasses;

	UPROPERTY(Transient)
	FSLStartingLoadout StartingLoadout;
	bool bUseStartingLoadout = false;

private:
	// 에디터 노출 및 Unreal 가비지 컬렉션 추적
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Camera, meta = (AllowPrivateAccess = "true"))
	USpringArmComponent* CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Camera, meta = (AllowPrivateAccess = "true"))
	UCameraComponent* FollowCamera;

	// Details 패널에서 지정할 Enhanced Input 에셋
	UPROPERTY(EditAnywhere, Category = "Input")
	UInputMappingContext* DefaultMappingContext;

	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* MoveAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* LookAction;

	// 길게 누르면 질주, 짧게 누르면 구르기를 처리할 Input Action
	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* SprintRollingAction;

	// 주변 상호작용 대상 탐색용 입력
	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* InteractAction;
	
	// 무기 장착·해제 동작을 요청할 입력
	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* ToggleCombatAction;

	// Attack 입력
	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* AttackAction;
	
	// Heavy Attack 입력
	UPROPERTY(EditAnywhere,Category = "Input")
	UInputAction* HeavyAttackAction;
	
	// LockOn 시작·해제 입력
	UPROPERTY(EditAnywhere,BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	UInputAction* LockOnTargetAction;
	
	// 왼쪽으로 타겟 전환
	UPROPERTY(EditAnywhere,BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	UInputAction* LeftTargetAction;
	
	// 오른쪽으로 타겟 전환
	UPROPERTY(EditAnywhere,BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	UInputAction* RightTargetAction;
	
	// 짧게 누르면 패링, 길게 누르면 방어하는 공통 입력
	UPROPERTY(EditAnywhere,BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	UInputAction* BlockAction;
	
	// 기존 BP 호환용 참조; 실제 패링 입력은 BlockAction에서 처리
	UPROPERTY(EditAnywhere,BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	UInputAction* ParryAction;
	
	// 포션 마시기 입력
	UPROPERTY(EditAnywhere,BlueprintReadOnly, Category = "Input", meta = (AllowPrivateAccess = "true"))
	UInputAction* ConsumeAction;

private:
	// 체력·스태미나와 사망 알림을 관리하는 ActorComponent
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	USLAttributeComponent* AttributeComponent;

	// 캐릭터 상태와 이동 입력 허용 여부를 관리
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	USLStateComponent* StateComponent;
	
	// 캐릭터의 주 무기 참조 관리
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	USLCombatComponent* CombatComponent;
	
	// 록온 대상 탐색·전환과 추적 회전 관리
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	USLTargetingComponent* TargetingComponent;
	
	// 포션 인벤토리 관리
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	USLPotionInventoryComponent* PotionInventoryComponent;

// Effect Section
protected:
	// 포인트 접촉 지점 또는 범위 데미지 중심에서 재생할 타격 효과
	UPROPERTY(EditAnywhere, Category="Effect")
	USoundCue* ImpactSound;
	
	UPROPERTY(EditAnywhere, Category="Effect")
	UParticleSystem* ImpactParticle;
	
	// 방어 타격 연출에 사용할 사운드와 파티클
	UPROPERTY(EditAnywhere, Category="Effect")
	USoundCue* BlockingSound;
	
	UPROPERTY(EditAnywhere, Category="Effect")
	UParticleSystem* BlockingParticle;
	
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
	
	// 구르기 동작에 사용할 애니메이션 몽타주
	UPROPERTY(EditAnywhere, Category = "Montage")
	UAnimMontage* RollingMontage;

	// 포션 음용 동작에 사용할 애니메이션 몽타주
	UPROPERTY(EditAnywhere, Category = "Montage")
	UAnimMontage* DrinkingMontage;

protected:
	// BeginPlay에서 생성할 플레이어 HUD 위젯 클래스
	UPROPERTY(EditAnywhere, Category = "UI")
	TSubclassOf<UUserWidget> PlayerHUDWidgetClass;

	// 생성된 HUD 인스턴스의 가비지 컬렉션 추적
	UPROPERTY()
	USLPlayerHUDWidget* PlayerHUDWidget;
	
// 주먹 무기
protected:
	// 시작 시 생성할 기본 주먹 무기 클래스
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TSubclassOf<ASLFistWeapon> FistWeaponClass;

protected:
	// CharacterMovement에 적용할 질주 속도
	UPROPERTY(EditAnywhere, Category = "Movement Speed")
	float SprintSpeed = 750.f;

	// 질주·방어 종료 시 복원할 일반 이동 속도
	UPROPERTY(EditAnywhere, Category = "Movement Speed")
	float NormalSpeed = 500.f;
	
	// 방어 자세 속도
	UPROPERTY(EditAnywhere, Category = "Movement Speed")
	float BlockingSpeed = 250.f;
	
	// 질주 상태
	UPROPERTY(VisibleAnywhere, Category = "Movement Speed")
	bool bSprinting = false;
	
// Combo Section
protected:
	// 개별 공격 종료 후의 후속 입력 유예 시간까지 포함한 콤보 유지 여부
	bool bComboSequenceRunning = false;
	// Notify로 제어하는 후속 공격 입력 허용 여부
	bool bCanComboInput = false;
	// 공격 종류별 몽타주 배열에서 사용할 콤보 순서
	int32 ComboCounter = 0;
	// 입력 허용 구간 종료 시 소비할 후속 공격 예약 여부
	bool bSavedComboInput = false;
	// 콤보 리셋 타이머 핸들
	FTimerHandle ComboResetTimerHandle;
	
protected:
	// 마지막 피격 시 계산한 공격자의 방어 허용 방향 포함 여부
	bool bFacingEnemy = false;
	
	// 무적 프레임 활성화 여부
	bool bEnabledIFrame = false;
	
public:
	ASLCharacter();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void Tick(float DeltaTime) override;

	// Controller 변경 시 로컬 플레이어에 입력 매핑 등록
	virtual void NotifyControllerChanged() override;

	// Input Action과 C++ 처리 함수 바인딩
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

public:
	// AnimInstance 등 외부 객체에서 상태 컴포넌트 조회
	FORCEINLINE USLStateComponent* GetStateComponent() const { return StateComponent; }

	// 적 AI의 타깃 해제 판단에 사용할 사망 여부 조회
	bool IsDeath() const;
	
	// 패링·방어에 따른 피해 반영과 포인트·범위 데미지별 피격 처리
	virtual float TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;
	// 이동·몽타주 중단 후 래그돌 전환 및 마지막 타격 충격 적용
	virtual void OnDeath();
	// 동일 캐릭터와 장비를 유지하면서 사망 상태와 래그돌 복구
	void RespawnAt(const FTransform& SpawnTransform, int32 PotionQuantity = 3);
	// 지연 스폰 완료 전에만 시작 장비 지정
	void ConfigureStartingLoadout(const FSLStartingLoadout& Loadout);
	// 컨트롤러의 Pawn 지정이 끝난 뒤 HUD 생성
	void CreatePlayerHUD();
	// 지정 위치의 일반·방어 타격 사운드와 파티클 재생
	void ImpactEffect(const FVector& Location, bool bBlocked);
	// 지정 위치에 방패 타격 사운드와 파티클 재생
	void ShieldBlockingEffect(const FVector& Location);
	// 방어 여부와 데미지 반응 타입에 따른 방어·방향별 피격·넉백 몽타주 재생
	void HitReaction(const AActor* Attacker, bool bBlocked, const EDamageType InDamageType);
	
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
	FTransform InitialMeshRelativeTransform = FTransform::Identity;
	FName InitialMeshCollisionProfile;
	ECollisionEnabled::Type InitialCapsuleCollision = ECollisionEnabled::QueryAndPhysics;
	FName DeathWeaponCollisionProfile;
	bool bDeathWeaponGravity = false;
	FTimerHandle DeathWeaponDropTimer;
	
	// 넉백으로 인한 구르기 차단 여부
	bool bKnockbackRollLocked = false;

	// 넘어진 이후 구르기 허용까지의 추가 대기 시간
	float KnockbackRecoveryDelay = 0.f;

	// 넉백 후 구르기 허용까지의 타이머
	FTimerHandle KnockbackRecoveryTimer;
	
protected:
	// 래그돌 전환 후 마지막 피격 부위에 한 번만 충격을 준다.
	void ApplyDeathImpulse();
	
protected:
	// 속도와 가속도를 함께 확인한 실제 이동 여부
	bool IsMoving() const;
	
	// 현재 캐릭터 상태에서 장착·해제 동작을 시작할 수 있는지 확인
	bool CanToggleCombat() const;
	
	// 질주 여부 조회
	FORCEINLINE bool IsSprinting() const { return bSprinting; }
	
	// 무적 상태 여부 조회
	FORCEINLINE bool CanReceiveDamage() const { return !bEnabledIFrame; }
	
	// Axis2D 입력을 카메라 기준 이동 방향으로 변환
	void Move(const FInputActionValue& Values);

	// Axis2D 입력을 Controller의 Yaw/Pitch에 반영
	void Look(const FInputActionValue& Values);

	// 스태미나와 이동 여부 확인 후 질주 적용
	void Sprinting();

	// 일반 이동 속도로 복원
	void StopSprint();

	// 스태미나를 소비하고 구르기 동작 시작
	void Rolling();
	
	// 물체와 상호작용
	void Interact();
	
	// 현재 전투 모드에 따라 장착 또는 해제 몽타주 재생
	void ToggleCombat();
	
	// Attack
	void AutoToggleCombat();
	void Attack();
	void SpecialAttack();
	void HeavyAttack();
	
	// 입력 요청을 타겟팅 컴포넌트의 록온 토글 및 좌우 전환에 전달
	void LockOnTarget();
	void LeftTarget();
	void RightTarget();
	
	// 방어 모드
	void Blocking();
	void BlockingEnd();
	
	// 스태미나를 소비해 무기별 패링 동작 시작
	void Parrying();
	
	// 음용 가능 여부 확인 후 포션 음용 상태와 몽타주 시작
	void Consume();

protected:
	// 질주 여부에 따른 달리기 공격·약공격 태그 선택
	FGameplayTag GetAttackPerform() const;
	
	// 공격 가능 조건 체크
	bool CanPerformAttack(const FGameplayTag& AttackTypeTag) const;
	
	// 공격 실행
	void DoAttack(const FGameplayTag& AttackTypeTag);
	
	// 콤보 실행
	void ExecuteComboAttack(const FGameplayTag& AttackTypeTag);
	
	// 콤보 초기화
	void ResetCombo();
	
	// 방어 모드 가능 여부
	bool CanPlayerBlock() const;
	
	// 공격자 방향·방어 자세·스태미나를 종합한 타격 방어 가능 여부
	bool CanPerformBlocking() const;
	
	// 패링 가능 여부
	bool CanPerformParry() const;
	
	// 현재 행동 상태에 따른 구르기 진입 가능 여부
	bool CanRolling() const;

	// 패링 판정 구간과 공격자 방향에 따른 성공 여부
	bool ParriedAttackSucceed() const;
	
	// 포션 잔량과 현재 행동 상태에 따른 음용 가능 여부
	bool CanDrinkPotion() const;

	// 피격 시 음용 중인 포션 액터 제거
	void InterruptWhileDrinking() const;

// Combo AnimNotify Section
public:
	void EnableComboWindow();
	void DisableComboWindow();
	void AttackFinished(const float ComboResetDelay);
	
public:
	// 전투 인터페이스의 타격 판정 요청을 캐릭터의 주 무기로 중계
	virtual void ActivateWeaponCollision(EWeaponCollisionType WeaponCollisionType) override;
	virtual void DeactivateWeaponCollision(EWeaponCollisionType WeaponCollisionType) override;
	virtual void ToggleIFrames(const bool bEnabled) override;
	
public:
	// 넘어짐 완료 Notify에서 거리별 회복 대기 시작
	void OnKnockdownLanded();

protected:
	// 넉백 회복 대기 종료 후 구르기 허용
	void UnlockKnockbackRoll();
	
private:
	// 현재 열고 있는 상자
	TWeakObjectPtr<ASLChest> OpeningChest;

	UPROPERTY(EditDefaultsOnly, Category = "Interaction", meta = (ClampMin = "0.0"))
	float InteractionRadius = 250.f;
};
