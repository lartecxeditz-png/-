#include "CityGameMode.h"
#include "CityCameraPawn.h"
#include "GameFramework/PlayerController.h"

ACityGameMode::ACityGameMode()
{
    DefaultPawnClass = ACityCameraPawn::StaticClass();
    PlayerControllerClass = APlayerController::StaticClass();
}