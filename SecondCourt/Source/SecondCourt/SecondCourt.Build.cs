using UnrealBuildTool;

public class SecondCourt : ModuleRules
{
    public SecondCourt(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent", "Niagara" });
        PrivateDependencyModuleNames.AddRange(new[] { "Json", "JsonUtilities", "RenderCore", "RHI", "Slate", "SlateCore" });
        if (Target.bBuildEditor)
        {
            PrivateDependencyModuleNames.AddRange(new[] { "AssetRegistry", "UnrealEd", "MeshDescription", "StaticMeshDescription", "NiagaraEditor" });
        }
    }
}
