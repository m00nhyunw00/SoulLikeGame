// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

// SoulLikeGame 모듈의 컴파일 방식과 의존성을 설정하는 UBT 빌드 규칙
public class SoulLikeGame : ModuleRules
{
	public SoulLikeGame(ReadOnlyTargetRules Target) : base(Target)
	{
		// 명시적 또는 공유 PCH 사용으로 컴파일 비용 감소
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		// 모듈 루트 기준의 헤더 include 경로 허용
		PublicIncludePaths.AddRange(new string[] { "SoulLikeGame" });

		// 이 모듈을 참조하는 다른 모듈에도 전파할 공개 의존성
		PublicDependencyModuleNames.AddRange(new string[]
			{
				"Core",				// 언리얼 기본 타입과 기능
				"CoreUObject",		// UObject와 리플렉션 시스템
				"Engine",			// Actor 등 핵심 게임 프레임워크
				"InputCore",		// 기본 입력 타입
				"EnhancedInput",	// 향상된 입력 시스템
				"GameplayTags",		// 게임플레이 태그 시스템
				"AnimGraphRuntime",	// CalculateDirection 등 런타임 애니메이션 유틸리티
				"NavigationSystem",	// 내비게이션 기반 경로 탐색과 이동 지점 조회
				"Niagara",			// Niagara 이펙트 제어
				"UMG"				// HUD 및 플레이 방법 위젯
			});

		// 이 모듈의 내부 구현에서만 사용할 비공개 의존성
		PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });

		// Slate UI 사용 시 활성화
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });

		// 온라인 기능 사용 시 활성화
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// Steam 사용 시 .uproject의 OnlineSubsystemSteam 플러그인 활성화 필요
	}
}
