using UnrealBuildTool;
using System.Collections.Generic;

public class UrbanTycoonUE5Target : TargetRules
{
    public UrbanTycoonUE5Target(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_5;
        ExtraModuleNames.Add("UrbanTycoonUE5");
    }
}