#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "GameFramework/Character.h"
#include "Battle.h"
#include "DawnFighter.generated.h"

class UAnimSequence;
class USkeletalMesh;
class UStaticMeshComponent;
class UInputMappingContext;
class USpringArmComponent;
class UTexture2D;
struct FInputActionValue;

USTRUCT(BlueprintType)
struct FDawnHeroRow : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere) float MaxHp = 0;
    UPROPERTY(EditAnywhere) float Cooldown = 0;
    UPROPERTY(EditAnywhere) float Damage = 0;
    UPROPERTY(EditAnywhere) float Stagger = 0;
    UPROPERTY(EditAnywhere) float Range = 0;
    UPROPERTY(EditAnywhere) float SecondaryCooldown = 0;
    UPROPERTY(EditAnywhere) float SpecialDamage = 0;
    UPROPERTY(EditAnywhere) float UltimateDamage = 0;
};

USTRUCT(BlueprintType)
struct FDawnLook
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere) TObjectPtr<USkeletalMesh> Body;
    UPROPERTY(EditAnywhere) TObjectPtr<UAnimSequence> Idle;
    UPROPERTY(EditAnywhere) TObjectPtr<UAnimSequence> Run;
    UPROPERTY(EditAnywhere) TObjectPtr<UAnimSequence> Attack;
    UPROPERTY(EditAnywhere) TObjectPtr<UTexture2D> Portrait;
    UPROPERTY(EditAnywhere) FTransform MeshOffset = FTransform(FRotator(0, -90, 0), FVector(0, 0, -80));
};

UCLASS()
class THREEKINGDOMNEWDAWN_API ADawnFighter : public ACharacter
{
    GENERATED_BODY()

public:
    ADawnFighter();
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

    Dawn::Battle Combat;
    bool bTeamOpen = false;
    bool bBagOpen = false;
    bool bInnOpen = false;
    bool bMapOpen = false;
    FString InnResult;
    int32 BagIndex = 0;
    bool bSaveError = false;
    const FDawnLook* Look(Dawn::Hero Id) const;

private:
    UPROPERTY(EditDefaultsOnly, Category="Garden") TMap<FName, FDawnLook> Looks;
    UPROPERTY() TObjectPtr<UInputMappingContext> Mapping;
    UPROPERTY() TObjectPtr<USpringArmComponent> Arm;
    UPROPERTY() TObjectPtr<class UGardenHUD> Display;
    UPROPERTY() TArray<TObjectPtr<AActor>> Targets;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Doubles;

    FVector2D Movement = FVector2D::ZeroVector;
    int32 LastHero = -1;
    Dawn::Action LastAction = Dawn::Action::Idle;
    bool bWasMoving = false;
    void SetMove(const FInputActionValue& Value, int32 Axis, float Sign);
    void Turn(const FInputActionValue& Value, bool bYaw);
    void Button(const FInputActionValue& Value, int32 ButtonId);
    FVector MoveDirection() const;
    Dawn::SaveWords LastSave{};
    void WriteProgress();
    void Recruit(int32 Count, bool bPractice);
    void BuildCast();
    void UpdateArt();
};
