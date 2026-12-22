#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "GardenHUD.generated.h"

class ADawnFighter;
class UTextBlock;
class UProgressBar;

UCLASS()
class THREEKINGDOMNEWDAWN_API UGardenHUD : public UUserWidget
{
    GENERATED_BODY()

public:
    void Refresh(const ADawnFighter& Fighter);

protected:
    virtual TSharedRef<SWidget> RebuildWidget() override;

private:
    UPROPERTY() TArray<TObjectPtr<UTextBlock>> Members;
    UPROPERTY() TArray<TObjectPtr<UProgressBar>> Health;
    UPROPERTY() TArray<TObjectPtr<class UImage>> Faces;
    UPROPERTY() TObjectPtr<UTextBlock> Oath;
    UPROPERTY() TObjectPtr<UTextBlock> Enemy;
    UPROPERTY() TObjectPtr<UTextBlock> Bonds;
    UPROPERTY() TObjectPtr<UTextBlock> Quest;
    UPROPERTY() TObjectPtr<UProgressBar> EnemyHP;
    UPROPERTY() TObjectPtr<UProgressBar> Guard;
};
