#include "SLCharacter.h"
#include "Character/SLCharacter.h"

#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Blueprint/UserWidget.h"
#include "Camera/CameraComponent.h"
#include "Components/SLAttributeComponent.h"
#include "Components/SLStateComponent.h"
#include "Components/SLCombatComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/InputSettings.h"
#include "GameFramework/SpringArmComponent.h"
#include "UI/SLPlayerHUDWidget.h"
#include "SLGameplayTags.h"
#include "Equipments/SLWeapon.h"
#include "Interfaces/SLInteract.h"
#include "Kismet/KismetSystemLibrary.h"

ASLCharacter::ASLCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	// 컨트롤러 회전과 캐릭터 이동 회전 분리
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	// 이동 방향 회전 및 기본 보행 설정
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0.0f, 500.0f, 0.0f);
	GetCharacterMovement()->MaxWalkSpeed = 500.0f;
	GetCharacterMovement()->BrakingDecelerationWalking = 2000.f;

	// 컨트롤러 회전을 추종하는 3인칭 카메라 암 구성
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 400.0f;
	CameraBoom->SetRelativeRotation(FRotator(-30.f, 0.f, 0.f));
	CameraBoom->bUsePawnControlRotation = true;

	// 스프링 암 끝에 카메라 부착, 회전 처리는 CameraBoom에 위임
	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom);
	FollowCamera->bUsePawnControlRotation = false;

	// 스태미나 관리 컴포넌트 생성
	AttributeComponent = CreateDefaultSubobject<USLAttributeComponent>(TEXT("Attribute"));

	// 상태와 이동 입력 관리 컴포넌트 생성
	StateComponent = CreateDefaultSubobject<USLStateComponent>(TEXT("State"));
	
	// 주 무기를 관리할 전투 컴포넌트 생성
	CombatComponent = CreateDefaultSubobject<USLCombatComponent>(TEXT("Combat"));
}

void ASLCharacter::BeginPlay()
{
	Super::BeginPlay();

	// 지정된 HUD 클래스로 위젯 인스턴스 생성
	if (PlayerHUDWidgetClass)
	{
		PlayerHUDWidget = CreateWidget<USLPlayerHUDWidget>(GetWorld(), PlayerHUDWidgetClass);
		if (PlayerHUDWidget)
		{
			// 생성된 HUD를 플레이어 화면에 표시
			PlayerHUDWidget->AddToViewport();
		}
	}
}

void ASLCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	// 스태미나와 현재 이동 속도 확인용 화면 디버그 출력
	// 서로 다른 Key(0, 2)로 두 메시지를 동시에 유지
	// GEngine->AddOnScreenDebugMessage(0, 1.5f, FColor::Cyan, FString::Printf(TEXT("Stamina : %f"), AttributeComponent->GetBaseStamina()));
	// GEngine->AddOnScreenDebugMessage(2, 1.5f, FColor::Cyan, FString::Printf(TEXT("MaxWalkSpeed : %f"), GetCharacterMovement()->MaxWalkSpeed));
}

void ASLCharacter::NotifyControllerChanged()
{
	Super::NotifyControllerChanged();
	// 로컬 플레이어만 Enhanced Input 매핑 적용
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
		{
			// 우선순위 0으로 기본 매핑 추가
			Subsystem->AddMappingContext(DefaultMappingContext, 0);
		}
	}
}

void ASLCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		// Triggered 동안 각 처리 함수 반복 호출
		EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ThisClass::Move);
		EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &ThisClass::Look);

		// Hold 트리거 성립 시 질주, 입력 해제 시 질주 종료
		EnhancedInputComponent->BindAction(SprintRollingAction, ETriggerEvent::Triggered, this, &ThisClass::Sprinting);
		EnhancedInputComponent->BindAction(SprintRollingAction, ETriggerEvent::Completed, this, &ThisClass::StopSprint);

		// Hold 성립 전 입력이 끝나면 짧은 입력으로 판단해 구르기
		EnhancedInputComponent->BindAction(SprintRollingAction, ETriggerEvent::Canceled, this, &ThisClass::Rolling);
		
		// 입력 시작 시 상호작용 대상 탐색
		EnhancedInputComponent->BindAction(InteractAction, ETriggerEvent::Started, this, &ThisClass::Interact);
	
		// 입력 시작 시 무기 장착·해제 동작 요청
		EnhancedInputComponent->BindAction(ToggleCombatAction, ETriggerEvent::Started, this, &ThisClass::ToggleCombat);
	}
}

bool ASLCharacter::IsMoving() const
{
	if (UCharacterMovementComponent* MovementComp = GetCharacterMovement())
	{
		// 애니메이션과 동일한 최소 속도 기준 및 가속 입력 확인
		return MovementComp->Velocity.Size2D() > 3.f && MovementComp->GetCurrentAcceleration() != FVector::Zero();
	}
	return false;
}

bool ASLCharacter::CanToggleCombat() const
{
	check(StateComponent)
	
	// 공격·구르기·일반 행동 진행 중에는 장착·해제 시작 차단
	FGameplayTagContainer CheckTags;
	CheckTags.AddTag(SLGameplayTags::Character_State_Attacking);
	CheckTags.AddTag(SLGameplayTags::Character_State_Rolling);
	CheckTags.AddTag(SLGameplayTags::Character_State_GeneralAction);
	
	return StateComponent->IsCurrentStateEqualToAny(CheckTags) == false;
}

void ASLCharacter::Move(const FInputActionValue& Values)
{
	check(StateComponent);

	// 구르기 등 이동이 잠긴 상태에서는 입력 무시
	if (StateComponent->MovementInputEnabled() == false)
	{
		return;
	}

	FVector2D MovementVector = Values.Get<FVector2D>();

	if (Controller != nullptr)
	{
		const FRotator Rotation = Controller->GetControlRotation();
		// 상하 시선(Pitch)을 제외한 카메라 수평 방향
		const FRotator YawRotator(0, Rotation.Yaw, 0);

		// 회전 행렬의 X축: 전방, Y축: 오른쪽
		const FVector ForwardVector = FRotationMatrix(YawRotator).GetUnitAxis(EAxis::X);
		const FVector RightVector = FRotationMatrix(YawRotator).GetUnitAxis(EAxis::Y);

		AddMovementInput(ForwardVector, MovementVector.Y);
		AddMovementInput(RightVector, MovementVector.X);
	}
}

void ASLCharacter::Look(const FInputActionValue& Values)
{
	FVector2D LookDirection = Values.Get<FVector2D>();

	if (Controller != nullptr)
	{
		// CameraBoom이 참조하는 ControlRotation 변경
		AddControllerYawInput(LookDirection.X);
		AddControllerPitchInput(LookDirection.Y);
	}
}

void ASLCharacter::Sprinting()
{
	// 스태미나 보유 및 이동 중인 경우에만 질주 허용
	if (AttributeComponent->CheckHasEnoughStamina(5.f) && IsMoving())
	{
		// 질주 중 스태미나 회복 중단
		AttributeComponent->ToggleStaminaRegeneration(false);

		GetCharacterMovement()->MaxWalkSpeed = SprintSpeed;

		// Triggered 호출마다 스태미나 차감
		AttributeComponent->DecreaseStamina(0.1f);
	}
	else
	{
		StopSprint();
	}
}

void ASLCharacter::StopSprint()
{
	GetCharacterMovement()->MaxWalkSpeed = NormalSpeed;

	// 질주 종료 후 지연 회복 요청
	AttributeComponent->ToggleStaminaRegeneration(true);
}

void ASLCharacter::Rolling()
{
	// 구르기에 필요한 컴포넌트가 항상 존재하는지 검증
	check(AttributeComponent);
	check(StateComponent);

	// 필요한 스태미나를 보유한 경우에만 구르기 시작
	if (AttributeComponent->CheckHasEnoughStamina(15.f))
	{
		// 구르기 처리 중 스태미나 회복 중단
		AttributeComponent->ToggleStaminaRegeneration(false);

		// 몽타주가 끝날 때까지 일반 이동 입력 차단
		StateComponent->ToggleMovementInput(false);

		// 구르기 비용 차감
		AttributeComponent->DecreaseStamina(15.f);

		// 구르기 애니메이션 재생
		PlayAnimMontage(RollingMontage);

		// 다른 시스템에서 확인할 수 있도록 구르기 상태 기록
		StateComponent->SetState(SLGameplayTags::Character_State_Rolling);

		// 구르기 처리 후 지연된 스태미나 회복 요청
		AttributeComponent->ToggleStaminaRegeneration(true);
	}
}

void ASLCharacter::Interact()
{
	FHitResult OutHit;
	// 시작점과 끝점을 같게 지정해 캐릭터 주변 구형 영역 검사
	const FVector Start = GetActorLocation();
	const FVector End = Start;
	constexpr float Radius = 100.f;
	
	TArray<TEnumAsByte<EObjectTypeQuery>> ObjectTypes;
	// 상호작용 전용 오브젝트 타입만 검출 대상으로 지정
	ObjectTypes.Add(UEngineTypes::ConvertToObjectType(COLLISION_OBJECT_INTERACTION));
	
	TArray<AActor*> ActorsToIgnore;
	
	// 자신을 제외한 단일 히트 검사 및 디버그 표시
	bool bHit = UKismetSystemLibrary::SphereTraceSingleForObjects(
	this,
	Start,
	End,
	Radius,
	ObjectTypes,
	false,
	ActorsToIgnore,
	EDrawDebugTrace::ForDuration,
	OutHit,
	true
	);
	
	// 검출된 액터에서 상호작용 인터페이스 조회
	if (bHit)
	{
		if (AActor* HitActor = OutHit.GetActor())
		{
			if (ISLInteract* Interaction = Cast<ISLInteract>(HitActor))
			{
				// 요청자로 자신을 전달하고 대상의 상호작용 구현 호출
				Interaction->Interact(this);
			}
		}
	}
}

void ASLCharacter::ToggleCombat()
{
	check(CombatComponent);
	check(StateComponent);
	
	if (CombatComponent)
	{
		if (const ASLWeapon* Weapon = CombatComponent->GetMainWeapon())
		{
			if (CanToggleCombat())
			{
				// 전환 동작 중 재입력을 막기 위한 일반 행동 상태 설정
				StateComponent->SetState(SLGameplayTags::Character_State_GeneralAction);
				
				// 현재 전투 모드에 따라 해제 또는 장착 몽타주 선택
				if (CombatComponent->IsCombatEnabled())
				{
					PlayAnimMontage(Weapon->GetMontageForTag(SLGameplayTags::Character_Action_Unequip));
				}
				else
				{
					PlayAnimMontage(Weapon->GetMontageForTag(SLGameplayTags::Character_Action_Equip));

				}
			}
		}
	}
}
