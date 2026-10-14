#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Interfaces/SLInteract.h"
#include "SLPickupItem.generated.h"

class UStaticMeshComponent;

/** 상호작용 인터페이스를 구현하는 월드 배치용 아이템 */
UCLASS()
class SOULLIKEGAME_API ASLPickupItem : public AActor, public ISLInteract
{
	GENERATED_BODY()
	
public:	
	ASLPickupItem();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void Tick(float DeltaTime) override;
	
	// 아이템 클래스의 기본 메시를 픽업 외형에 반영
	virtual void OnConstruction(const FTransform& Transform) override;
	
	// 아이템 종류에 따른 획득 처리 및 픽업 액터 제거
	virtual void Interact(AActor* Interactor) override;
	
public:
	// 지연 스폰 완료 전 아이템 클래스 지정
	FORCEINLINE void SetItemClass(TSubclassOf<AActor> NewItemClass) { ItemClass = NewItemClass; }

protected:
	// 아이템의 외형과 루트 역할을 담당하는 메시
	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Item")
	UStaticMeshComponent* Mesh;
	
	// 픽업 외형과 획득 동작의 기준이 되는 장비 또는 포션 클래스
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Item")
	TSubclassOf<AActor> ItemClass;
	
	// 물리 동작 활성화 여부
	UPROPERTY(EditAnywhere, Category = "Item")
	bool bSimulatePickupPhysics = true;

private:
	// 획득 처리 중 중복 상호작용 방지
	UPROPERTY(Transient)
	bool bCollected = false;
};


