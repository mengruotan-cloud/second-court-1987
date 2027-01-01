#include "CourtPawn.h"
#include "CourtPrivate.h"
#include "Components/LightComponent.h"

using CourtLocal::Cm;
using CourtLocal::N;
namespace CourtFloors
{
    static FName Key(const TCHAR* Prefix,int32 Number)
    {
        return FName(*FString::Printf(TEXT("%s%d"),Prefix,Number));
    }
    static float Degrees(float Radians){return Radians*57.2957795f;}
}

void ACourtPawn::SelectFloor(int32 Floor)
{
    LastFloor=Floor;
    for(const auto& It:Models)
    {
        const bool bVisible=Storeys.FindRef(It.Key)==Floor && It.Key!=TEXT("HandTorch") && It.Key!=TEXT("B_TrayHand");
        It.Value->SetVisibility(bVisible);
    }
    for(int32 I=0;I<6;++I)Grid[I]=(LightBits&(1<<CourtLocal::LightIndex(Floor,I)))?1.f:0.f;
    BeforeBeat=-.02f;LastFoot=-1;BuzzStart=-5.f;
    StoreyChanged(Floor,FString(UTF8_TO_TCHAR(SC::NightChapter(Law.S.N))));
}

void ACourtPawn::ToggleCircuit(int32 Index)
{
    if(Panel!=EPanel::Walk||Eye||Law.S.Grip||Index<0||Index>5)return;
    const int32 Floor=int32(Law.S.N.FloorNo);
    const int32 Bit=1<<CourtLocal::LightIndex(Floor,Index);
    LightBits^=Bit;
    const bool bOn=(LightBits&Bit)!=0;
    const FVector Here=View->GetComponentLocation()+View->GetForwardVector()*28.;
    if(!Index&&bOn)BuzzStart=Now;
    Play(TEXT("Tick"),Here,.284f,.887f);
    if(Index==0&&bOn)Play(TEXT("Tick"),Here,.14f,1.24f,.238f);
    Cue(bOn?TEXT("当前区域的灯亮了"):TEXT("当前区域的灯灭了"),1.91f);
    CircuitChanged(Floor,Index,bOn);WriteSave();
}

void ACourtPawn::UpdateCircuits(float Delta)
{
    const auto& Q=Law.S.N;
    const int32 Floor=int32(Q.FloorNo);
    const float T=Now-BuzzStart;
    for(int32 I=0;I<6;++I)
    {
        float Set=(LightBits&(1<<CourtLocal::LightIndex(Floor,I)))?1.f:0.f;
        if(I==0&&Set>0&&T>=0&&T<.4f)
            Set=Flicker?(T>.096f&&T<.18f?.64f:T>.31f?.91f:.08f):SC::Limit(T/.373f);
        Grid[I]+=(Set-Grid[I])*(1.f-FMath::Exp(-Delta*(Set>.2f?14.f:20.f)));
    }
    const float Hum=Flicker?(.997f+.006f*FMath::Sin(Clock*100*PI))*
        (Now<FlashUntil?.61f+.36f*FMath::Sin(Now*21.f):1.f):1.f;
    for(int32 I=0;I<BranchLights.Num();++I)
    {
        const int32 L=BranchFloor[I],Room=BranchRoom[I];
        const bool bAvailable=L==0||L==Floor||(L==4&&Floor<3);
        float B=Room==6?1.f:Grid[Room]*(Room==0?Hum:1.f);
        BranchLights[I]->SetIntensity(bAvailable?NominalLight[I]*B:0.f);
    }
    for(int32 I=0;I<SashLights.Num();++I)
        SashLights[I]->SetIntensity(Floor==3?(I==0?35.f:23.f)*(1.f-.887f*Law.BlindValue(I)):0.f);
    for(int32 I=0;I<SoftLights.Num();++I)
        SoftLights[I]->SetIntensity(SoftPower[I]*(Q.Coda?1.89f:1.f));
    for(int32 I=0;I<LampSkins.Num();++I)
    {
        const int32 R=LampRoom[I];
        const float V=LampFloor[I]==Floor?Grid[R]*(R==0?Hum:1.f):0.f;
        LampSkins[I]->SetScalarParameterValue(TEXT("Emission"),.008f+LampPeak[I]*V);
    }
    const bool bCheck=Floor==2&&!Q.Coda&&Q.Watch&&Q.Search<1;
    const bool bSignal=bCheck&&Q.Choice==2;
    Visible(TEXT("B_Signal"),bSignal);
    InspectionLight->SetIntensity(bSignal?183:0);
    if(bCheck)
    {
        const float X=Q.Choice?-.3f+FMath::Sin(Now*2.f)*.09f:6.321f-12.521f*Q.WatchTimer/12.4f;
        SweepLight->SetWorldLocation(Cm(X,.52,1.14));SweepLight->SetIntensity(143);
    }
    else SweepLight->SetIntensity(0);
    WindowGlow->SetIntensity(Q.Coda&&Floor==2?312:0);
    const FTransform C=View->GetComponentTransform();
    const bool bPaper=Panel==EPanel::Paper;
    HandlingLight->SetWorldLocation(C.TransformPosition(FVector(9.,-4.,5.)));
    HandlingLight->SetIntensity(bPaper?11.f:(Panel==EPanel::Walk&&(Flash||Q.Tray))?1.65f:0.f);
    Bulb=(LightBits&(1<<CourtLocal::LightIndex(3,4)))!=0;
}

void ACourtPawn::DressFloor(float Delta)
{
    using CourtFloors::Degrees;
    using CourtFloors::Key;
    const auto& S=Law.S;
    const auto& Q=S.N;
    const auto bit=[](float Bits,int32 K){return SC::FNights::Bit(Bits,K);};
    const float T=Clock;
    const FTransform C=View->GetComponentTransform();
    const bool bHand=Panel==EPanel::Walk&&!Eye&&!Focused;
    auto Held=[this,&C](FName Id,FVector Where,FRotator Rotation,double Scale)
    {
        UStaticMeshComponent* M=Models.FindRef(Id);
        const FPivot* F=Anchors.Find(Id);
        if(!M||!F)return;
        const FQuat R=C.GetRotation()*Rotation.Quaternion();
        M->SetWorldTransform(FTransform(R,C.TransformPosition(Where)+R.RotateVector(F->BaseOffset*Scale),FVector(Scale)));
    };
    Visible(TEXT("HandTorch"),bHand&&Flash);
    if(bHand&&Flash)
    {
        const float Feel=S.Distance*5.67f;
        const FRotator Return=LagRotation-View->GetComponentRotation();
        Held(TEXT("HandTorch"),FVector(28.4+.6*FMath::Sin(Feel)*Sway,22.8+.4*FMath::Sin(Feel)*Sway,
             -16.8-(S.Grip?6.3:0)+.4*FMath::Cos(2*Feel)*Sway),
            FRotator(7.6+FMath::Clamp(Return.Pitch*.36,-9.,9.),-11.5+FMath::Clamp(Return.Yaw*.36,-10.,10.),-4.2+BeamTwist*8.14),1.);
    }
    if(Q.FloorNo==3)
    {
        for(int32 I=0;I<3;++I)
        {
            const float Closed=Law.BlindValue(I);
            Pose(Key(TEXT("BlindPull"),CourtLocal::Room[I]),FRotator(0,0,(I==1?-1:1)*Degrees(1.231f*Closed)));
            for(int32 J=0;J<8;++J)
            {
                const float Latched=SC::Ease((Closed-(7-J)*.026f)/.818f);
                const float Tilt=(I==2?-1:1)*(.038f+(1.318f+.029f*FMath::Sin(float(J*37+I*26)))*(1-Latched));
                Pose(N(FString::Printf(TEXT("Blind%d_%d"),CourtLocal::Room[I],J)),FRotator(Degrees(Tilt),0,0));
            }
        }
        const float Pull=FMath::Max(Q.FishCord,1.f-SC::Ease(Q.FishAge/.283f));
        const float Age=FMath::Max(0.f,Q.FishAge-2.67f);
        const float Up=Q.FishStage==11?SC::Ease(Age/.265f):0;
        const float LeftFish=.147f*Pull,RightFish=.144f*Up-.23f*(1-Q.FishKnot);
        const FRotator Still=FRotator::ZeroRotator;
        Pose(TEXT("BellKnot"),Still,FVector::ZeroVector,FVector(1,1,1+.15/.281*Pull));
        Pose(TEXT("BellGrip"),Still,Cm(0,0,-.15*Pull));
        Pose(TEXT("BellFish0"),FRotator(0,0,Degrees(.055f*FMath::Sin(Q.FishAge*25)*FMath::Exp(-3.1f*Q.FishAge))),Cm(0,0,LeftFish));
        Pose(TEXT("BellThread0"),Still,FVector::ZeroVector,FVector(1,1,1-LeftFish/.288));
        const bool bHang=Q.FishKnot>0||Q.FishStage>=9;
        Visible(TEXT("BellFish1"),bHang);Visible(TEXT("BellThread1"),bHang);
        const float Rock=.1f*FMath::Sin(23*Age)*FMath::Exp(-3.45f*Age)+.026f*FMath::Sin(Q.FishKnot*PI);
        Pose(TEXT("BellFish1"),FRotator(0,0,Degrees(Rock)),Cm(0,0,RightFish));
        Pose(TEXT("BellThread1"),Still,FVector::ZeroVector,FVector(1,1,1-RightFish/.288));
        Pose(TEXT("Fold308"),FRotator(-2.406*FMath::Sin(Q.Lift*PI),0,0),FVector::ZeroVector,FVector(1-Q.Lift*.819,1,1+Q.Lift*.581));
        const float A=Q.Rolled;
        Visible(TEXT("Bead307"),A>0&&!Q.Bead);
        if(A>0&&!Q.Bead)
        {
            const float B=SC::Ease(A/.52f),H=.388f*(1-B*B)+.107f*FMath::Abs(FMath::Sin(FMath::Max(0.f,A-.52f)*PI*6.25f))*SC::Ease((1-A)*2);
            Pose(TEXT("Bead307"),FRotator(Degrees(-A*28),0,0),Cm(-.225+.225*SC::Ease(A),-.685*(1.-A)*(1.-A),H));
        }
        return;
    }
    if(Q.FloorNo==2)
    {
        const FRotator Flat=FRotator::ZeroRotator;
        const bool bDay=Q.Coda>0;
        for(int32 I=0;I<3;++I)Pose(Key(TEXT("B_Transom"),I),Flat,Cm(0,0,Q.FishShift(I)));
        Visible(TEXT("B_FishLoose"),Q.FishStage==7&&!bDay);
        Visible(TEXT("B_Pennant"),bDay&&Q.FishStage==11);
        const float Wave=.048f*FMath::Sin(T*2.54f)+.245f*FMath::Sin(Q.Relay*4.12f)*SC::Ease((Q.Relay-5)/2)*SC::Ease((15-Q.Relay)/2);
        Pose(TEXT("B_Pennant"),FRotator(0,0,Degrees(Wave)));
        Visible(TEXT("B_Twins"),!Q.Stubs);
        Pose(TEXT("B_Twins"),Flat,Cm(.19*Q.PairGrip,0,.008*Q.PairGrip));
        for(int32 I=0;I<4;++I)Visible(Key(TEXT("B_Needlework"),I),bDay&&(I==1?Q.Privacy==1:I==3?Q.Privacy==2:true));
        for(int32 I=0;I<2;++I)Visible(Key(TEXT("B_Pass"),I),bDay&&bit(Q.Places,I));
        for(const TCHAR* Part:{TEXT("B_Sport"),TEXT("B_SportMic"),TEXT("B_AirDoor"),TEXT("B_Receiver")})Visible(Part,bDay);
        Pose(TEXT("B_AirDoor"),Flat,Cm(0,0,.406*Q.Shutters));
        Pose(TEXT("B_SportMic"),FRotator(0,Degrees(2.568f*Q.MicPan-1.431f),0));
        float Pick=SC::Ease(Q.CodaWatch/.661f);
        Pose(TEXT("B_Receiver"),FRotator(-36.727*Pick,0,0),Cm(.074*Pick,-.285*Pick,.241*Pick));
        Pose(TEXT("B_Net"),Flat,Cm(0,-.071*Q.Net,.703*Q.Net));
        Pose(TEXT("B_Rewind"),FRotator(0,0,-1764*Q.Unwind));
        const FVector Supports[]={Cm(-1.73,3.14,.791),Cm(-.19,4.57,.712),Cm(1.132,3.13,.692)};
        const bool InHand=bHand&&Q.Tray>0;
        Visible(TEXT("B_TrayHand"),InHand);
        const FVector Palm(50.8,-28.1,-24.7+.5*FMath::Sin(S.Distance*5.3f));
        const FRotator Lean(32.875,0,1.95*FMath::Sin(T*1.93f));
        if(InHand)Held(TEXT("B_TrayHand"),Palm,Lean,.83);
        for(int32 I=0;I<3;++I)
        {
            const float R=Q.Can[I],D=Q.Washing[I],A=Q.Bed[I];
            Pose(Key(TEXT("B_Cap"),I),FRotator(-99.638*R,0,0),Cm(0,.061*R,.004*R));
            Pose(Key(TEXT("B_Wash"),I),FRotator(.224*FMath::Sin(T*2.117f+I),0,0),Cm(-.096*D,.189*D,0),FVector(1,1-.862*D,1));
            Pose(Key(TEXT("B_Cover"),I),Flat,FVector::ZeroVector,FVector(1-.861*A,I==1?1-.687*A:1,1));
            Pose(Key(TEXT("B_Peg"),I),FRotator(0,0,bit(Q.ClockMask,I)?-56.15f:1.89f*FMath::Sin(T*.86f+I)));
            const FName Tray=Key(TEXT("B_Meal"),I);
            const bool Carry=Q.Tray==I+1;
            Visible(Tray,!Carry||InHand);
            if(auto* M=Models.FindRef(Tray).Get())M->SetCastShadow(!Carry);
            if(Carry){if(InHand)Held(Tray,Palm,Lean,.83);}
            else if(bit(Q.Delivered,I))
            {
                const int32 Cot=(I+1)%3;
                const bool Inverted=bit(Q.Revisit,Cot);
                if(const FPivot* F=Anchors.Find(Tray))
                    Pose(Tray,FRotator(Inverted?180:0,0,0),Supports[Cot]-F->Axis+Cm(0,0,Inverted?.139:0));
            }
            else Pose(Tray);
        }
        const bool Moved=bit(Q.Flags,1);
        Pose(TEXT("B_Stool"),FRotator(0,Moved?-14.78:6.704,0),Moved?Cm(-.128,.085,0):FVector::ZeroVector);
        Pose(TEXT("B_Shade"),FRotator(.372*FMath::Sin(T*3.77f)+4.52*Q.Rattle*FMath::Sin(T*32.7f),0,0),FVector::ZeroVector,FVector(1,.087+.913*Q.Blind,1));
        Pose(TEXT("B_Pull"),Flat,Cm(0,0,-.152*Q.Undo));
        Visible(TEXT("B_Ruler"),!bDay&&Q.Search>.285f&&Q.Search<.865f);
        const float Extension=SC::Ease((Q.Search-.297f)/.055f)*(1-SC::Ease((Q.Search-.638f)/.204f));
        if(Q.Choice==2)Pose(TEXT("B_Ruler"),FRotator(0,33.577,0),Cm(.119,.188*Extension,-.059*Extension));
        else Pose(TEXT("B_Ruler"),FRotator(0,7.448-11.287*Extension,0),Cm(0,.604*Extension,-.042*Extension));
        const float Push=Q.Choice==1?SC::Ease((Q.Search-.344f)/.061f):0;
        Visible(TEXT("B_Slipper"),!bDay);
        Pose(TEXT("B_Slipper"),FRotator(0,-52.54*Push,0),Cm(.109*Push,.074*Push,0));
        return;
    }
    const double DrawerX=.401*Q.FishDraw;
    Pose(TEXT("A_FishFile"),FRotator::ZeroRotator,Cm(DrawerX,0,0));
    for(int32 I=0;I<4;++I)
    {
        const FName SheetId=Key(TEXT("A_Trace"),I);
        Visible(SheetId,Q.FishDraw>0&&Q.FishStage<=6&&I==FMath::Max(0,int32(Q.FishStage)-3)&&!Q.Coda);
        Pose(SheetId,FRotator::ZeroRotator,Cm(DrawerX,0,0));
    }
    Visible(TEXT("A_FishLead"),Q.FishStage>=3&&Q.FishStage<6&&!Q.Coda);
    Pose(TEXT("A_FishLead"),FRotator::ZeroRotator,Cm(DrawerX,.235*(Q.FishStage==4?1-Q.FishRub:Q.FishRub),0));
    Visible(TEXT("A_BasePhone"),Q.Coda>0);Visible(TEXT("A_Rotary"),Q.Coda>0);
    Pose(TEXT("A_Rotary"),FRotator(0,Degrees(4.77f*Q.Rotary),0));
    Pose(TEXT("A_Handset"),FRotator(34.95*Q.Test,0,0),Cm(0,.148*Q.Test,.164*Q.Test));
    for(int32 I=0;I<3;++I)
    {
        Visible(Key(TEXT("A_Jack"),I),bit(Q.Links,I)||Q.Line==I+1);
        Pose(Key(TEXT("A_Dial"),I),FRotator(0,0,Degrees((Q.Dial[I]-.5f)*2.05f)));
        Pose(Key(TEXT("A_Zero"),I),FRotator(0,0,Degrees((Q.TargetDial(I)-.5f)*2.05f)));
        const bool Active=Q.Links==7&&!bit(Q.Silenced,I)&&(!Q.Matched||I==Q.LiveTrack());
        Visible(Key(TEXT("A_Active"),I),Active);
        for(int32 J=0;J<2;++J)
        {
            const int32 K=I*2+J;
            if(Active)RecordPosition[K]=FMath::Fmod(RecordPosition[K]+Delta*(J?3.572f:4.813f),2*PI);
            Pose(Key(TEXT("A_Spool"),K),FRotator(0,0,Degrees(RecordPosition[K])));
        }
    }
    Pose(TEXT("A_Frame"),FRotator(-70.246*Q.PrintHood,0,0));
    Pose(TEXT("A_Roller"),FRotator(Q.PrintTravel*448.047,0,0),Cm(0,.408*(1-Q.PrintTravel)-.121,.02*Q.PrintHood));
    Visible(TEXT("A_Proof"),Q.Printed>0);
    for(int32 I=0;I<5;++I)Visible(Key(TEXT("A_Screen"),I),I==(Q.ClearSlide()?int32(Q.Slide):4));
    Pose(TEXT("A_Lens"),FRotator(323.72*Q.Sharp,0,0),Cm(.052*Q.Sharp,0,0));
    Pose(TEXT("A_Box"),FRotator(4.24*FMath::Sin(T*52)*Q.Rattle,0,0),Cm(0,-.383*Q.Letterbox,0));
    Pose(TEXT("A_Card"),FRotator::ZeroRotator,Cm(0,-.383*Q.Letterbox,.004+.058*Q.Letterbox));
    Visible(TEXT("A_Card"),!Q.Mail);
}
