#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SLPotionInventoryComponent.generated.h"


class ASLPotion;

// 현재 포션 수량을 HUD 등 구독자에게 전달할 델리게이트
DECLARE_MULTICAST_DELEGATE_OneParam(FDelegateOnUpdatePotionAmount, int32);

// 포션 수량·회복량과 음용 연출용 액터 관리
UCLASS( ClassGroup=(Custom), meta=(BlueprintSpawnableComponent) )
class SOULLIKEGAME_API USLPotionInventoryComponent : public UActorComponent
{
	GENERATED_BODY()
	
public:
	FDelegateOnUpdatePotionAmount OnUpdatePotionAmount;

protected:
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 PotionQuantity = 10;

	// 포션 하나를 소비할 때 적용할 체력 회복량
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float PotionHealAmount = 50;

	// 소유 캐릭터의 메시에서 포션을 부착할 소켓
	UPROPERTY(EditAnywhere)
	FName PotionSocketName;

	UPROPERTY(EditAnywhere)
	TSubclassOf<ASLPotion> PotionClass;

	// 연출 종료·피격 시 제거할 포션 액터 참조
	UPROPERTY()
	ASLPotion* PotionActor;

public:
	USLPotionInventoryComponent();

public:
	// 애니메이션 재생과 별개로 포션 수량 차감 및 체력 회복 적용
	void DrinkPotion();

	// 음용 연출용 액터의 생성·소켓 부착과 제거
	void SpawnPotion();

	void DespawnPotion();

	// 외부에서 설정한 포션 수량 반영 및 변경 알림
	void SetPotionQuantity(int32 InQuantity);
	FORCEINLINE int GetPotionQuantity() const { return PotionQuantity; }
	
	// HUD 초기 표시와 수량 변경에 사용할 현재 보유량 알림
	void BroadcastPotionUpdate() const;
};
