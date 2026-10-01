#pragma once

#include "CoreMinimal.h"
#include "SLDefine.h"
#include "Animation/AnimInstance.h"
// Unreal Header Tool 생성 코드. 항상 마지막 include로 유지
#include "SLAnimInstance.generated.h"

// 헤더 의존성을 줄이기 위한 전방 선언
class UCharacterMovementComponent;

/** 캐릭터의 이동 상태와 전투 모드·스타일을 애니메이션 그래프에 전달하는 AnimInstance */
UCLASS()
class SOULLIKEGAME_API USLAnimInstance : public UAnimInstance
{
	GENERATED_BODY()
	
protected:
	// 초기화 시 캐싱할 소유 캐릭터와 이동 컴포넌트
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "References")
	ACharacter* Character;
	
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "References")
	UCharacterMovementComponent* MovementComponent;
	
protected:
	// 애니메이션 전환 조건으로 사용할 이동 데이터
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement Data")
	FVector Velocity;
	
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement Data")
	float GroundSpeed;
	
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement Data")
	bool bShouldMove;
	
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement Data")
	bool bIsFalling;
	
	// 캐릭터 정면 기준 수평 이동 각도; 전후좌우 이동 애니메이션 선택용
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement Data")
	float Direction;
	
protected:
	// 전투·비전투 애니메이션 전환 기준; 전투 컴포넌트 알림으로 갱신
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat Data")
	bool bCombatEnabled = false;
	
	// 검·방패, 양손 무기 등 무기별 애니메이션 선택 기준
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat Data")
	ECombatType CombatType = ECombatType::None;
	
	// 애니메이션 그래프에 전달할 방어 자세 여부
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat Data")
	bool bShouldBlocking = false;

public:
	USLAnimInstance();
	
	// 캐릭터·이동 컴포넌트 참조 캐싱 및 전투 모드 알림 구독
	virtual void NativeInitializeAnimation() override;

	// 애니메이션 그래프에 전달할 이동 상태 갱신
	virtual void NativeUpdateAnimation(float DeltaSeconds) override;

public:
	// ResetMovementInput Notify 수신 시 이동 입력 허용 복구
	UFUNCTION()
	void AnimNotify_ResetMovementInput();
	
	// ResetState Notify 수신 시 캐릭터 상태 태그 초기화
	UFUNCTION()
	void AnimNotify_ResetState();
	
// Animation
public:
	// 무기 장착 시 전달받은 전투 스타일 갱신
	void UpdateCombatMode(const ECombatType InCombatType);
	// 캐릭터의 방어 시작·종료 요청을 애니메이션용 값에 반영
	void UpdateBlocking(bool InShouldBlocking);
	
protected:
	// 전투 컴포넌트의 델리게이트를 수신해 애니메이션용 전투 모드 동기화
	void OnChangedCombat(const bool bInCombatEnabled);
};
