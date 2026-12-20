using UnrealBuildTool;
using System.Collections.Generic;

public class UrbanTycoonUE5EditorTarget : TargetRules
{
    public UrbanTycoonUE5EditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_5;
        ExtraModuleNames.Add("UrbanTycoonUE5");
    }
}