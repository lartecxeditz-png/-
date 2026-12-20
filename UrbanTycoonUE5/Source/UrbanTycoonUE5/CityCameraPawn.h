#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "CityCameraPawn.generated.h"

class USpringArmComponent;
class UCameraComponent;

UCLASS()
class URBANTYCOONUE5_API ACityCameraPawn : public APawn
{
    GENERATED_BODY()

public:
    ACityCameraPawn();
    virtual void Tick(float DeltaSeconds) override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY(VisibleAnywhere) USceneComponent* Root;
    UPROPERTY(VisibleAnywhere) USpringArmComponent* Boom;
    UPROPERTY(VisibleAnywhere) UCameraComponent* Camera;

    void MoveForward(float Value);
    void MoveRight(float Value);
    void Zoom(float Value);
    void RotateCamera(float Value);
    void SetRotatePressed();
    void SetRotateReleased();

    bool bRotateHeld = false;
    float MoveSpeed = 2200.0f;
    float ZoomSpeed = 9000.0f;
};