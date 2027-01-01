#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "CourtAssetLibrary.generated.h"

UCLASS()
class SECONDCOURT_API UCourtAssetLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Second Court|Import")
    static int32 ImportCourtGeometry(const FString& Manifest, const FString& Binary, bool Rebuild);

    UFUNCTION(BlueprintCallable, Category="Second Court|Import")
    static bool ConfigureCourtParticles(UNiagaraSystem* System);
};
