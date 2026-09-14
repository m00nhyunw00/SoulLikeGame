#include "Modules/ModuleManager.h"
#include "Features/IModularFeatures.h"
#include "MetaHumanDefaultPipelineBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/LODSyncComponent.h"
#include "Engine/Blueprint.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/SCS_Node.h"
#include "Engine/SimpleConstructionScript.h"
#include "Kismet2/BlueprintEditorUtils.h"

DEFINE_LOG_CATEGORY_STATIC(LogSoulLikeWardrobe, Log, All);

class FMetaHumanWardrobeEditorModule final : public IModuleInterface, public IMetaHumanCharacterPipelineExtender
{
public:
    void StartupModule() override
    {
        IModularFeatures::Get().RegisterModularFeature(FeatureName, this);
    }

    void ShutdownModule() override
    {
        IModularFeatures::Get().UnregisterModularFeature(FeatureName, this);
    }

    void ModifyBlueprint(TNotNull<UBlueprint*> InBlueprint) override
    {
        UBlueprint* Blueprint = InBlueprint;
        if (!Blueprint->SimpleConstructionScript)
        {
            return;
        }

        TMap<FName, FName> Renamed;
        TArray<FName> ClothingNames;
        // Match our fitted meshes explicitly, leaving other characters and clothing alone.
        for (USCS_Node* Node : Blueprint->SimpleConstructionScript->GetAllNodes())
        {
            const auto* Component = Cast<USkeletalMeshComponent>(Node->ComponentTemplate);
            if (!Component || !Component->GetSkeletalMeshAsset())
            {
                continue;
            }
            const FString MeshName = Component->GetSkeletalMeshAsset()->GetName();
            for (const FName Role : {FName("Torso"), FName("Legs"), FName("Feet")})
            {
                if (MeshName != TEXT("SK_Nasim_Peasant_") + Role.ToString())
                {
                    continue;
                }
                const FName PreviousName = Node->GetVariableName();
                if (PreviousName != Role)
                {
                    if (Blueprint->SimpleConstructionScript->FindSCSNode(Role))
                    {
                        UE_LOG(LogSoulLikeWardrobe, Warning, TEXT("Cannot rename %s: %s already exists in %s"), *PreviousName.ToString(), *Role.ToString(), *Blueprint->GetPathName());
                        continue;
                    }
                    FBlueprintEditorUtils::RenameComponentMemberVariable(Blueprint, Node, Role);
                    Renamed.Add(PreviousName, Role);
                }
                ClothingNames.AddUnique(Role);
            }
        }
        if (ClothingNames.IsEmpty())
        {
            return;
        }

        TSet<FName> ComponentNames;
        for (USCS_Node* Node : Blueprint->SimpleConstructionScript->GetAllNodes())
        {
            ComponentNames.Add(Node->GetVariableName());
        }
        for (USCS_Node* Node : Blueprint->SimpleConstructionScript->GetAllNodes())
        {
            auto* LODSync = Cast<ULODSyncComponent>(Node->ComponentTemplate);
            if (!LODSync)
            {
                continue;
            }
            LODSync->Modify();
            for (FComponentSync& Entry : LODSync->ComponentsToSync)
            {
                if (const FName* NewName = Renamed.Find(Entry.Name))
                {
                    Entry.Name = *NewName;
                }
            }
            LODSync->ComponentsToSync.RemoveAll([&](const FComponentSync& Entry) { return !ComponentNames.Contains(Entry.Name); });
            for (const auto& Pair : Renamed)
            {
                LODSync->CustomLODMapping.Remove(Pair.Key);
            }
            for (const FName Role : ClothingNames)
            {
                LODSync->ComponentsToSync.RemoveAll([&](const FComponentSync& Entry) { return Entry.Name == Role; });
                LODSync->ComponentsToSync.Emplace(Role, ESyncOption::Passive);
                FLODMappingData Mapping;
                const int32 Count = FMath::Max(1, LODSync->NumLODs);
                for (int32 Index = 0; Index < Count; ++Index)
                {
                    Mapping.Mapping.Add(FMath::Min(3, Index * 4 / Count));
                }
                LODSync->CustomLODMapping.Add(Role, Mapping);
            }
        }
        Blueprint->MarkPackageDirty();
        UE_LOG(LogSoulLikeWardrobe, Display, TEXT("Updated clothing names and LOD synchronization in %s"), *Blueprint->GetPathName());
    }
};

IMPLEMENT_MODULE(FMetaHumanWardrobeEditorModule, MetaHumanWardrobeEditor)
