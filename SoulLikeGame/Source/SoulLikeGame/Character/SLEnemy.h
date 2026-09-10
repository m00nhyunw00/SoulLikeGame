#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "SLEnemy.generated.h"

class USLStateComponent;
class USLAttributeComponent;

/** 데미지 수신, 방향별 피격 반응과 사망 처리를 담당하는 적 캐릭터 */
UCLASS()
class SOULLIKEGAME_API ASLEnemy : public ACharacter
{
	GENERATED_BODY()
	
protected:
	// 체력 차감과 사망 알림을 담당하는 능력치 컴포넌트
	UPROPERTY(VisibleAnywhere)
	USLAttributeComponent* AttributeComponent;
	
	// 사망 등 다른 시스템에서 조회할 캐릭터 상태 관리
	UPROPERTY(VisibleAnywhere)
	USLStateComponent* StateComponent;

// 타격 접촉 지점에 재생할 사운드와 파티클
protected:
	UPROPERTY(EditAnywhere, Category="Effect")
	USoundCue* ImpactSound;
	
	UPROPERTY(EditAnywhere, Category="Effect")
	UParticleSystem* ImpactParticle;
	
// 적의 정면을 기준으로 공격자 위치에 따라 선택할 피격 몽타주
protected:
	UPROPERTY(EditAnywhere, Category="Montage | HitReact")
	UAnimMontage* HitReactAnimFront;
	
	UPROPERTY(EditAnywhere, Category="Montage | HitReact")
	UAnimMontage* HitReactAnimBack;
	
	UPROPERTY(EditAnywhere, Category="Montage | HitReact")
	UAnimMontage* HitReactAnimLeft;

	UPROPERTY(EditAnywhere, Category="Montage | HitReact")
	UAnimMontage* HitReactAnimRight;
	
public:
	ASLEnemy();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void Tick(float DeltaTime) override;
	
	// 데미지를 체력에 반영하고 포인트 데미지의 피격 연출 처리
	virtual float TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

public:
	// 사망 알림 수신 후 캡슐 충돌 해제 및 래그돌 전환
	virtual void OnDeath();
	
protected:
	// 타격 위치에 사운드와 파티클 재생
	void ImpactEffect(const FVector& Location);
	// 공격자 위치에 맞는 피격 몽타주 재생
	void HitReaction(const AActor* Attacker);
	// 공격자와의 수평 각도 차이로 전후좌우 피격 몽타주 선택
	UAnimMontage* GetHitReactAnimation(const AActor* Attacker) const;
};
