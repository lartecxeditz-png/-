#include "CityCameraPawn.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/InputComponent.h"
#include "GameFramework/PlayerController.h"

ACityCameraPawn::ACityCameraPawn()
{
    PrimaryActorTick.bCanEverTick = true;
    Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    SetRootComponent(Root);

    Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
    Boom->SetupAttachment(Root);
    Boom->TargetArmLength = 4200.0f;
    Boom->SetRelativeRotation(FRotator(-58.0f, 0.0f, 0.0f));
    Boom->bDoCollisionTest = false;
    Boom->bEnableCameraLag = true;
    Boom->CameraLagSpeed = 7.0f;

    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("CityCamera"));
    Camera->SetupAttachment(Boom, USpringArmComponent::SocketName);
}

void ACityCameraPawn::BeginPlay()
{
    Super::BeginPlay();
    SetActorLocation(FVector::ZeroVector);
}

void ACityCameraPawn::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bRotateHeld)
    {
        if (APlayerController* PC = Cast<APlayerController>(GetController()))
        {
            float X = 0.0f, Y = 0.0f;
            PC->GetInputMouseDelta(X, Y);
            AddActorWorldRotation(FRotator(0.0f, X * 0.22f, 0.0f));
            Boom->AddRelativeRotation(FRotator(Y * -0.18f, 0.0f, 0.0f));
            FRotator R = Boom->GetRelativeRotation();
            R.Pitch = FMath::Clamp(R.Pitch, -78.0f, -32.0f);
            Boom->SetRelativeRotation(R);
        }
    }
}

void ACityCameraPawn::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    Input->BindAxis("MoveForward", this, &ACityCameraPawn::MoveForward);
    Input->BindAxis("MoveRight", this, &ACityCameraPawn::MoveRight);
    Input->BindAxis("Zoom", this, &ACityCameraPawn::Zoom);
    Input->BindAxis("RotateCamera", this, &ACityCameraPawn::RotateCamera);
    Input->BindAction("RotateHold", IE_Pressed, this, &ACityCameraPawn::SetRotatePressed);
    Input->BindAction("RotateHold", IE_Released, this, &ACityCameraPawn::SetRotateReleased);
}

void ACityCameraPawn::MoveForward(float Value)
{
    if (FMath::IsNearlyZero(Value)) return;
    AddActorWorldOffset(GetActorForwardVector() * Value * MoveSpeed * GetWorld()->GetDeltaSeconds(), true);
}

void ACityCameraPawn::MoveRight(float Value)
{
    if (FMath::IsNearlyZero(Value)) return;
    AddActorWorldOffset(GetActorRightVector() * Value * MoveSpeed * GetWorld()->GetDeltaSeconds(), true);
}

void ACityCameraPawn::Zoom(float Value)
{
    Boom->TargetArmLength = FMath::Clamp(Boom->TargetArmLength - Value * ZoomSpeed * GetWorld()->GetDeltaSeconds(), 1400.0f, 10000.0f);
}

void ACityCameraPawn::RotateCamera(float Value)
{
    if (!FMath::IsNearlyZero(Value)) AddActorWorldRotation(FRotator(0.0f, Value * 90.0f * GetWorld()->GetDeltaSeconds(), 0.0f));
}

void ACityCameraPawn::SetRotatePressed() { bRotateHeld = true; }
void ACityCameraPawn::SetRotateReleased() { bRotateHeld = false; }