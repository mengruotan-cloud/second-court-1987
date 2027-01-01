#include "CourtPawn.h"
#include "CourtPrivate.h"

using CourtLocal::Cm;

void ACourtPawn::PlayStation(int32 Id)
{
    if(Panel!=EPanel::Walk || Id<0 || Id>=SC::FNights::Total || !Law.S.N.Visible(Id))return;
    Law.Contact(Id);
    if(Law.S.Grip>=13)Play(TEXT("Tick"),View->GetComponentLocation(),.124f,.937f);
    if(int32(Law.S.N.Serial)!=LastNotice)HandleShift();
    if(Panel!=EPanel::Walk)return;
    if(Id==35 && Law.S.N.Mail)ShowPaper(23);
    if(Id==63 && Law.S.N.Stubs)ShowPaper(24);
    if(Id==77 && Law.S.N.FishSeen)ShowPaper(25);
}

void ACourtPawn::NextRecording()
{
    if(!Voice.IsNone() || Law.S.N.Coda || Now<VoiceDelay)return;
    const int32 Clip=Law.S.N.NeedVoice();
    if(Clip<0)return;
    Speak(CourtLocal::ShiftClip(Clip));
    Cue((Clip==2||Clip==3)?TEXT("值班室留声　／　电话线路"):TEXT("母亲的磁带　／　反面"),2.81f);
}

void ACourtPawn::BeginRelayAudio(float At)
{
    At=FMath::Max(At,0.f);
    if(At>=18.8f)return;
    const FVector Window=Cm(-.271,5.139,1.729);
    const FVector Phone=Cm(.24,4.575,1.162);
    Emit(TEXT("Relay"),Window,.228f,1,At);
    Schedule.Add(FTimed{Clock+.127f,.095f,1.f,TEXT("Relay"),Phone,At});
    for(int32 I=0;I<17;++I)
    {
        const float T=5.881f+.247f*I-At;
        if(T>0)Play(CourtLocal::N(FString::Printf(TEXT("Foot%d"),(I+2)%6+1)),Cm(1.17-I*.165,5.272,1.301),
                    .063f+.024f*FMath::Sin(I*.17f),1.20f+.129f*(I%3),T);
    }
    for(int32 I=0;I<5;++I)
    {
        const float T=12.821f+I*.392f-At;
        if(T>0)Play(TEXT("Cloth"),Phone,.158f+I*.016f,1.434f+I*.114f,T);
    }
}

void ACourtPawn::HandleShift()
{
    const auto& S=Law.S;
    const auto& Q=S.N;
    if(int32(Q.Serial)!=LastNotice)
    {
        LastNotice=int32(Q.Serial);
        const int32 M=int32(Q.NoticeNo);
        SpeakerAction(M,int32(Q.LastThing));
        if(M>0 && M!=67 && !(M==166&&Q.LastThing==77) && !(M==139&&Q.ReturnRotary))
        {
            const float Seconds=(M==42||M==93||M==97)?6.95f:(M>=108&&M<=111)?2.6f:
                (M==135||M==136||M==156||M==157||M==171||M==167||M==172)?6.125f:4.52f;
            Message(FString(UTF8_TO_TCHAR(SC::NightMessage(M))),Seconds);
        }
        if(!Q.Reply)WriteSave();
    }
    if(Q.Coda)
    {
        const int32 Change=FMath::RoundToInt(Q.Rotary*10)-FMath::RoundToInt(BeforeDial*10);
        if(Change && Q.FloorNo==1)
        {
            for(int32 I=0;I<FMath::Min(4,FMath::Abs(Change));++I)
                Play(TEXT("Tick"),Cm(.968,-3.598,.962),Change<0?.187f:.131f,Change<0?1.16f:1.352f,I*.043f);
        }
        BeforeDial=Q.Rotary;
        if(Q.Reply && Q.CodaWatch>=5.718f && Panel==EPanel::Walk)
        {
            Which=5;
            SaveTickets();ResetAudio();Menu(EPanel::Ending);
        }
        return;
    }
    if(Q.FloorNo==2 && Q.Watch && !Q.Choice)
    {
        const int32 StepNumber=FMath::FloorToInt(Q.WatchTimer/.796f);
        if(StepNumber!=LastFoot)
        {
            LastFoot=StepNumber;
            const float Tracker=6.321f-12.521f*Q.WatchTimer/12.4f;
            Play(CourtLocal::N(FString::Printf(TEXT("Foot%d"),StepNumber%6+1)),Cm(Tracker,.582,.068),
                .378f,.867f+.023f*(StepNumber%4));
            if(StepNumber==7||StepNumber==8)
            {
                Play(TEXT("Knock"),Cm(-.214,1.578,.098),.336f,.84f,.144f);
                Cue(TEXT("门外一把木尺贴地扫过"),2.68f);
            }
        }
    }
    if(Q.FloorNo==1 && CourtLocal::RoomAt(S)==5 && Q.Links==7 && !Q.Matched)
    {
        if(BeforeBeat>Q.Beat)BeforeBeat=-.02f;
        const bool Isolated=Q.CountBits(Q.Silenced)==2;
        const TCHAR* Track[]={TEXT("右路"),TEXT("中路"),TEXT("左路")};
        for(int32 I=0;I<3;++I)
        {
            if(Q.Bit(Q.Silenced,I))continue;
            const FVector Tape=Cm(2.731+.811*I,-2.761,1.344);
            auto MarkSound=[&](float T,FName Sample,float Amp,float Rate,const TCHAR* Words=nullptr)
            {
                if(BeforeBeat>=T || Q.Beat<T)return;
                Play(Sample,Tape,Amp,Rate);
                if(Words && Isolated)Cue(FString::Printf(TEXT("%s　·　%s"),Track[I],Words),1.78f);
            };
            auto Basin=[&](float T)
            {
                MarkSound(T,TEXT("Pipe2"),.199f,.769f,TEXT("一声脆响"));
                MarkSound(T+.282f,TEXT("Pipe0"),.238f,1.104f,TEXT("搪瓷缺了口，第二声发闷"));
                MarkSound(T+.64f,TEXT("Cloth"),.111f,.692f);
            };
            Basin(.57f);
            if(I!=Q.LiveTrack())Basin(4.37f);
            else
            {
                MarkSound(4.37f,TEXT("Knock"),.31f,.878f,TEXT("床沿，敲了一下"));
                MarkSound(4.625f,TEXT("Knock"),.286f,.911f,TEXT("又一下"));
                MarkSound(5.816f,TEXT("Knock"),.34f,.852f,TEXT("等了等，又一下"));
            }
        }
        BeforeBeat=Q.Beat;
    }
    else BeforeBeat=-.02f;
    NextRecording();
}

void ACourtPawn::SpeakerAction(int32 M,int32 K)
{
    const FVector NearEar=View->GetComponentLocation();
    const FVector Dial=Cm(.968,-3.598,.962);
    const FVector Receiver=Cm(.24,4.575,1.162);
    const FVector Window=Cm(-.271,5.139,1.729);
    const FVector Desk=Cm(-.343,-3.574,1.32);
    auto Ring=[this](FVector At)
    {
        for(int32 I=0;I<8;++I)Play(I%2?TEXT("Pipe2"):TEXT("Pipe1"),At,.124f,I%2?1.31f:1.64f,.14f+.067f*I);
    };
    if(M>=157)
    {
        const FVector Bell=Cm(2.713,.088,1.586),Behind=Cm(2.633,-.242,1.643);
        const FVector Tracer=Cm(2.616,-2.819,1.539),File=Cm(-1.11,2.677,1.13);
        if(M==157||M==158||M==159||M==170||M==174)
        {
            Play(TEXT("Latch"),Bell,.195f,.718f);Play(TEXT("Cloth"),Behind,.173f,.813f,.192f);
            if(M==170)
            {
                Play(TEXT("Foot1"),Cm(3.591,-1.664,.078),.118f,.981f,.549f);
                Play(TEXT("Foot3"),Cm(3.118,-.527,.068),.177f,.938f,1.305f);
                Play(TEXT("Tick"),Behind,.156f,.74f,2.265f);Cue(TEXT("门里　·　两步，停住"),2.63f);
            }
        }
        else if(M==171)
        {
            Play(TEXT("Cloth"),Bell,.283f,.84f);Play(TEXT("Latch"),Bell,.232f,1.068f,.251f);
            Cue(TEXT("门外　·　铜钩轻轻撞到木框"),3.45f);
        }
        else if(M==172||M==175)Play(TEXT("Cloth"),Bell,.174f,1.14f);
        else if(M==173){Play(TEXT("Cloth"),Cm(.51,5.009,1.613),.157f,1.084f);Play(TEXT("Tick"),Cm(.51,5.009,1.613),.114f,1.28f,.19f);}
        else if(M==169){Play(TEXT("Tick"),Bell,.199f,1.131f);Play(TEXT("Latch"),Bell,.169f,.698f,.211f);}
        else if(M==163){Play(TEXT("Close"),File,.23f,.863f);Play(TEXT("Cloth"),File,.153f,1.017f,.247f);}
        else if(M>=164&&M<=167)Play(TEXT("Cloth"),File,.12f,1.268f);
        else if(M==168)Play(TEXT("Cloth"),Tracer,.174f,1.093f);
        else
        {
            Play(M==160?TEXT("Cloth"):TEXT("Tick"),Tracer,.162f,M==161?1.032f:.956f);
            if(M==162){Play(TEXT("Latch"),Tracer,.208f,.761f,.18f);Cue(TEXT("三截铜片合成一声"),2.82f);}
        }
        return;
    }
    if(Law.S.N.Coda)
    {
        switch(M)
        {
        case 131:case 132:case 143:case 144:Play(TEXT("Cloth"),NearEar,.234f,.911f);break;
        case 138:Play(TEXT("Latch"),Cm(-.824,-3.635,.947),.274f,.84f);break;
        case 139:case 140:break;
        case 141:Ring(Dial);Play(TEXT("Close"),Dial,.277f,.918f,.971f);Play(TEXT("Cloth"),Dial,.114f,.77f,1.213f);break;
        case 142:for(int32 I=0;I<3;++I)Play(TEXT("Pipe1"),Dial,.191f,1.379f,I*.374f);break;
        case 145:Play(TEXT("Hinge"),Window,.325f,1.146f);break;
        case 146:Play(TEXT("Tick"),Window,.13f,.894f);Cue(TEXT("煤渣跑道上的鞋钉声"),2.381f);break;
        case 148:BeginRelayAudio(0);Play(TEXT("Tick"),Receiver,.235f,1.02f);Cue(TEXT("远处检录的人群"),5.33f);break;
        case 149:Cue(TEXT("脚步声从右往左跑过去"),4.949f);break;
        case 150:Cue(TEXT("掌声还在离自己很近的地方响"),5.643f);break;
        case 151:for(float T:{.07f,.287f,1.37f})Play(TEXT("Knock"),Receiver,.189f,1.16f,T);break;
        case 152:
            Play(TEXT("Tick"),Receiver,.33f,.893f);
            for(float T:{.507f,.732f,1.861f})Play(TEXT("Knock"),NearEar,.235f,.961f,T);
            Play(TEXT("Cloth"),NearEar,.112f,.818f,2.134f);Play(TEXT("Latch"),NearEar,.172f,.81f,4.218f);break;
        default:
            if(K>=5&&K<=7)Play(TEXT("Cloth"),Cm(2.69+(K-5)*.92,4.021,1.381),.177f,.942f);
            else Play(TEXT("Tick"),NearEar,.127f,.908f);
            break;
        }
        return;
    }
    if(K==45)
    {
        Play(TEXT("Knock"),Cm(-.67,-3.316,.626),.351f,.81f);
        if(M==89)for(int32 I=0;I<5;++I)Play(TEXT("Tick"),Cm(-.429,-3.112+.067*I,.046),.299f-I*.038f,1.217f-I*.046f,.278f+I*.115f);
    }
    else if(K>=2&&K<=4)
    {
        Play(CourtLocal::N(FString::Printf(TEXT("Pipe%d"),(K+1)%3)),Cm(-5.36+.67*(K-2),3.696,.943),.207f,.874f);
        if(M==114)Play(TEXT("Tick"),NearEar,.16f,1.22f,.241f);
    }
    else if(K==14||K==15)Play(K==14?TEXT("Cloth"):TEXT("Tick"),NearEar,.298f,.894f);
    else if(M==28){Play(TEXT("Wheel"),Cm(3.82,3.567,1.13),.48f,.868f);Play(TEXT("Foot6"),Cm(5.349,.763,.093),.362f,.952f,1.334f);}
    else if(M==31){Play(TEXT("Cloth"),Desk,.212f,.616f);Play(TEXT("Pipe0"),Desk,.337f,.74f,.552f);}
    else if(M==32){Play(TEXT("Wheel"),Desk,.236f,1.062f);Play(TEXT("Close"),Desk,.228f,.77f,.865f);}
    else if(M==33){Play(TEXT("Tick"),Desk,.267f,1.16f);Play(TEXT("Tick"),Desk,.292f,1.12f,.216f);Play(TEXT("Cloth"),Desk,.154f,1.34f,.371f);}
    else if(M==122||M==123)
    {
        Play(TEXT("Close"),Cm(-.307,1.864,.037),.377f,.716f);
        Play(TEXT("Chair"),Cm(-.246,1.577,.072),.436f,1.177f,.054f);
        HoldShake=Now;FlashUntil=Now+.228f;
    }
    else if(M==124)Ring(Cm(-.67,-2.171,.981));
    else if(M>=55&&M<=58){Ring(NearEar);Play(TEXT("Close"),NearEar,.245f,.78f,.722f);}
    else if(M==66)
    {
        Play(TEXT("Latch"),Cm(6.956,1.374,1.249),.411f,.81f,.381f);
        for(float T:{.722f,.923f,1.936f})Play(TEXT("Knock"),NearEar,.202f,.80f,T);
    }
    else if(M==72||M==73)
    {
        Play(TEXT("Latch"),NearEar,.297f,.836f);Play(TEXT("Cloth"),Cm(.135,-3.67,1.234),M==72?.112f:.286f,1.461f);
        if(M==73)for(int32 I=0;I<3;++I)Play(TEXT("Close"),Cm(-2.49+2.89*I,.53,.962),.45f,.786f+I*.064f,.551f+I*.478f);
    }
    else if(M==78)Play(TEXT("Chair"),Cm(-.424,4.66,.312),.298f,.773f);
    else if(M==77||M==79||M==80)Play(TEXT("Pipe1"),NearEar,.194f,.669f);
    else if(M==85)
    {
        const FVector Cot=Cm(-1.867,3.223,.623);
        Play(TEXT("Cloth"),Cot,.286f,.841f);Play(TEXT("Wheel"),Cot,.254f,1.016f,.243f);Play(TEXT("Knock"),Cot,.126f,.661f,1.45f);
        Cue(TEXT("声音从褥子底下冒了出来"),3.42f);
    }
    else if(M==84||M==86)Play(TEXT("Cloth"),NearEar,.214f,.819f);
    else if(M==119)Play(TEXT("Close"),NearEar,.261f,1.111f);
    else if(M==121)Play(TEXT("Wheel"),NearEar,.339f,.641f);
    else if(M==25||M==50||M==65||M==107)Play(TEXT("Latch"),NearEar,.289f,.608f);
    else if(K==27){Play(TEXT("Tick"),NearEar,.31f,.935f);Play(TEXT("Tick"),NearEar,.272f,1.248f,.163f);}
    else Play((K>=5&&K<=10)||K==35?TEXT("Cloth"):TEXT("Tick"),NearEar,.191f,.935f);
}
