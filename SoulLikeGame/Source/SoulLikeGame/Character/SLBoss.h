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
	
protected:
	// 보스 전투 배경음악으로 재생할 사운드 에셋
	UPROPERTY(EditAnywhere)
	USoundWave* BossMusicAsset;
	
	// 배경음악 재생 컴포넌트
	UPROPERTY()
	UAudioComponent* BossMusic;
	
	// 반복되는 타깃 감지 알림에 의한 배경음악 중복 생성 방지
	bool bStartedBossMusic = false;

public:
	virtual void SeeTarget(AActor* InTargetActor) override;
	virtual void ResetEncounter() override;
	bool IsEncounterActive() const { return bEncounterActive; }

private:
	// 배경음악 에셋 유무와 독립적인 보스 전투 상태
	bool bEncounterActive = false;

protected:
	virtual void BeginPlay() override;
	virtual void OnDeath() override;
};
