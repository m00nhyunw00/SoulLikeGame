#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Kismet/KismetSystemLibrary.h"
#include "SLWeaponCollisionComponent.generated.h"

// 타격 지점과 대상 정보를 전달하는 네이티브 델리게이트
DECLARE_MULTICAST_DELEGATE_OneParam(FOnHitActor, const FHitResult&);

/** 무기 소켓 사이의 트레이스와 구간 내 중복 타격 방지 담당 */
UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent), meta=(DisplayName = "Weapon Collision"))
class SOULLIKEGAME_API USLWeaponCollisionComponent : public UActorComponent
{
	GENERATED_BODY()

public:	
	USLWeaponCollisionComponent();
	
public :
	// 새 대상 타격 알림; 실제 데미지 처리는 구독자에서 수행
	FOnHitActor OnHitActor;
	
protected:
	// 시작 소켓
	UPROPERTY(EditAnywhere)
	FName TraceStartSocketName;
	
	// 끝 소켓
	UPROPERTY(EditAnywhere)
	FName TraceEndSocketName;
	
protected:
	// Sphere 크기 (반지름)
	UPROPERTY(EditAnywhere)
	float TraceRadius = 20.f;
	
	// Trace 대상 ObjectType
	UPROPERTY(EditAnywhere)
	TArray<TEnumAsByte<EObjectTypeQuery>> TraceObjectTypes;
	
	// 충돌 처리 제외 Actors
	// 무기 자체, 캐릭터 등
	UPROPERTY(EditAnywhere)
	TArray<AActor*> IgnoredActors;
	
	// 디버그 드로우 타입
	UPROPERTY(EditAnywhere)
	TEnumAsByte<EDrawDebugTrace::Type> DrawDebugType = EDrawDebugTrace::ForDuration;
	
protected:
	// 무기의 MeshComponent
	// StaticMesh, SkeletalMesh 등
	UPROPERTY()
	UPrimitiveComponent* WeaponMesh;
	
	// 현재 활성 구간에서 이미 타격한 대상
	UPROPERTY()
	TArray<AActor*> AlreadyHitActors;
	
	// 물리 충돌 설정과 별개인 트레이스 실행 여부
	bool bIsCollisionEnabled = false;

protected:
	virtual void BeginPlay() override;

public:	
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

public:
	// 타격 기록 초기화 후 새 판정 구간 시작
	void TurnOnCollision();
	
	// 이후 프레임의 트레이스 중단
	void TurnOffCollision();
	
	// 소켓 위치를 조회할 무기 메시 지정
	void SetWeaponMesh(UPrimitiveComponent* MeshComponent);
	
	// 트레이스 제외 대상 추가 및 제거
	void AddIgnoredActor(AActor* Actor);
	
	void RemoveIgnoredActor(AActor* Actor);
	
protected:
	// 현재 활성 구간에서 아직 타격하지 않은 대상인지 확인
	bool CanHitActor(AActor* Actor) const;
	
	// 소켓 사이를 검사하고 새 타격 결과 전달
	void CollisionTrace();
};
