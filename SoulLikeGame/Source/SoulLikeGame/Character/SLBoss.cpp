#include "Character/SLBoss.h"

#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "UI/SLBossHealthBarWidget.h"

void ASLBoss::SeeTarget(AActor* InTargetActor)
{
	// 유효한 타깃 감지 알림을 받으면 보스 체력바 표시
	if (IsValid(InTargetActor))
	{
		bEncounterActive = true;
		if (IsValid(BossHealthBarWidget)) BossHealthBarWidget->SetVisibility(ESlateVisibility::Visible);
	}
	
	// 타깃 감지 알림 시 배경음악을 최초 한 번만 생성하고 페이드인
	if (BossMusicAsset)
	{
		if (!bStartedBossMusic)
		{
			bStartedBossMusic = true;
			BossMusic = UGameplayStatics::SpawnSound2D(this, BossMusicAsset);
			BossMusic->FadeIn(1.f);
		}
	}
}

void ASLBoss::ResetEncounter()
{
	Super::ResetEncounter();
	bEncounterActive = false;
	if (IsValid(BossHealthBarWidget)) BossHealthBarWidget->SetVisibility(ESlateVisibility::Hidden);
	if (IsValid(BossMusic)) BossMusic->FadeOut(0.5f, 0.f);
	BossMusic = nullptr;
	bStartedBossMusic = false;
}

void ASLBoss::BeginPlay()
{
	Super::BeginPlay();

	// 화면 고정형 보스 체력바로 대체할 머리 위 체력바 제거
	if (HealthBarWidgetComponent)
	{
		HealthBarWidgetComponent->DestroyComponent();
	}

	if (BossHealthBarWidgetClass)
	{
		// 보스 체력바 생성
		BossHealthBarWidget = CreateWidget<USLBossHealthBarWidget>(GetWorld(), BossHealthBarWidgetClass);

		if (BossHealthBarWidget)
		{
			// 보스의 능력치 변경을 구독하고 화면에 등록
			BossHealthBarWidget->Init(AttributeComponent);
			BossHealthBarWidget->AddToViewport();
			// 타깃 감지 전까지 보스 체력바 숨김
			BossHealthBarWidget->SetVisibility(ESlateVisibility::Hidden);
		}
	}
}

void ASLBoss::OnDeath()
{
	bEncounterActive = false;
	// 기본 적의 사망 처리 후 화면의 보스 체력바 숨김
	Super::OnDeath();

	if (BossHealthBarWidget)
	{
		BossHealthBarWidget->SetVisibility(ESlateVisibility::Hidden);
	}
	
	// 보스 사망 시 배경음악의 볼륨을 서서히 낮춘 뒤 재생 종료
	if (IsValid(BossMusic))
	{
		BossMusic->FadeOut(2.f, 0);
	}
}
