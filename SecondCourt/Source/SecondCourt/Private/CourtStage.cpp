#include "CourtPawn.h"
#include "CourtPrivate.h"
#include "Components/LocalFogVolumeComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/DecalComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/TextureLightProfile.h"
#include "Engine/Texture2D.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraComponent.h"
#include "NiagaraSystem.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/ConstructorHelpers.h"

using CourtLocal::Cm;
using CourtLocal::N;
using CourtLocal::Make;

ACourtGameMode::ACourtGameMode()
{
    DefaultPawnClass=ACourtPawn::StaticClass();
    HUDClass=ACourtHUD::StaticClass();
    const FString PawnAsset=TEXT("/Game/House/Blueprints/BP_CourtPawn");
    const FString HudAsset=TEXT("/Game/House/Blueprints/BP_CourtHUD");
    if(FPackageName::DoesPackageExist(PawnAsset))
    {
        if(UClass* C=LoadClass<APawn>(nullptr,*(PawnAsset+TEXT(".BP_CourtPawn_C"))))DefaultPawnClass=C;
    }
    if(FPackageName::DoesPackageExist(HudAsset))
    {
        if(UClass* C=LoadClass<AHUD>(nullptr,*(HudAsset+TEXT(".BP_CourtHUD_C"))))HUDClass=C;
    }
}

void ACourtGameMode::HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer)
{
    Super::HandleStartingNewPlayer_Implementation(NewPlayer);
    if(NewPlayer && !NewPlayer->GetPawn())
    {
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        if(APawn* P=GetWorld()->SpawnActor<APawn>(DefaultPawnClass,FVector::ZeroVector,FRotator::ZeroRotator,Params))
            NewPlayer->Possess(P);
    }
}

ACourtPawn::ACourtPawn()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("SurveyOrigin")));
    View=CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPerson"));
    View->SetupAttachment(GetRootComponent());
    View->bUsePawnControlRotation=false;
    View->SetFieldOfView(97.5f);
    Torch=CreateDefaultSubobject<USpotLightComponent>(TEXT("BatteryTorch"));
    Torch->SetupAttachment(GetRootComponent());
    Torch->SetVisibility(false);
    Sheet=CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("HandHeldEvidence"));
    Sheet->SetupAttachment(View);
    Sheet->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Sheet->SetCastShadow(false);
    Sheet->SetVisibility(false);
    HandTape=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("CassetteInHand"));
    HandTape->SetupAttachment(View);
    HandTape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    HandTape->SetCanEverAffectNavigation(false);
    HandTape->SetCastShadow(false);
    HandTape->SetVisibleInRayTracing(false);
    HandTape->SetVisibility(false);
}

void ACourtPawn::BeginPlay()
{
    Super::BeginPlay();
    Law.Reset(0);
    SetActorTransform(FTransform::Identity);
    SetActorEnableCollision(false);
    View->SetWorldLocation(Cm(.484,-.831,1.30));
    View->SetWorldRotation((Cm(-.96,1.173,.91)-View->GetComponentLocation()).Rotation());
    LagPosition=View->GetComponentLocation();
    if(APlayerController* PC=Cast<APlayerController>(GetController()))
    {
        PC->SetInputMode(FInputModeGameOnly());
        PC->bShowMouseCursor=false;
    }
    LoadStage();
    if(!Failure.IsEmpty()){Panel=EPanel::Failure;return;}
    Lights();
    Particles();
    ReadSave();ReadTickets();
    LightBits=StartLit?0x3FFFF:0;
    Law.S.AngleA=54.6f;
    Menu(EPanel::Cover);
    Animate(0);
}

void ACourtPawn::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Panel==EPanel::Walk && !Law.S.End && !Law.S.Posted)WriteSave();
    ResetAudio();
    Super::EndPlay(Reason);
}

void ACourtPawn::LoadStage()
{
    const FString Path=FPaths::ProjectContentDir()/TEXT("CourtSource/Court.json");
    FString Json;
    TSharedPtr<FJsonObject> Desc;
    if(!FFileHelper::LoadFileToString(Json,*Path)||
       !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json),Desc)||!Desc.IsValid()||
       Desc->GetIntegerField(TEXT("version"))!=3)
    {
        Failure=TEXT("找不到二舍资产。请运行 BuildHouse.ps1 完成导入。");return;
    }
    for(const auto& Row:Desc->GetArrayField(TEXT("objects")))
    {
        const auto& A=Row->AsObject();
        const FString Id=A->GetStringField(TEXT("name"));
        const auto V=[&A](const TCHAR* K){
            const auto& Arr=A->GetArrayField(K);
            return Cm(Arr[0]->AsNumber(),Arr[1]->AsNumber(),Arr[2]->AsNumber());
        };
        const int32 Level=Id.StartsWith(TEXT("A_"))?1:Id.StartsWith(TEXT("B_"))?2:3;
        const FVector Shift(0.,0.,(3-Level)*306.);
        const FVector Base=V(TEXT("base"))+Shift,Pivot=V(TEXT("pivot"))+Shift;
        UStaticMesh* Model=CourtLocal::Load<UStaticMesh>(TEXT("Geo"),TEXT("SM_")+Id);
        if(!Model){Failure=TEXT("未导入网格  ")+Id;return;}
        UStaticMeshComponent* Part=Make<UStaticMeshComponent>(this,Base);
        Part->SetStaticMesh(Model);
        if(Id==TEXT("Tape"))
        {
            HandTape->SetStaticMesh(Model);
            const int32 LabelSlot=HandTape->GetMaterialIndex(TEXT("CassetteB"));
            if(LabelSlot!=INDEX_NONE)TapeLabel=HandTape->CreateDynamicMaterialInstance(LabelSlot);
            if(!TapeLabel){Failure=TEXT("磁带缺少背面材质，请重新导入模型。");return;}
        }
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->ComponentTags.Add(N(Id));
        Models.Add(N(Id),Part);Storeys.Add(N(Id),Level);
        Part->SetVisibility(Level==3&&Id!=TEXT("Bead307")&&Id!=TEXT("HandTorch"));
        const bool bHand=Id==TEXT("HandTorch")||Id==TEXT("B_TrayHand");
        if(bHand){Part->SetCastShadow(false);Part->SetVisibleInRayTracing(false);}
        const bool bTube=Id==TEXT("Fixtures")||Id.EndsWith(TEXT("_Cable"));
        const bool bSocket=Id.Contains(TEXT("Bulb"));
        if(bTube||bSocket)
        {
            const int32 I=Part->GetMaterialIndex(bTube?TEXT("Tube"):TEXT("Lamp"));
            if(I!=INDEX_NONE)
            {
                if(UMaterialInstanceDynamic* Live=Part->CreateDynamicMaterialInstance(I))
                {
                    LampSkins.Add(Live);LampFloor.Add(Level);
                    LampRoom.Add(bTube?0:FMath::Clamp(FCString::Atoi(*Id.Right(1)),0,5));
                    LampPeak.Add(bTube?13.f:20.8f);
                    Live->SetScalarParameterValue(TEXT("Emission"),.02f);
                }
            }
        }
        Anchors.Add(N(Id),FPivot{Pivot,Base-Pivot});
        if(Id==TEXT("TV"))
        {
            int32 Slot=Part->GetMaterialIndex(TEXT("Snow"));
            if(Slot!=INDEX_NONE)Frost=Part->CreateDynamicMaterialInstance(Slot);
        }
    }
    for(const TCHAR* Clip:{TEXT("Air"),TEXT("Answer"),TEXT("Ballast"),TEXT("Chair"),TEXT("Cloth"),TEXT("Close"),TEXT("Drop"),
        TEXT("Foot1"),TEXT("Foot2"),TEXT("Foot3"),TEXT("Foot4"),TEXT("Foot5"),TEXT("Foot6"),TEXT("Hinge"),TEXT("Knock"),TEXT("Latch"),
        TEXT("MotherA"),TEXT("MotherB"),TEXT("MotherC"),TEXT("Needle"),TEXT("Pipe0"),TEXT("Pipe1"),TEXT("Pipe2"),TEXT("Squeal"),
        TEXT("Steam"),TEXT("Tick"),TEXT("Wall"),TEXT("Wheel"),TEXT("Lent"),TEXT("Seats"),TEXT("Wire"),TEXT("Repeat"),
        TEXT("Return"),TEXT("Blind"),TEXT("Final"),TEXT("Yard"),TEXT("Relay")})
    {
        USoundBase* Snd=CourtLocal::Load<USoundBase>(TEXT("Sound"),Clip);
        if(!Snd){Failure=FString(TEXT("未导入声音  "))+Clip;return;}
        Clips.Add(Clip,Snd);
    }
    if(UMaterialInterface* Optics=CourtLocal::Load<UMaterialInterface>(TEXT("Mat"),TEXT("PP_Peephole")))
    {
        Peep=UMaterialInstanceDynamic::Create(Optics,this);
    }
}

void ACourtPawn::Pose(FName Name,const FRotator& Rot,const FVector& Shift,const FVector& Scale)
{
    const FPivot* Pivot=Anchors.Find(Name);
    if(!Pivot)return;
    if(UStaticMeshComponent* M=Models.FindRef(Name))
    {
        const FVector Pos=Pivot->Axis+Shift+Rot.RotateVector(Pivot->BaseOffset*Scale);
        M->SetWorldTransform(FTransform(Rot,Pos,Scale));
    }
}

void ACourtPawn::Visible(FName Name,bool bShown)
{
    if(Name!=TEXT("HandTorch"))bShown=bShown&&Storeys.FindRef(Name)==int32(Law.S.N.FloorNo);
    if(UStaticMeshComponent* M=Models.FindRef(Name))if(M->IsVisible()!=bShown)M->SetVisibility(bShown);
}

void ACourtPawn::Lights()
{
    auto Point=[this](FVector P,float Lumens,float Kelvin,float Radius,FLinearColor Color,bool Shadow=true){
        auto* L=Make<UPointLightComponent>(this,P);
        L->SetIntensityUnits(ELightUnits::Lumens);
        L->SetIntensity(Lumens);
        L->SetUseTemperature(true);L->SetTemperature(Kelvin);
        L->SetLightColor(Color,false);L->SetSourceRadius(3.4f);
        L->SetAttenuationRadius(Radius);
        L->SetCastShadows(Shadow);
        return L;
    };
    const FLinearColor W(1,1,1),Glass(.93f,1,.93f);
    const auto Branch=[this](ULightComponent* Obj,int32 Circuit,float Flux,int32 Floor=0)
    {
        BranchLights.Add(Obj);BranchRoom.Add(Circuit);BranchFloor.Add(Floor);NominalLight.Add(Flux);Obj->SetIntensity(0);
    };
    const auto Soft=[this](ULightComponent* Obj,float Flux)
    {
        SoftLights.Add(Obj);SoftPower.Add(Flux);
    };
    HomeLight=Point(Cm(.474,-1.868,2.073),0,2200,425,W);
    Branch(HomeLight,4,415);
    Branch(Point(Cm(-.916,3.084,1.979),0,2200,428,W),2,370);
    Branch(Point(Cm(3.495,3.017,2.048),0,2200,405,W),3,384);
    Branch(Point(Cm(-4.53,2.717,2.207),0,4250,420,Glass),1,538);
    Branch(Point(Cm(6.916,.477,2.117),0,2370,440,W),0,245);
    Branch(Point(Cm(7.162,-1.613,1.695),0,3870,410,Glass),0,118);
    Branch(Point(Cm(3.574,-1.886,2.065),0,2270,351,W),5,338,4);
    const FLinearColor Moon(.49f,.723f,.769f);
    for(float X:{-4.29f,.18f,4.859f,7.021f})
        Soft(Point(Cm(X,.716,2.028),25,7100,348,Moon,false),25);
    for(const FVector P:{Cm(.15,-2.33,1.733),Cm(-4.73,2.732,1.992),Cm(-.04,3.272,1.877),Cm(3.395,3.128,1.81),Cm(3.521,-1.765,1.861)})
        Soft(Point(P,36,6820,356,Moon,false),36);
    Soft(Point(Cm(7.151,-1.42,1.475),33,5630,349,Moon,false),33);
    HandlingLight=Point(Cm(0,0,1),0,4210,49,W,false);
    HandlingLight->SetSourceRadius(6.5f);
    WindowGlow=Point(Cm(-.171,4.82,1.78),0,5140,524,FLinearColor(1,.911f,.722f),false);
    SweepLight=Point(Cm(5.912,.69,1.145),0,2960,325,W);
    InspectionLight=Point(Cm(.556,1.976,2.331),0,2160,356,FLinearColor(1,.663f,.451f));
    SlotLight=Point(Cm(-.32,3.155,.165),54,2190,223,W);
    SlotLight->SetSourceRadius(.53f);
    TVLight=Point(Cm(3.91,4.204,.937),31,8350,151,FLinearColor(.61f,.87f,1),false);
    HallLight=Point(Cm(.212,.724,2.438),0,4250,491,Glass);
    Branch(HallLight,0,240);
    auto Rect=[this](FVector P,FRotator Angle,float Width,float Height,float Flux,float K,FLinearColor Tint){
        auto* R=Make<URectLightComponent>(this,P);
        R->SetWorldRotation(Angle);
        R->SetSourceWidth(Width);R->SetSourceHeight(Height);
        R->SetLightColor(Tint,false);R->SetIntensityUnits(ELightUnits::Lumens);
        R->SetIntensity(Flux);R->SetAttenuationRadius(430);
        R->SetUseTemperature(true);R->SetTemperature(K);
        return R;
    };
    for(float X:{-4.288f,.213f,4.86f})Branch(Rect(Cm(X,.727,2.451),FRotator(-90,0,0),112,6.1f,0,4250,Glass),0,X==.213f?388:614);
    Branch(Rect(Cm(.264,-4.111,1.646),FRotator(-8,0,0),128,101,0,8050,FLinearColor(.64f,.91f,1)),6,88,3);
    Soft(Rect(Cm(-.42,5.135,1.641),FRotator(-8,180,0),119,100,72,7750,FLinearColor(.62f,.83f,1)),72);
    Branch(Rect(Cm(3.556,4.865,1.494),FRotator(-7,180,0),97,100,0,7900,FLinearColor(.69f,.86f,1)),6,83,3);
    for(int32 I=0;I<3;++I)
    {
        URectLightComponent* Slot=Rect(Cm(SC::FHouse::SashX(I),I==2?1.546:-.046,2.233),
            FRotator(-24,I==2?180:0,0),58.7f,8.2f,0.f,I==2?2740.f:2270.f,W);
        Slot->SetAttenuationRadius(227.f);
        SashLights.Add(Slot);
    }
    Torch->SetIntensityUnits(ELightUnits::Lumens);
    Torch->SetIntensity(226);Torch->SetInnerConeAngle(7.5f);Torch->SetOuterConeAngle(31);
    Torch->SetSourceRadius(1.76f);Torch->SetAttenuationRadius(1320);
    Torch->SetUseTemperature(true);Torch->SetTemperature(3320);Torch->SetCastShadows(true);
    if(auto* IES=CourtLocal::Load<UTextureLightProfile>(TEXT("Light"),TEXT("Flash")))Torch->SetIESTexture(IES);
    for(const FVector& P:{Cm(-4.812,2.802,1.714),Cm(1.77,.719,1.491),Cm(-2.324,.453,.853)})
    {
        auto* Fog=Make<ULocalFogVolumeComponent>(this,P);
        Fog->SetWorldScale3D(FVector(P.X>171?.37:.28));
        Fog->SetFogAlbedo(FLinearColor(.373f,.504f,.489f));
        Fog->SetHeightFogExtinction(P.X>171?.083f:.038f);
        Fog->SetFogPhaseG(.21f);
    }
    if(auto* Grime=CourtLocal::Load<UMaterialInterface>(TEXT("Mat"),TEXT("D_Waterline")))
    {
        for(int32 I=0;I<8;++I)
        {
            const bool bNorth=(I%2)==0;
            const float XX[]={-5.864f,-3.205f,-2.733f,-1.756f,1.745f,2.518f,4.573f,5.052f};
            const FVector P=Cm(XX[I],bNorth?1.487:.012,.124+.052*(I%3));
            auto* D=Make<UDecalComponent>(this,P);
            D->SetWorldRotation(FRotator(0,bNorth?0:180,0));
            D->DecalSize=FVector(4.8,24+I*1.82,13.8+I*1.09);
            D->SetDecalMaterial(Grime);
            D->SetFadeScreenSize(.005f);
            Smears.Add(D);
        }
    }
    auto& PP=View->PostProcessSettings;
    PP.bOverride_AutoExposureMinBrightness=true;PP.AutoExposureMinBrightness=1.08f;
    PP.bOverride_AutoExposureMaxBrightness=true;PP.AutoExposureMaxBrightness=3.6f;
    PP.bOverride_AutoExposureBias=true;PP.AutoExposureBias=.21f;
    PP.bOverride_VignetteIntensity=true;PP.VignetteIntensity=.218f;
    PP.bOverride_FilmGrainIntensity=true;PP.FilmGrainIntensity=.142f;
    PP.bOverride_BloomIntensity=true;PP.BloomIntensity=.168f;
    PP.bOverride_ColorSaturation=true;PP.ColorSaturation=FVector4(1,1,1,.81);
    PP.bOverride_ColorContrast=true;PP.ColorContrast=FVector4(1,1,1,1.085);
    PP.bOverride_ColorGainShadows=true;PP.ColorGainShadows=FVector4(.898,1.013,1.026,1);
    PP.bOverride_DepthOfFieldFocalDistance=true;PP.DepthOfFieldFocalDistance=167;
    PP.bOverride_DepthOfFieldFstop=true;PP.DepthOfFieldFstop=5.6f;
}

void ACourtPawn::Particles()
{
    auto Spawn=[this](const TCHAR* Key,FVector Pos,FVector Size,float Speed)->UNiagaraComponent*
    {
        const FString Path=TEXT("/Game/House/FX/")+FString(Key);
        if(!FPackageName::DoesPackageExist(Path))return nullptr;
        UNiagaraSystem* FX=CourtLocal::Load<UNiagaraSystem>(TEXT("FX"),Key);
        if(!FX)return nullptr;
        auto* C=UNiagaraFunctionLibrary::SpawnSystemAtLocation(GetWorld(),FX,Pos,FRotator::ZeroRotator,Size,false,false);
        if(C)
        {
            C->SetForceSolo(true);C->SetCustomTimeDilation(Speed);C->Activate(true);
        }
        return C;
    };
    for(float X:{-4.23f,.23f,4.81f})Spawn(TEXT("NS_Dust"),Cm(X,.74,.6),FVector(.25,.63,.52),.124f);
    Vapor=Spawn(TEXT("NS_Steam"),Cm(-4.695,3.655,.754),FVector(.107,.135,.191),.245f);
    Spawn(TEXT("NS_Coal"),Cm(-2.721,.204,.21),FVector(.055,.067,.118),.22f);
    UStaticMesh* Cylinder=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    UStaticMesh* Particle=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    auto* Wet=CourtLocal::Load<UMaterialInterface>(TEXT("Mat"),TEXT("M_Tin"));
    WaterJet=Make<UStaticMeshComponent>(this,Cm(-4.695,3.655,.876));
    WaterJet->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    WaterJet->SetStaticMesh(Cylinder);WaterJet->SetMaterial(0,Wet);
    WaterJet->SetCastShadow(false);
    FRandomStream R(19871217);
    UMaterialInterface* Dust=CourtLocal::Load<UMaterialInterface>(TEXT("Mat"),TEXT("M_Ivory"));
    UMaterialInterface* Soot=CourtLocal::Load<UMaterialInterface>(TEXT("Mat"),TEXT("M_Coal"));
    for(int32 I=0;I<92;++I)
    {
        FVector Pos=Cm(R.FRandRange(-5.8f,7.5f),R.FRandRange(.26f,1.258f),R.FRandRange(.28f,2.44f));
        if(I>=68)Pos=I<80?Cm(-4.695,3.655,.744):Cm(-2.734,.21,.22);
        UStaticMeshComponent* Bit=Make<UStaticMeshComponent>(this,Pos);
        Bit->SetStaticMesh(Particle);
        Bit->SetMaterial(0,I<68?Dust:I<80?Wet:Soot);
        Bit->SetCastShadow(false);
        Bit->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Bit->SetWorldScale3D(FVector(I<68?.00166:I<80?.0049:.00219));
        AirStart.Add(Pos);AirBits.Add(Bit);
    }
}

void ACourtPawn::Animate(float Delta)
{
    const auto& S=Law.S;
    const float T=Clock;
    const bool bTitle=Panel==EPanel::Cover;
    if(bTitle)
    {
        const FVector Source=View->GetComponentLocation()+Cm(-.224,.195,-.151);
        const FVector Destination=Cm(-.383f+.143f*FMath::Sin(Clock*.36f),1.586f,1.31f+.236f*FMath::Cos(Clock*.52f));
        Torch->SetWorldLocationAndRotation(Source,(Destination-Source).Rotation());
        Torch->SetVisibility(StartTorch);
    }
    if(LastFloor!=int32(S.N.FloorNo))SelectFloor(int32(S.N.FloorNo));
    const float RotSpeed=(S.WheelTurn>0?0.f:(S.Phase==SC::Sewing||S.Phase==SC::Unlatched)?1.f:S.Phase==SC::Coasting?SC::Limit(1-S.PhaseTime/1.2f):0.f);
    Spin=FMath::Fmod(Spin+Delta*RotSpeed*16.72f,2*PI);
    const float Reel=Spin-S.WheelTurn*13.6973f;
    Pose(TEXT("Door307"),FRotator(0,S.AngleA,0));
    Pose(TEXT("Door308"),FRotator(0,-S.AngleB,0));
    Pose(TEXT("Door306"),FRotator(0,-S.AngleC,0));
    Pose(TEXT("BalanceWheel"),FRotator(FMath::RadiansToDegrees(Reel),0,0));
    Pose(TEXT("Needle"),FRotator::ZeroRotator,FVector(0,0,1.86*(1-FMath::Cos(Reel))));
    Pose(TEXT("Curtain"),FRotator(.22*FMath::Sin(T*2.141f),0,0),FVector::ZeroVector,FVector(1,1-S.Curtain*.855f,1));
    for(const TCHAR* N0:{TEXT("Drawer"),TEXT("Tape")})Pose(N0,FRotator::ZeroRotator,Cm(0,-.322*S.Drawer,0));
    Pose(TEXT("Valve"),FRotator(0,0,S.Valve*540));
    const float Age=Now-HoldShake;
    const float Crack=Age>=0&&Age<.42f?FMath::Exp(-Age*10.46f)*FMath::Sin(Age*52)*7.96f:0;
    Pose(TEXT("Shutter"),FRotator(-S.Hatch*101.41f-Crack,0,0));
    Pose(TEXT("Lid"),FRotator(-85.2f*S.Lid,0,0));
    Pose(TEXT("Dial0"),FRotator(36*S.DigitA,0,0));
    Pose(TEXT("Dial1"),FRotator(36*S.DigitB,0,0));
    Pose(TEXT("Dial2"),FRotator(36*S.DigitC,0,0));
    const float L=bTitle?SC::Ease((T-3)/1.6f):S.Left;
    const float R=bTitle?SC::Ease((T-4.05f)/1.43f):S.Right;
    Pose(TEXT("SleeperL"),FRotator(0,6.25f*L,0),Cm(0,-1.227*L,S.LeftZ));
    Pose(TEXT("SleeperR"),FRotator(0,-8.02f*R,0),Cm(0,-1.246*R,S.RightZ));
    Visible(TEXT("SleeperL"),!S.CanEnter);
    Visible(TEXT("SleeperR"),!S.CanEnter);
    Visible(TEXT("Slip"),!Law.Has(SC::Slip));Visible(TEXT("Tape"),!Law.Has(SC::Cassette));
    Visible(TEXT("Proof"),!Law.Has(SC::Witness));Visible(TEXT("Roster"),!Law.Has(SC::Receipt));
    Visible(TEXT("Statement"),!Law.Has(SC::Statement));
    const bool bLanding=S.Posted>0||(Law.FirstPass()&&!S.N.Unwind);
    Visible(TEXT("Plaque3"),!bLanding);Visible(TEXT("Plaque2"),bLanding);
    Pose(TEXT("Plaque2"),FRotator::ZeroRotator,Cm(0,.058,0));
    for(int32 I=0;I<3;I++)
    {
        const FName K=CourtLocal::ReplyName(I);
        const bool Showing=Law.Has(SC::SentA+I)&&!Law.Has(SC::Card305+I)&&S.CardPos[I]>=0;
        Visible(K,Showing);
        if(Showing)Pose(K,FRotator::ZeroRotator,Cm(0,(I==2?-1:1)*(-.314+.503*S.CardPos[I]),0));
    }
    if(Frost)Frost->SetScalarParameterValue(TEXT("Power"),1-S.TVOff);
    TVLight->SetIntensity(S.N.FloorNo==3?(1-S.TVOff)*(30.f+1.35f*FMath::Sin(T*23.f)):0);
    SlotLight->SetIntensity(S.N.FloorNo==3?54.f*(1-SC::Ease(S.AngleB/14)):0);
    const float OldTilt=FocusTilt;
    FocusTilt=FMath::FInterpTo(FocusTilt,float(BeamIndex-1),Delta,12.f);
    BeamTwist=FMath::FInterpTo(BeamTwist,0.f,Delta,6.3f);
    if(FocusTilt!=OldTilt||Clock<.5f)
    {
        const float Wide=FMath::Max(-FocusTilt,0.f),Narrow=FMath::Max(FocusTilt,0.f);
        Torch->SetInnerConeAngle(7.5f+8.5f*Wide-3.7f*Narrow);
        Torch->SetOuterConeAngle(31.f+14.f*Wide-11.5f*Narrow);
        Torch->SetIntensity(226.f-62.f*Wide+42.f*Narrow);
        Torch->SetAttenuationRadius(1320.f-531.f*Wide+397.f*Narrow);
    }
    UpdateCircuits(Delta);DressFloor(Delta);
    float Flow=S.N.FloorNo==3?FMath::Pow(1-S.Valve,.61f):0;
    WaterJet->SetVisibility(Flow>.001f);
    WaterJet->SetWorldScale3D(FVector(.0114*Flow,.0109*Flow,.283));
    if(Vapor && Flow<=0 && Vapor->IsActive())Vapor->Deactivate();
    if(Vapor && Flow>0 && !Vapor->IsActive())Vapor->Activate(true);
    for(int32 I=0;I<AirBits.Num();I++)
    {
        const float V=I*2.39996f;
        FVector D(2.65*FMath::Cos(.39f*T+V),4.35*FMath::Sin(.621f*T+V),6.2*FMath::Cos(.77f*T+V));
        if(I>=68 && I<80)
        {
            float Q=FMath::Frac(T*5.61f+.618034f*I);
            D=FVector(7.5*Q*FMath::Cos(V),7.5*Q*FMath::Sin(V),12*Q*(1-Q)*Flow);
            AirBits[I]->SetVisibility((I-68)<Flow*12);
        }
        else if(I>=80)
        {
            float Q=FMath::Frac(T*.171f+.618034f*I);
            D=FVector(5*FMath::Cos(Q*6.3f+V),7*FMath::Sin(Q*7.5f+V),61*Q);
        }
        AirBits[I]->SetWorldLocation(AirStart[I]+D);
    }
}

void ACourtPawn::Camera(float Delta)
{
    const auto& S=Law.S;
    if(Panel==EPanel::Lock)
    {
        const FVector At=Cm(2.937,4.104,.895);
        const FVector Pos=Cm(2.937,3.762,.913);
        View->SetWorldLocation(Pos);View->SetWorldRotation((At-Pos).Rotation());
        View->SetFieldOfView(63.2f);
        View->PostProcessSettings.DepthOfFieldFocalDistance=34.2f;
        View->PostProcessSettings.DepthOfFieldFstop=5.6f;
        Torch->SetVisibility(false);
        return;
    }
    if(Panel!=EPanel::Walk)return;
    const auto Smooth=[Delta](float A,float B,float Rate){return A+(B-A)*(1-FMath::Exp(-Delta*Rate));};
    Yaw=Smooth(Yaw,TargetYaw,28);Pitch=Smooth(Pitch,TargetPitch,31);
    WalkWeight=Smooth(WalkWeight,SC::Limit(SC::Root(S.VX*S.VX+S.VY*S.VY)*.77f),8.3f);
    const float Bob=WalkWeight*Sway,BeatPhase=S.Distance*PI/.547f;
    const float Motion=Sway*(Eye?.14f:Focused?.3f:1.f);
    const float Sink=S.N.FloorNo==3?(S.X>6.34f?SC::Limit((-S.Y-.25f)/.219f,0,12)*16.1f:0.f):
        S.N.FloorNo==2&&S.X>6.8f?SC::Limit((-S.Y-.205f)/.215f,0,12)*15.1f:
        S.X>5.42f&&S.X<6.59f?-SC::Limit((-S.Y-.214f)/.215f,0,9)*14.2f:0.f;
    const float TargetH=(Crouch?89.9f:153.6f)-Sink+.46f*FMath::Sin(Now*1.41f)*Motion+1.47f*FMath::Sin(BeatPhase*2)*Bob;
    Head=Smooth(Head,TargetH,10.9f);
    const float Hit=Now-HoldShake;
    const float Kick=Hit>=0&&Hit<.42f?FMath::Exp(-Hit*10.46f)*Sway:0;
    FRotator Angle(Pitch+.079f*FMath::Cos(Now*1.41f)*Motion+.144f*FMath::Sin(BeatPhase*2+.2f)*Bob+1.55f*Kick*FMath::Sin(Hit*69),
                   Yaw+.069f*FMath::Sin(Now*1.39f)*Motion+.704f*Kick*FMath::Sin(Hit*49),
                   .401f*FMath::Sin(BeatPhase)*Bob-FMath::Clamp((TargetYaw-Yaw)*.048f,-.75f,.75f)*Sway);
    FVector Body=Cm(S.X,S.Y,0);Body.Z=Head;
    const FVector Side=FRotationMatrix(FRotator(0,Yaw,0)).GetUnitAxis(EAxis::Y);
    FVector EyePos=Body+Side*(1.1f*FMath::Sin(BeatPhase)*Bob);
    if(Eye){EyePos=Cm(0,.039,1.506);Angle=FRotator(-17.1f+GazeY,-9.05f+GazeX,0);}
    View->SetWorldLocationAndRotation(EyePos,Angle);
    View->SetFieldOfView(Eye?137.f:Smooth(View->FieldOfView,Focused?65.f:S.Grip==13+SC::FNights::FishWax?74.f:97.5f,13.6f));
    auto& PP=View->PostProcessSettings;
    PP.AutoExposureBias=.21f+ExposureOffset+(S.N.Coda?.24f:0.f);
    PP.WeightedBlendables.Array.Reset();
    if(Eye&&Peep)
    {
        int32 W=1,H=1;if(APlayerController* PC=Cast<APlayerController>(GetController()))PC->GetViewportSize(W,H);
        Peep->SetScalarParameterValue(TEXT("Aspect"),float(W)/FMath::Max(1,H));
        PP.WeightedBlendables.Array.Emplace(1.f,Peep.Get());
    }
    PP.DepthOfFieldFocalDistance=Eye?182.f:Kick>.08f?61.4f:Focus.Act==EAct::Empty?187.f:FMath::Max(20.f,Focus.Range*100);
    PP.DepthOfFieldFstop=Kick>.08f?1.65f:Focused?2.65f:5.6f;
    const FVector Target=EyePos+Side*11.9+FVector(0,0,-15.7-(S.Grip>0?6.2:0));
    if(FVector::Dist(LagPosition,EyePos)>42.6)LagPosition=EyePos;
    LagPosition=FMath::VInterpTo(LagPosition,Target,Delta,14);
    const float ThrowCm=139.f+442.f*FMath::Max(FocusTilt,0.f)+44.f*FMath::Min(FocusTilt,0.f);
    const FRotator AimBeam=(EyePos+Angle.Vector()*ThrowCm-Target).Rotation();
    LagRotation=FMath::RInterpTo(LagRotation,AimBeam,Delta,10.2f);
    Torch->SetWorldLocationAndRotation(LagPosition,LagRotation);
    Torch->SetVisibility(Flash&&!Eye);
    const FVector Ray=LagRotation.Vector();
    const bool bPassage=(LightBits&(1<<CourtLocal::LightIndex(3,0)))!=0;
    const uint32 Effects=Law.SeeLight(Delta,float(LagPosition.Y*.01),float(LagPosition.X*.01),float(LagPosition.Z*.01),
            float(Ray.Y),float(Ray.X),float(Ray.Z),BeamIndex,bPassage,Flash&&!Eye);
    for(int32 I=0;I<3;++I)
    {
        const bool bShut=(Effects&(1u<<I))!=0,bLift=(Effects&(8u<<I))!=0;
        if(!bShut&&!bLift)continue;
        const FVector At=Cm(SC::FHouse::SashX(I),SC::FHouse::SashY(I),2.314);
        if(FVector::Dist2D(At,EyePos)>476.)continue;
        Play(TEXT("Tick"),At,bShut?.221f:.108f,.842f+.123f*I);
        Play(TEXT("Cloth"),At,bShut?.233f:.151f,bShut?1.134f:.791f,.056f);
        Play(TEXT("Latch"),At,bShut?.127f:.085f,bShut?.96f:.766f,bShut?.373f:.864f);
        if(bShut)
        {
            Play(I==0?TEXT("Tick"):I==1?TEXT("Chair"):TEXT("Pipe2"),At+Cm(.13,I==2?.348:-.348,-1.099),.128f,.846f,1.087f);
            if(I==0)Play(TEXT("Tick"),At,.092f,1.251f,1.167f);
        }
        if(!S.Grip&&(Now>NoiseUntil-.07f||Noise.Contains(TEXT("手电"))||Noise.Contains(TEXT("走廊"))))
        {
            const TCHAR* Hushed[]={TEXT("窗帘合上，里头一串钥匙碰响"),TEXT("木片翻过来，里面挪了一下椅子"),TEXT("尺片合拢。瓷缸搁回桌上")};
            Cue(FString::Printf(TEXT("%d　·　%s"),CourtLocal::Room[I],bShut?Hushed[I]:TEXT("门楣上的木片，又松开了")),3.16f);
        }
    }
    if(S.Phase==SC::Waiting&&Angle.Vector().X>.47&&Angle.Vector().Z<-.178&&CourtLocal::Near(S,-.234f,.17f,2.5f))Mark(SC::Shadow);
}

void ACourtPawn::ShowPaper(int32 Id,bool FromLog)
{
    InPaperLog=FromLog;
    PageID=Id;ReadBack=false;PaperZoom=1;FlipTo=0;
    InspectYaw=-7;InspectPitch=-6;
    if(Id<=SC::Card310)Mark(Id);
    if(Panel==EPanel::Walk)WriteSave();
    Menu(EPanel::Paper);Torch->SetVisibility(false);
    Sheet->ClearAllMeshSections();
    if(Id==SC::Cassette)
    {
        Law.BeginLabel();
        HandTape->SetVisibility(true);
        Sheet->SetVisibility(false);
        View->SetFieldOfView(72);
        View->PostProcessSettings.DepthOfFieldFocalDistance=38;
        View->PostProcessSettings.DepthOfFieldFstop=4.8f;
        RenderPaper(0);
        return;
    }
    HandTape->SetVisibility(false);
    const float Aspect=(Id==SC::Note||Id==21)?.71f:Id==SC::Luggage?2.074f:Id==24?1.024f:1.53f;
    const double HalfY=Id==24?12.1:Aspect>1?16.7:8.62;
    const double HalfZ=HalfY/Aspect;
    for(int32 Side=0;Side<2;++Side)
    {
        TArray<FVector> P,Normals;
        TArray<FVector2D> UV;
        TArray<int32> Tris;
        TArray<FColor> Colors;
        TArray<FProcMeshTangent> Tangents;
        constexpr int32 Segments=24;
        for(int32 J=0;J<2;++J)
        {
            for(int32 I=0;I<=Segments;++I)
            {
                double U=double(I)/Segments,V=J;
                double Y=(U-.5)*2*HalfY;
                double Curve=.029*FMath::Abs(Y)+.14*FMath::Sin(.42*Y);
                P.Add(FVector(Curve+(Side==0?-.051:.051),Y,HalfZ*(1-2*V)));
                Normals.Add(Side==0?FVector(-1,0,0):FVector(1,0,0));
                Tangents.Add(FProcMeshTangent(0,Side==0?1:-1,0,false));
                UV.Add(FVector2D(Side?1-U:U,V));
                Colors.Add(FColor::White);
                if(J==0&&I<Segments)
                {
                    const int32 A=I,B=I+1,C=I+Segments+1,D=C+1;
                    if(Side==0)Tris.Append({A,C,B,B,C,D});
                    else Tris.Append({A,B,C,B,D,C});
                }
            }
        }
        Sheet->CreateMeshSection(Side,P,Tris,Normals,UV,Colors,Tangents,false);
        Sheet->SetMaterial(Side,CourtLocal::Load<UMaterialInterface>(TEXT("Mat"),TEXT("M_")+FString(CourtLocal::Texture(Id,Side>0))));
    }
    View->SetFieldOfView(72);
    View->PostProcessSettings.DepthOfFieldFocalDistance=38;
    View->PostProcessSettings.DepthOfFieldFstop=2.5f;
    Sheet->SetVisibility(true);
    RenderPaper(0);
}

void ACourtPawn::RenderPaper(float Delta)
{
    if(HandlingLight)
    {
        const bool bTape=PageID==SC::Cassette;
        const bool bRake=bTape&&Flash;
        const FVector Offset=bRake?FVector(23.,21.,6.):FVector(12.,-7.,6.);
        HandlingLight->SetWorldLocation(View->GetComponentTransform().TransformPosition(Offset));
        HandlingLight->SetTemperature(bRake?3320.f:bTape?5600.f:4210.f);
        HandlingLight->SetIntensity(bRake?19.5f:bTape?8.6f:12.f);
    }
    InspectYaw=FMath::FInterpTo(InspectYaw,FlipTo,Delta,17.2f);
    if(PageID==SC::Cassette)
    {
        const FPivot* Pivot=Anchors.Find(TEXT("Tape"));
        if(!Pivot||!TapeLabel)return;
        const float Y=FMath::DegreesToRadians(InspectYaw),P=FMath::DegreesToRadians(InspectPitch);
        const float CosP=FMath::Cos(P);
        const bool WasRead=Law.S.HalfYear==1;
        const float Reveal=Law.ReadMark(CosP*FMath::Cos(Y),CosP*FMath::Sin(Y),CosP,Flash,Delta);
        TapeLabel->SetScalarParameterValue(TEXT("Trace"),Reveal);
        if(!WasRead&&Law.S.HalfYear==1)
        {
            Play(TEXT("Tick"),View->GetComponentLocation(),.068f,.824f);
            Play(TEXT("Cloth"),View->GetComponentLocation(),.105f,1.54f,.159f);
            WriteSave();
        }
        const FQuat Turn=FRotator(InspectPitch+.42f*FMath::Sin(Clock),InspectYaw+.39f*FMath::Cos(Clock),-.76f).Quaternion()*FRotator(90.,0.,0.).Quaternion();
        const float Size=3.14f*FMath::Min(PaperZoom,1.52f);
        HandTape->SetRelativeScale3D(FVector(Size));
        HandTape->SetRelativeLocationAndRotation(FVector(38,0,0)+Turn.RotateVector(Pivot->BaseOffset*Size),Turn);
        return;
    }
    Sheet->SetRelativeLocationAndRotation(FVector(38,0,0),FRotator(InspectPitch+.45f*FMath::Cos(Clock),InspectYaw+.42f*FMath::Sin(Clock),-1.22f));
    Sheet->SetRelativeScale3D(FVector(PaperZoom));
    if(!ReadBack&&FMath::Cos(FMath::DegreesToRadians(InspectYaw))*FMath::Cos(FMath::DegreesToRadians(InspectPitch))<-.54f)
    {
        ReadBack=true;
        if(PageID==SC::Slip)Mark(SC::Signal);
        if(PageID==SC::Statement)Mark(SC::Letter);
        if(PageID==23){Law.S.N.Mail=2;WriteSave();}
        if(PageID==24){Law.S.N.Stubs=2;WriteSave();}
        if(PageID==25){Law.S.N.ReadTracing();WriteSave();}
    }
}
void ACourtPawn::LeavePaper()
{
    if(HandlingLight)HandlingLight->SetIntensity(0);
    HandTape->SetVisibility(false);
    Sheet->SetVisibility(false);Sheet->ClearAllMeshSections();
    Menu(InPaperLog?EPanel::Log:EPanel::Walk);
    if(Panel==EPanel::Walk)
    {
        Play(TEXT("Cloth"),View->GetComponentLocation(),.18f);
        if(PageID==SC::Slip&&Law.Has(SC::Signal))
        {
            const FVector Here=View->GetComponentLocation();
            for(float D:{.04f,.318f,1.27f})Play(TEXT("Knock"),Here,.184f,.818f,D);
        }
        if(PageID==SC::Cassette)Message(TEXT("磁带上写着“西组”。拿回三〇七，放进日历下的收录机。"),5.56f);
        if(PageID==SC::Card310&&Law.S.HalfYear)Message(TEXT("体温条只写着七岁。要是让小禾自己填，她准还得添个“半”。"),5.78f);
        if(PageID==SC::Card309&&Law.S.N.FishStage==11)Message(FString(UTF8_TO_TCHAR(SC::NightMessage(176))),6.63f);
        if(PageID==25)Message(FString(UTF8_TO_TCHAR(SC::NightMessage(Law.S.N.FishStage>=7?167:177))),5.42f);
        if(PageID==SC::Statement)Message(Law.Has(SC::Letter)?TEXT("她跑了第一。她真的长大了。"):TEXT("纸背还贴着一封信。按 Tab 可以再看。"));
        if(PageID==SC::Transfer)Message(TEXT("许家四年前就迁走了。刚才是谁在踩缝纫机？"));
        if(PageID==SC::Receipt)Message(TEXT("陆人到齐。签名是我母亲。"));
        if(PageID==SC::Witness)Message(TEXT("六个人下楼，另抱出一个人。"));
        WriteSave();
    }
}
