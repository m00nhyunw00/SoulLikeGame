#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
// Unreal Header Tool 생성 코드. 항상 마지막 include로 유지
#include "SLAnimInstance.generated.h"

// 헤더 의존성을 줄이기 위한 전방 선언
class UCharacterMovementComponent;

/** 캐릭터의 이동 상태를 애니메이션 그래프에 전달하는 AnimInstance */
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
	
public:
	USLAnimInstance();
	
	// 소유 캐릭터와 이동 컴포넌트 참조 캐싱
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
};
