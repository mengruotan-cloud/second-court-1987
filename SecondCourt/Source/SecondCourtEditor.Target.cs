using UnrealBuildTool;

public class SecondCourtEditorTarget : TargetRules
{
    public SecondCourtEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_4;
        ExtraModuleNames.Add("SecondCourt");
    }
}
