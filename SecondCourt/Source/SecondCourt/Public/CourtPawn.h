#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "HouseCore.h"
#include "CourtPawn.generated.h"

class UCameraComponent;
class USpotLightComponent;
class ULightComponent;
class UDecalComponent;
class UAudioComponent;
class UProceduralMeshComponent;
class UPointLightComponent;
class UStaticMeshComponent;
class UTexture2D;
class UMaterialInstanceDynamic;
class UNiagaraComponent;
class USoundBase;

UCLASS()
class SECONDCOURT_API ACourtGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACourtGameMode();
    virtual void HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer) override;
};

UCLASS(Blueprintable)
class SECONDCOURT_API ACourtHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

UCLASS(Blueprintable)
class SECONDCOURT_API ACourtPawn : public APawn
{
    GENERATED_BODY()
    friend class ACourtHUD;
public:
    ACourtPawn();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Court|View")
    TObjectPtr<UCameraComponent> View;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Court|View")
    TObjectPtr<USpotLightComponent> Torch;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Court|View", meta=(ClampMin="0",ClampMax="1.4"))
    float Sway=1.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Court|View", meta=(ClampMin="0.1",ClampMax="3"))
    float LookSpeed=1.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Court|View")
    bool Flicker=true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Court|Sound")
    bool SoundCaptions=true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Court|View", meta=(ClampMin="-3",ClampMax="3"))
    float ExposureOffset=0.0f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Court|View")
    bool StartLit=false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Court|View")
    bool StartTorch=false;
    bool LastFish=false,LastHalfYear=false;
    int32 BeamIndex=1;
    float FocusTilt=0.f;
    float BeamTwist=0.f;
    UFUNCTION(BlueprintPure,Category="Court|Story")
    int32 GetStorey() const { return int32(Law.S.N.FloorNo); }
    UFUNCTION(BlueprintPure,Category="Court|View")
    bool IsTorchOn() const { return Flash; }
    UFUNCTION(BlueprintImplementableEvent,Category="Court|Story")
    void StoreyChanged(int32 Number, const FString& Chapter);
    UFUNCTION(BlueprintImplementableEvent,Category="Court|View")
    void CircuitChanged(int32 Storey,int32 Room,bool bOn);
    UFUNCTION(BlueprintImplementableEvent,Category="Court|Story",meta=(DisplayName="Court Signal"))
    void CourtSignal(int32 Mask);
    UFUNCTION(BlueprintImplementableEvent,Category="Court|Story")
    void EvidenceChanged(int32 BitMask);
    UFUNCTION(BlueprintImplementableEvent,Category="Court|Story")
    void Filed(int32 Ending);
    UFUNCTION(BlueprintPure,Category="Court|Story")
    int32 GetEvidenceMask() const { return int32(Law.S.Facts); }
    UFUNCTION(BlueprintPure,Category="Court|Story")
    bool CanFile(int32 Number) const { return Law.Eligible(Number); }

private:
    enum class EPanel : uint8 { Cover, Walk, Paper, Log, Filing, Confirm, Visit, Lock, Pause, Resolving, Ending, Failure };
    enum class EAct : uint8 { Empty, Handle, Knock, Look, Light, Inspect, Tape, Deck, Wheels, Cylinder, Pull, Water, Hatch, Pipe, File, Sit, Talk, Card, Screen, Bed, Bowls, Suitcase, Station };
    struct FHit
    {
        EAct Act=EAct::Empty;
        int32 Id=0;
        float Range=100;
        FString Hint;
    };
    struct FPivot
    {
        FVector Axis=FVector::ZeroVector;
        FVector BaseOffset=FVector::ZeroVector;
    };
    struct FTimed
    {
        float At=0,Volume=1,Pitch=1;
        FName Name;
        FVector Pos=FVector::ZeroVector;
        float Offset=0;
    };
    SecondCourt::FHouse Law;
    SecondCourt::FHouseState SavePoint{};
    EPanel Panel=EPanel::Cover;
    FHit Focus;
    UPROPERTY(Transient) TMap<FName,TObjectPtr<UStaticMeshComponent>> Models;
    UPROPERTY(Transient) TMap<FName,TObjectPtr<USoundBase>> Clips;
    UPROPERTY(Transient) TMap<FName,TObjectPtr<UAudioComponent>> Loops;
    UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> Playing;
    UPROPERTY(Transient) TObjectPtr<UAudioComponent> Speech;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Peep;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Frost;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> Sheet;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> HandTape;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> TapeLabel;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> HomeLight;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> HallLight;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> SlotLight;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> TVLight;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> WaterJet;
    UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> Vapor;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> AirBits;
    TArray<FVector> AirStart;
    TArray<FTimed> Schedule;
    TMap<FName,FPivot> Anchors;
    TArray<int32> Rows;
    FString Toast,Caption,Noise,Failure;
    FName Voice;
    float VoiceTime=0,VoiceEnd=0,Now=0,Accum=0,StepsAt=0,NextDrop=6,NextSaveAt=10;
    float Yaw=-9.6f,Pitch=-9.8f,TargetYaw=-9.6f,TargetPitch=-9.8f;
    float Head=153.6f,WalkWeight=0,GazeX=0,GazeY=0,Spin=0,GripSign=1;
    float MessageUntil=0,NoiseUntil=0,NextBeat=0,BeatHighlight=0,HoldShake=-10;
    float InspectYaw=0,InspectPitch=0,PaperZoom=1,FlipTo=0,FlashUntil=0;
    float CutTime=0,LastName=0,SoundCooldown=0,Clock=0;
    float SavedPitch=0,SavedYaw=0,SavedVoiceTime=0;
    FName SavedVoice;
    int32 Seen=0,Which=0,Visitor=0,CardID=0,PageID=0,Index=0,Beat=0,Foot=0,Option=0,LastFacts=-1,SpotTone=-1;
    bool Crouch=false,Flash=false,Bulb=false,Eye=false,Focused=false,InPaperLog=false,ReadBack=false;
    bool HasSave=false,ShowControls=true,WasOpen=false,DialReady=false,AudioPaused=false,DoorImpact=false;
    bool SaveLight=false,SaveTorch=false,SaveCrouch=false;
    UPROPERTY(Transient) TArray<TObjectPtr<ULightComponent>> SashLights;
    UPROPERTY(Transient) TArray<TObjectPtr<ULightComponent>> BranchLights;
    UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> LampSkins;
    UPROPERTY(Transient) TArray<TObjectPtr<UDecalComponent>> Smears;
    UPROPERTY(Transient) TArray<TObjectPtr<ULightComponent>> SoftLights;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> InspectionLight;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> SweepLight;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> HandlingLight;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> WindowGlow;
    TArray<float> NominalLight;
    TArray<int32> BranchRoom,BranchFloor,LampRoom,LampFloor;
    TArray<float> LampPeak,SoftPower;
    TMap<FName,int32> Storeys;
    int32 LightBits=0,SavedBits=0,LastFloor=0,LastNotice=0,LastFoot=-1,LastResult=0,LastPrivacy=0,LastChoice=0;
    float BuzzStart=-3,Stuck=0,DoorReminder=0,BeforeBeat=-1,BeforeDial=0,VoiceDelay=0;
    float RecordPosition[6]={};
    float Grid[6]={};
    bool RelayAvailable=false;
    SecondCourt::FHouseState RelaySave{};
    int32 RelayBits=0;
    float RelayPitch=0,RelayYaw=0;
    bool RelayTorch=false,RelayCrouch=false;
    FRotator LagRotation=FRotator::ZeroRotator;
    FVector LagPosition=FVector::ZeroVector;

    void LoadStage();
    void Lights();
    void Particles();
    void Animate(float Delta);
    void Pose(FName Name,const FRotator& Rot=FRotator::ZeroRotator,const FVector& Shift=FVector::ZeroVector,const FVector& Scale=FVector::OneVector);
    void Visible(FName Name,bool bShown);
    void Camera(float Delta);
    void UpdateCircuits(float Delta);
    void ToggleCircuit(int32 Index);
    void SelectFloor(int32 Floor);
    void DressFloor(float Delta);
    void HandleShift();
    void PlayStation(int32 Id);
    void NextRecording();
    void SpeakerAction(int32 MessageID,int32 ObjectID);
    void BeginTickets(bool Continue);
    void ResetStageView();
    void NewFloor();
    void BeginRelayAudio(float At);
    void SaveTickets();
    void ReadTickets();
    void Input(APlayerController* PC,float Delta);
    void Aim();
    void Use();
    void Grab(int32 Id);
    void MoveGrip(float DX,float DY);
    void ShowPaper(int32 Id,bool FromLog=false);
    void RenderPaper(float Delta);
    void LeavePaper();
    void NewRun(bool Continue);
    void ReadSave();
    void WriteSave(bool OnlySeen=false);
    void Filing(int32 Id);
    void Resolve(int32 Id);
    void Menu(EPanel What);
    void ConfirmSelection();
    void Respond(int32 Id);
    void Talk(int32 Id);
    void BeatPattern();
    void HitPipe(int32 N);
    void Signals(uint32 E);
    void Move(float Delta,APlayerController* PC);
    void Mark(int32 Fact);
    void SuspendAudio(bool Pause);
    void ResetAudio();
    void StartAudio();
    void UpdateSound(float Delta);
    void Speak(FName Name,float Offset=0);
    void Play(FName Name,FVector Pos,float Level,float PitchScale=1,float Delay=0);
    UAudioComponent* Emit(FName Name,FVector Pos,float Level,float PitchScale=1,float Offset=0,bool Persist=false);
    void Message(const FString& S,float Seconds=4);
    void Cue(const FString& S,float Seconds=2.65f);
    FString Goal() const;
    FString RowLabel(int32 Key) const;
    FString Heading() const;
    FString PageTitle() const;
};
