#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
// Unreal Header Tool 생성 코드. 항상 마지막 include로 유지
#include "SLCharacter.generated.h"

// 헤더 의존성을 줄이기 위한 전방 선언
struct FInputActionValue;
class UInputAction;
class UInputMappingContext;
class USpringArmComponent;
class UCameraComponent;

/** 카메라와 Enhanced Input을 구성하는 3인칭 플레이어 캐릭터 */
UCLASS()
class SOULLIKEGAME_API ASLCharacter : public ACharacter
{
	GENERATED_BODY()

private:
	// 에디터 노출 및 Unreal 가비지 컬렉션 추적
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Camera, meta = (AllowPrivateAccess = "true"))
	USpringArmComponent* CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Camera, meta = (AllowPrivateAccess = "true"))
	UCameraComponent* FollowCamera;

	// Details 패널에서 지정할 Enhanced Input 에셋
	UPROPERTY(EditAnywhere)
	UInputMappingContext* DefaultMappingContext;

	UPROPERTY(EditAnywhere)
	UInputAction* MoveAction;

	UPROPERTY(EditAnywhere)
	UInputAction* LookAction;
	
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

protected:
	// Axis2D 입력을 카메라 기준 이동 방향으로 변환
	void Move(const FInputActionValue& Values);

	// Axis2D 입력을 Controller의 Yaw/Pitch에 반영
	void Look(const FInputActionValue& Values);
};
