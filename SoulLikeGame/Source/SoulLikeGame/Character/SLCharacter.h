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
class USLAttributeComponent;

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
	UPROPERTY(EditAnywhere, Category = "Input")
	UInputMappingContext* DefaultMappingContext;

	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* MoveAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* LookAction;

	// 질주 시작과 종료를 감지할 Input Action
	UPROPERTY(EditAnywhere, Category = "Input")
	UInputAction* SprintAction;

private:
	// 스태미나 수치와 소비를 관리하는 ActorComponent
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	USLAttributeComponent* AttributeComponent;

protected:
	// CharacterMovement에 적용할 질주 속도
	UPROPERTY(EditAnywhere, Category = "Sprinting")
	float SprintSpeed = 750.f;

	// 질주 종료 시 복원할 일반 속도
	UPROPERTY(EditAnywhere, Category = "Sprinting")
	float NormalSpeed = 500.f;
	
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
	// 속도와 가속도를 함께 확인한 실제 이동 여부
	bool IsMoving() const;

protected:
	// Axis2D 입력을 카메라 기준 이동 방향으로 변환
	void Move(const FInputActionValue& Values);

	// Axis2D 입력을 Controller의 Yaw/Pitch에 반영
	void Look(const FInputActionValue& Values);

	// 스태미나와 이동 여부 확인 후 질주 적용
	void Sprinting();

	// 일반 이동 속도로 복원
	void StopSprint();
};
