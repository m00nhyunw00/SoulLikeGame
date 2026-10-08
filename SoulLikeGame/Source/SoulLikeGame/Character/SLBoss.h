#pragma once

#include "CoreMinimal.h"
#include "Character/SLEnemy.h"
#include "SLBoss.generated.h"

class USLBossHealthBarWidget;
/**
 * 기본 적의 전투 동작을 상속하고 화면 고정형 체력바를 사용하는 보스 캐릭터
 */
UCLASS()
class SOULLIKEGAME_API ASLBoss : public ASLEnemy
{
	GENERATED_BODY()

protected:
	// 화면에 생성할 보스 전용 체력바 위젯 클래스
	UPROPERTY(EditAnywhere)
	TSubclassOf<UUserWidget> BossHealthBarWidgetClass;

	// 타깃 감지와 사망 시 표시 여부를 제어할 위젯 인스턴스
	UPROPERTY()
	USLBossHealthBarWidget* BossHealthBarWidget;

public:
	virtual void SeeTarget(AActor* InTargetActor) override;

protected:
	virtual void BeginPlay() override;
	virtual void OnDeath() override;
};
