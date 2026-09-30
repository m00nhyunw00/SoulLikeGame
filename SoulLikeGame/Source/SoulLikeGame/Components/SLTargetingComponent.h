#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Components/ActorComponent.h"
#include "Kismet/KismetSystemLibrary.h"
#include "SLTargetingComponent.generated.h"


class UCameraComponent;

/** 록온 대상 탐색·전환과 대상 추적 회전을 담당하는 컴포넌트 */
UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SOULLIKEGAME_API USLTargetingComponent : public UActorComponent
{
	GENERATED_BODY()
	
protected:
	// LockOn 시킬 후보군을 감지할 영역의 크기 (반지름)
	UPROPERTY(EditAnywhere, BlueprintReadOnly)
	float TargetingRadius = 800.f;
	
	// LockOn시 카메라 회전 속도
	UPROPERTY(EditAnywhere, BlueprintReadOnly)
	float FaceLockOnRotationSpeed = 20.f;
	
	// 디버그 드로우 타입
	UPROPERTY(EditAnywhere)
	TEnumAsByte<EDrawDebugTrace::Type> DrawDebugType = EDrawDebugTrace::ForDuration;
	
protected:
	// 탐색 중심과 회전 제어에 사용할 캐릭터 참조
	UPROPERTY()
	ACharacter* Character;
	
	// 시야 방향과 좌우 전환 판정에 사용할 카메라 참조
	UPROPERTY()
	UCameraComponent* Camera;
	
	// 현재 LockOn된 대상
	UPROPERTY()
	AActor* LockedTargetActor;
	
	// LockOn 상태 관리
	bool bIsLockOn = false;

public:	
	USLTargetingComponent();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

public:
	// 현재 상태에 따라 록온 시작 또는 해제
	void ToggleLockOn();
	
	// 지정 방향에서 후보를 다시 선택하고 대상 전환
	void SwitchingLockedOnActor(ESwitchingDirection InDirection);
	
	// LockOn 상태
	FORCEINLINE bool IsLockOn() const { return bIsLockOn; }
	
protected:
	// 주변 전용 충돌 영역에서 타겟팅 가능한 액터 수집
	void FindTargets(OUT TArray<AActor*>& OutTargetingActor) const;
	
	// 방향 조건을 만족하며 카메라 전방과의 내적 점수가 가장 큰 대상 선택
	AActor* FindClosestTarget(TArray<AActor*>& InTargets, ESwitchingDirection InDirection = ESwitchingDirection::None) const;
	
	// 캐릭터 회전 기준을 이동 방향에서 컨트롤러 목표 회전으로 전환
	void OrientCamera() const;
	
	// 캐릭터 회전 기준을 이동 방향으로 복원
	void OrientMovement() const;
	
	// 대상 방향으로 ControlRotation을 보간해 시점 추적
	void FaceLockOnActor();
	
	// 대상 지정·선택 알림 후 록온 회전 모드 적용
	void LockOnTarget();
	
	// 대상 해제 알림 후 참조 초기화 및 이동 회전 복원
	void StopLockOn();
};
