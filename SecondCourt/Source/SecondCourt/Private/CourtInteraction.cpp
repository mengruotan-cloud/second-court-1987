#include "CourtPawn.h"
#include "CourtPrivate.h"
#include "InputCoreTypes.h"

using CourtLocal::Cm;
using CourtLocal::Near;
using CourtLocal::N;

void ACourtPawn::Aim()
{
    Focus=FHit{};
    const auto& S=Law.S;
    if(Eye||S.Grip||S.Posted)return;
    const FVector A=View->GetComponentLocation(),B=View->GetForwardVector();
    const FVector P(A.Y*.01,A.X*.01,A.Z*.01),D(B.Y,B.X,B.Z);
    float Best=100;
    auto Test=[&](EAct Action,int32 Id,FVector Location,FVector Size,float Reach,const FString& Hint,float Bias=0.f)
    {
        const FVector DP=(P-Location)/Size,Dir=D/Size;
        const float Distance=float(-FVector::DotProduct(DP,Dir)/Dir.SizeSquared());
        if(Distance<.012f||Distance>Reach)return;
        const float Cross=float((DP+Dir*Distance).SizeSquared());
        const float Score=Distance+Cross*.18f-Bias;
        if(Cross<=1 && Score<Best){Best=Score;Focus={Action,Id,Distance,Hint};}
    };
    struct FLightPull {float X,Y;int32 Section;};
    static constexpr FLightPull Third[]={{.652f,-.224f,4},{-.689f,.058f,0},{.41f,1.433f,0},{-1.065f,1.734f,2},
        {4.223f,.052f,0},{-3.726f,1.433f,0},{5.967f,1.441f,0},{3.674f,1.735f,3},{-3.802f,1.734f,1}};
    static constexpr FLightPull Lower[]={{.68f,-.23f,4},{-.81f,.055f,0},{.411f,1.44f,0},{-1.038f,1.728f,2},
        {4.328f,.058f,0},{-3.726f,1.444f,0},{5.97f,1.44f,0},{4.018f,1.732f,3},{-3.72f,1.737f,1},{4.295f,-.229f,5}};
    auto Cord=[&](const FLightPull& Source)
    {
        if(Source.Section!=CourtLocal::RoomAt(S))return;
        const bool bOn=(LightBits&(1<<CourtLocal::LightIndex(int32(S.N.FloorNo),Source.Section)))!=0;
        Test(EAct::Light,Source.Section,{Source.X,Source.Y,1.522},{.115,.107,.356},1.52f,
            bOn?TEXT("拉绳关灯"):TEXT("拉绳开灯"),.105f);
    };
    if(S.N.FloorNo==3){for(const auto& L:Third)Cord(L);}
    else {for(const auto& L:Lower)Cord(L);}
    const int32 Hit=S.N.Reach(float(P.X),float(P.Y),float(P.Z),float(D.X),float(D.Y),float(D.Z));
    if(Hit>=0&&((Hit!=SC::FNights::Find2&&Hit!=SC::FNights::Ask)||S.Curtain>=.68f))
    {
        const auto Point=S.N.View(Hit);
        const TCHAR* Actions[]={TEXT("左键　"),TEXT("按住向上拖　"),TEXT("按住向下拉　"),TEXT("按住右拖　"),TEXT("按住左拖　")};
        const float Distance=float((FVector(Point.X,Point.Y,Point.Z)-P).Size());
        Focus={EAct::Station,Hit,Distance,FString(Hit>=72&&Hit<=74?TEXT("按住上下拖　"):Actions[Point.Axis])+UTF8_TO_TCHAR(Point.Verb)};
        return;
    }
    if(S.N.FloorNo<3)return;
    auto Door=[&](int32 Id,float HX,float HY,float Degrees)
    {
        double Angle=FMath::DegreesToRadians(double(Degrees));
        const FVector V(FMath::Cos(Angle),FMath::Sin(Angle),0),W(-V.Y,V.X,0),H(HX,HY,0);
        const double Div=FVector::DotProduct(W,D);
        if(FMath::Abs(Div)<.0001)return;
        const float Dst=float((FVector::DotProduct(W,H-P)+(Id==1?.021:-.021))/Div);
        FVector I=P+D*Dst-H;
        const double U=FVector::DotProduct(V,I);
        if(Dst<.01||Dst>1.87||U<-.035||U>.908||I.Z<.018||I.Z>2.06||Dst>=Best)return;
        Best=Dst;
        const auto Handle=Law.Handle(Id);
        const bool bClose=Near(S,Handle.X,Handle.Y,.665f);
        const bool bInside=Id==1?S.Y<-.085f:S.Y>1.585f;
        if(Id==2&&!S.CanEnter)
        {
            Focus={EAct::Knock,Id,Dst,S.HoldOpen?TEXT("等脚步退开"):TEXT("左键　敲三〇八")};
            return;
        }
        FString Hint=bClose?(bInside?TEXT("抓住门　下拉开门　上推合门"):TEXT("抓住门　上推开门　下拉合门")):TEXT("靠近门把手");
        if(Id==1&&S.Y<0&&S.AngleA<1.15f&&Near(S,0,-.17f,1.08f))Hint+=TEXT("　　右键　猫眼");
        Focus={EAct::Handle,Id,Dst,Hint};
    };
    if(S.X>-1.41&&S.X<1.51&&S.Y<1.164)Door(1,-.439f,-.18f,-S.AngleA);
    if(S.X>-1.97&&S.X<1.08&&S.Y>-.035)Door(2,-.759f,1.68f,S.AngleB);
    if(S.X>1.75&&S.X<4.89&&S.Y>-.035)Door(3,2.501f,1.68f,S.AngleC);
    if(S.Y<-.164&&S.X<2.05)
    {
        Test(EAct::Deck,0,{1.175,-.634,1.005},{.302,.175,.21},1.82f,Law.Has(SC::Cassette)?TEXT("放入西组磁带"):TEXT("重听母亲的留言"),.041f);
        Test(EAct::Inspect,21,{1.23,-.218,1.616},{.229,.119,.33},1.73f,TEXT("看日历"));
        if(S.Y<-1.152)
        {
            const double E=.37-2.12*(1-.855*S.Curtain);
            Test(EAct::Pull,SC::Cloth,{(E+.37)*.5,-3.085,1.186},{(.37-E)*.618,.165,1.4},1.77f,TEXT("向左拨开蓝印花帘"));
            if(S.Curtain>.47&&!Law.Has(SC::Slip))Test(EAct::Inspect,SC::Slip,{-.652,-3.457,.807},{.317,.318,.212},2.04f,TEXT("拿起借住单"),.241f);
            if(S.Curtain>.46)Test(EAct::Bed,0,{-1.14,-3.21,.08},{.252,.254,.149},1.88f,TEXT("看床下"));
        }
    }
    if(S.Y>1.607&&S.X>-2.23&&S.X<1.7)
    {
        if(S.WheelTurn<1)Test(EAct::Pull,SC::Wheel,{-.316,4.331,1.034},{.389,.316,.269},2.05f,TEXT("向下倒转飞轮"));
        if(S.Drawer>.675&&!Law.Has(SC::Cassette))Test(EAct::Tape,0,{-.256,4.27-.322*S.Drawer,.622},{.214,.238,.194},1.989f,TEXT("拿起磁带"),.343f);
        Test(EAct::Pull,SC::PullOut,{-.241,4.136-.324*S.Drawer,.666},{.242,.254,.154},1.944f,TEXT("下拉抽屉"));
        Test(EAct::Inspect,SC::Transfer,{.726,4.748,.796},{.277,.274,.24},1.953f,TEXT("看调动存根"),.138f);
        Test(EAct::Sit,0,{-1.258,3.481,.61},{.256,.21,.37},1.68f,TEXT("晃动空椅"));
    }
    if(S.Y>1.61&&S.X>1.979&&S.X<5.405)
    {
        Test(EAct::Screen,0,{3.985,4.329,1.001},{.387,.244,.27},1.76f,S.TVOff?TEXT("打开电视"):TEXT("关掉电视"));
        Test(EAct::Bowls,0,{4.178,1.954,.697},{.513,.284,.201},1.57f,TEXT("数碗筷"));
        if(!S.CaseOpen)
        {
            Test(EAct::Suitcase,0,{2.937,4.237,.957},{.465,.284,.25},1.77f,TEXT("俯身查看三轮锁"));
            Test(EAct::Inspect,SC::Luggage,{2.94,4.40,1.094},{.192,.151,.094},1.89f,TEXT("查看行李牌"),.297f);
        }
        else
        {
            if(S.Lid>.552&&!Law.Has(SC::Statement))Test(EAct::Inspect,SC::Statement,{2.938,4.424,.969},{.29,.286,.194},1.96f,TEXT("拿起赵师傅的证词"),.467f);
            const double T=S.Lid*1.487;
            Test(EAct::Pull,SC::Cover,{2.94,4.70-.359*FMath::Cos(T)+.066*FMath::Sin(T),.947+.359*FMath::Sin(T)+.066*FMath::Cos(T)},{.438,.267,.264},1.947f,TEXT("向上掀开箱盖"));
        }
    }
    if(S.Y>1.5&&S.X<-3)
    {
        Test(EAct::Water,0,{-4.695,3.593,1.318},{.202,.176,.201},2.32f,S.Valve>=1?TEXT("重听敲管声"):TEXT("向右拧紧总阀"),.216f);
        for(int32 I=0;I<3;++I)Test(EAct::Pipe,I,{-5.485+I*.79,3.93,1.43},{.207,.344,.93},2.57f,FString::Printf(TEXT("敲第 %d 根管子"),I+1));
    }
    if(S.Y>-.051&&S.Y<1.528)
    {
        Test(EAct::Inspect,SC::Note,{1.91,1.458,1.679},{.213,.123,.312},1.9f,TEXT("查看复核通知"));
        Test(EAct::Inspect,SC::Housing,{4.676,1.441,1.659},{.304,.121,.246},1.93f,TEXT("看分房候补表"));
        for(int I=0;I<3;++I)
        {
            const int32 Number=CourtLocal::Room[I];
            const double X=CourtLocal::X[I],Y=CourtLocal::Y[I];
            if(Law.Has(SC::SentA+I)&&!Law.Has(SC::Card305+I)&&S.CardPos[I]>.09f)
            {
                const double CY=(I==2?1.5:0)+(I==2?-1:1)*(-.149+.503*S.CardPos[I]);
                Test(EAct::Card,I,{X,CY,.033},{.279,.247,.201},2.088f,S.CardPos[I]>=.965f?TEXT("收好回条"):TEXT("向下抽出回条"),.183f);
            }
            Test(EAct::Talk,I,{X,Y,1.094},{.446,.084,.835},1.38f,FString::Printf(TEXT("轻敲　%d"),Number));
        }
    }
    if(S.X>5.268&&S.Y<1.52)
    {
        Test(EAct::File,0,{6.66,1.229,1.301},{.464,.207,.546},2.055f,TEXT("向红箱投递回执"));
        if(!Law.Has(SC::Receipt))Test(EAct::Inspect,SC::Receipt,{7.617,1.11,.862},{.345,.319,.263},2.173f,TEXT("查看点名回执"),.063f);
        if(S.Hatch>.67&&!Law.Has(SC::Witness))Test(EAct::Inspect,SC::Witness,{7.634,1.421,1.328},{.256,.176,.222},1.978f,TEXT("拿出锅炉房交接联"),.28f);
        Test(EAct::Pull,SC::Hatch,{7.628,1.38,1.344},{.312,.213,.258},1.985f,TEXT("向上掀开铁盖"));
    }
}

void ACourtPawn::Grab(int32 Id)
{
    APlayerController* PC=Cast<APlayerController>(GetController());
    const bool Low=Crouch||(PC&&(PC->IsInputKeyDown(EKeys::LeftShift)||PC->IsInputKeyDown(EKeys::RightShift)));
    Law.Begin(Id,Low);
}

void ACourtPawn::MoveGrip(float DX,float DY)
{
    const int32 Id=int(Law.S.Grip);
    const float AX=FMath::Abs(DX),AY=FMath::Abs(DY);
    float Pull=0;
    if(Id>=13)
    {
        const int32 K=Id-13;
        const int32 Axis=Law.S.N.View(K).Axis;
        Pull=Axis==1?-DY:Axis==2?DY:Axis==3?DX:-DX;
        Law.Drag(Pull);
        if(FMath::Abs(Pull)>=.3f&&Now>=SoundCooldown)
        {
            SoundCooldown=Now+.215f;
            if(K!=64&&K!=68)
            {
                const auto A=Law.S.N.View(K);
                const FName Clip=K==38||K==25?TEXT("Wheel"):K==24||K==34?TEXT("Hinge"):
                    (K>=20&&K<=22)||K==28?TEXT("Tick"):TEXT("Cloth");
                Play(Clip,Cm(A.X,A.Y,A.Z),.137f,.967f);
            }
        }
        return;
    }
    switch(Id)
    {
    case SC::Home:case SC::Across:case SC::Third: Pull=AX>1.4f*AY?DX:GripSign*DY;break;
    case SC::Cloth:Pull=-DX;break;
    case SC::Wheel:Pull=AY>AX?DY:-DX;break;
    case SC::PullOut:Pull=AY>AX?DY:DX;break;
    case SC::TapValve:Pull=AX>AY?DX:DY;break;
    case SC::Hatch:case SC::Cover:Pull=-DY;break;
    default:Pull=DY;break;
    }
    Law.Drag(Pull);
    if(FMath::Abs(Pull)<.3||Now<SoundCooldown)return;
    SoundCooldown=Now+.215f;
    const FVector Here=View->GetComponentLocation();
    if(Id==SC::Wheel)Play(TEXT("Tick"),Cm(-.319,4.261,.946),.16f,.87f);
    if(Id==SC::Cloth||Id==SC::PullOut||Id>=SC::CardA)Play(TEXT("Cloth"),Here,.167f,.94f);
    if(Id==SC::TapValve||Id==SC::Cover)Play(TEXT("Hinge"),Here,.094f,.81f);
}

void ACourtPawn::Use()
{
    const auto& S=Law.S;
    if(Panel!=EPanel::Walk||S.Grip||S.Posted||Eye)return;
    Aim();
    const int32 I=Focus.Id;
    switch(Focus.Act)
    {
    case EAct::Handle:
    {
        const auto Handle=Law.Handle(I);
        if(!Near(S,Handle.X,Handle.Y,.665f)){Message(TEXT("再靠近一点把手。"),2);break;}
        GripSign=(I==1?S.Y<-.085f:S.Y>1.585f)?1:-1;
        Play(TEXT("Latch"),Cm(Handle.X,Handle.Y,.923),.25f,.936f);
        Grab(I==3?int(SC::Third):I);break;
    }
    case EAct::Knock:
    {
        const auto Handle=Law.Handle(2);
        if(!Near(S,Handle.X,Handle.Y,1.15f)){Message(TEXT("先走近门板。"));break;}
        if(S.HoldOpen)break;
        const int32 K=Law.Knock();
        if(K!=-2)Play(TEXT("Knock"),Cm(-.31,1.63,1.18),.49f,.987f);
        if(K==-3)Message(TEXT("没人应。看看蓝帘后那张纸的背面。"));
        if(K==-1)Cue(TEXT("刚才这下重算第一声"));
        if(K==2)Cue(TEXT("两声。停一停再敲。"));
        if(K==3){Message(TEXT("门闩在动。等脚步退回去。"));Play(TEXT("Latch"),CourtLocal::Knob(2),.29f,.91f,1.32f);}
        break;
    }
    case EAct::Light:ToggleCircuit(I);break;
    case EAct::Station:PlayStation(I);break;
    case EAct::Inspect:ShowPaper(I);break;
    case EAct::Tape:Play(TEXT("Tick"),Cm(-.256,3.948,.622),.36f);ShowPaper(SC::Cassette);break;
    case EAct::Deck:
    {
        const FName Track=Law.Has(SC::Cassette)?TEXT("MotherB"):TEXT("MotherA");
        if(Voice!=Track)Speak(Track);else Message(TEXT("磁带还在转。"),2);
        break;
    }
    case EAct::Pull:
        if(I==SC::PullOut&&!S.WheelTurn){Message(TEXT("一根红线缠住了抽屉，另一头系在飞轮上。"));break;}
        if(I==SC::Hatch&&!S.WaterDone){Play(TEXT("Latch"),Cm(7.61,1.35,1.35),.31f);Message(TEXT("柜后有一段铸铁管，一直通到水房。"));break;}
        Grab(I);break;
    case EAct::Water:if(S.Valve<1)Grab(SC::TapValve);else BeatPattern();break;
    case EAct::Pipe:HitPipe(I);break;
    case EAct::File:if(Law.Eligible(1))Menu(EPanel::Filing);else Message(Goal());break;
    case EAct::Sit:Play(TEXT("Chair"),Cm(-1.31,3.44,.45),.51f,.92f);Message(TEXT("空椅子还在晃。"));break;
    case EAct::Talk:Talk(I);break;
    case EAct::Card:
        if(Law.TakePaper(I))ShowPaper(SC::Card305+I);
        else Grab(SC::CardA+I);
        break;
    case EAct::Screen:Law.ToggleTV();break;
    case EAct::Bed:Crouch=true;Message(TEXT("小布鞋。鞋尖朝着墙。"));Play(TEXT("Cloth"),Cm(-.75,-3.52,.16),.19f);break;
    case EAct::Bowls:Message(TEXT("三副碗筷。靠门那只碗，用铜锔子钉着。"));Play(TEXT("Tick"),Cm(4.17,1.95,.739),.16f,1.41f);break;
    case EAct::Suitcase:Mark(SC::Luggage);Menu(EPanel::Lock);Which=0;DialReady=false;break;
    default:Message(Goal(),2.5f);break;
    }
}

void ACourtPawn::Talk(int32 I)
{
    const FVector Pos=Cm(CourtLocal::X[I],CourtLocal::Y[I],1.14);
    Play(TEXT("Knock"),Pos,.32f,.91f);
    Play(I==0?TEXT("Close"):I==1?TEXT("Tick"):TEXT("Pipe0"),Pos+FVector(I==2?74:-74,0,-9),.31f,I==1?1.31f:.841f,.59f);
    if(Law.Has(SC::Card305+I)){Message(TEXT("这户已经补签。"));return;}
    if(Law.Has(SC::SentA+I)){Message(TEXT("回条就在门下，退半步低头看。"));return;}
    if(!Law.Has(SC::Heard)||!Law.Has(SC::Receipt))
    {
        const TCHAR* Early[]={TEXT("纱门后有人问，许家到底哪年走的？"),TEXT("一摞碗碰了一下。门里的人说想看老赵的亲笔。"),TEXT("门里有人敲了一下水管，问起锅炉房的交接联。")};
        Message(Early[I]);return;
    }
    Visitor=I;
    Menu(EPanel::Visit);
}

void ACourtPawn::Respond(int32 Id)
{
    const int32 Result=Law.OfferPaper(Visitor,Id);
    Menu(EPanel::Walk);
    const FVector P=Cm(CourtLocal::X[Visitor],CourtLocal::Y[Visitor],.04);
    Play(TEXT("Cloth"),P,.19f,.87f);
    if(Result==1)
    {
        Play(TEXT("Tick"),P,.18f,.77f,.34f);
        Play(TEXT("Cloth"),P,.32f,.81f,1.09f);
        Message(TEXT("退半步，低头，对准回条向下拖。"));
        WriteSave();
    }
    else
    {
        const TCHAR* Wrong[]={TEXT("他没看落款，只问她们是哪年走的。"),TEXT("他只信老赵的亲笔。"),TEXT("她要看交班时炉房签的那一联。")};
        Message(Wrong[Visitor]);
    }
}
void ACourtPawn::Input(APlayerController* PC,float Delta)
{
    auto Down=[PC](const FKey& K){return PC->IsInputKeyDown(K);};
    auto Tap=[PC](const FKey& K){return PC->WasInputKeyJustPressed(K);};
    const auto& S=Law.S;
    const FKey Choice[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine};
    const FKey Rev[]={EKeys::Q,EKeys::W,EKeys::E};
    const bool Back=Tap(EKeys::Escape)||Tap(EKeys::P);
    float DX=0,DY=0;
    PC->GetInputMouseDelta(DX,DY);DY=-DY;
    const bool Left=Down(EKeys::LeftMouseButton);
    const bool Start=Tap(EKeys::LeftMouseButton)||Tap(EKeys::R);
    const bool Up=Tap(EKeys::Up)||Tap(EKeys::W);
    const bool Next=Tap(EKeys::Down)||Tap(EKeys::S);
    if(Panel==EPanel::Failure||Panel==EPanel::Resolving)return;
    if(Panel==EPanel::Paper)
    {
        if(Back||Tap(EKeys::Enter)||Tap(EKeys::Tab)||Tap(EKeys::R)){LeavePaper();return;}
        if(Tap(EKeys::SpaceBar)||Tap(EKeys::Q)){FlipTo=180.f*(1+FMath::RoundToInt(FlipTo/180.f));InspectPitch=0;}
        if(PageID==SC::Cassette&&Tap(EKeys::F))
        {
            Flash=!Flash;
            Play(TEXT("Tick"),View->GetComponentLocation(),.189f,1.31f);
            WriteSave();
        }
        if(Left){FlipTo+=DX*.47f;InspectPitch-=DY*.47f;}
        if(Down(EKeys::Left))FlipTo-=120*Delta;
        if(Down(EKeys::Right))FlipTo+=120*Delta;
        PaperZoom=SC::Limit(PaperZoom+(Tap(EKeys::MouseScrollUp)?.129f:0)-(Tap(EKeys::MouseScrollDown)?.129f:0),.58f,1.89f);
        return;
    }
    if(Panel==EPanel::Lock)
    {
        if(Back||Tap(EKeys::Enter)||Tap(EKeys::Tab)||(DialReady&&Clock>CutTime))
        {
            Menu(EPanel::Walk);WriteSave();
            Message(S.CaseOpen?TEXT("锁舌松了。向上掀开箱盖。"):TEXT("查看走廊的候补表。"));
            return;
        }
        if(DialReady)return;
        if(Tap(EKeys::Right))Which=(Which+1)%3;
        if(Tap(EKeys::Left))Which=(Which+2)%3;
        int32 Dir=0;
        for(int I=0;I<3;I++)
        {
            if(Tap(Choice[I])){Which=I;Dir=1;}
            if(Tap(Rev[I])){Which=I;Dir=-1;}
        }
        if(Tap(EKeys::MouseScrollUp)||Tap(EKeys::Up)||Tap(EKeys::LeftMouseButton))Dir=1;
        if(Tap(EKeys::MouseScrollDown)||Tap(EKeys::Down)||Tap(EKeys::RightMouseButton))Dir=-1;
        if(Dir)
        {
            Law.Dial(Which,Dir);
            Play(TEXT("Tick"),Cm(2.864+.073*Which,4.145,.89),.22f,.91f+Which*.116f);
            if(S.CaseOpen){CutTime=Clock+.719f;DialReady=true;Play(TEXT("Latch"),Cm(2.936,4.146,.89),.33f,.862f);}
        }
        return;
    }
    if(Panel!=EPanel::Walk)
    {
        if(Panel==EPanel::Cover)
        {
            if(Tap(EKeys::F)){StartTorch=!StartTorch;WriteSave(true);return;}
            if(StartTorch&&Tap(EKeys::G)){BeamIndex=(BeamIndex+1)%3;WriteSave(true);return;}
            if(Tap(EKeys::L)){StartLit=!StartLit;LightBits=StartLit?0x3FFFF:0;WriteSave(true);return;}
        }
        if(Back||(Tap(EKeys::Tab)&&Panel==EPanel::Log))
        {
            if(Panel==EPanel::Confirm)Menu(EPanel::Filing);
            else if(Panel==EPanel::Pause||Panel==EPanel::Visit||Panel==EPanel::Log||Panel==EPanel::Filing)Menu(EPanel::Walk);
            return;
        }
        if(!Rows.Num())return;
        if(Up||Tap(EKeys::MouseScrollUp))Option=(Option+Rows.Num()-1)%Rows.Num();
        if(Next||Tap(EKeys::MouseScrollDown))Option=(Option+1)%Rows.Num();
        for(int32 I=0;I<FMath::Min(Rows.Num(),9);I++)
            if(Tap(Choice[I])){Option=I;ConfirmSelection();return;}
        if(Tap(EKeys::Enter)||Tap(EKeys::LeftMouseButton))ConfirmSelection();
        return;
    }
    if(Back){WriteSave();Menu(EPanel::Pause);return;}
    if(Tap(EKeys::Tab)){Menu(EPanel::Log);return;}
    if(Tap(EKeys::C))Crouch=!Crouch;
    if(Tap(EKeys::F)){Flash=!Flash;Play(TEXT("Tick"),View->GetComponentLocation(),.185f,1.31f);Cue(Flash?TEXT("手电打开"):TEXT("手电关上"),1.4f);WriteSave();}
    if(Tap(EKeys::L))ToggleCircuit(CourtLocal::RoomAt(S));
    if(Flash&&!Eye&&!S.Grip&&(Tap(EKeys::G)||Tap(EKeys::MouseScrollUp)||Tap(EKeys::MouseScrollDown)))
    {
        const int32 Old=BeamIndex;
        BeamIndex=Tap(EKeys::G)?(BeamIndex+1)%3:FMath::Clamp(BeamIndex+(Tap(EKeys::MouseScrollUp)?1:-1),0,2);
        if(Old!=BeamIndex)
        {
            BeamTwist=BeamIndex>Old?1.f:-1.f;
            Play(TEXT("Tick"),View->GetComponentLocation(),.092f,.784f+BeamIndex*.086f);
            Cue(BeamIndex==0?TEXT("手电　·　近照　宽光"):BeamIndex==2?TEXT("手电　·　远照　窄光"):TEXT("手电　·　常用"),1.6f);
            WriteSave();
        }
    }
    if(Tap(EKeys::H))Message(S.N.FloorNo<3||S.N.IsFinal()?FString(UTF8_TO_TCHAR(SC::NightGoal(S.N,true))):Goal(),6);
    if(Tap(EKeys::Q))ShowControls=!ShowControls;
    if((Tap(EKeys::RightMouseButton)||Tap(EKeys::V))&&!S.Grip)
    {
        if(Focus.Act==EAct::Handle&&Focus.Id==1&&S.Y<0&&S.AngleA<1.15f&&Near(S,0,-.17f,1.08f))
        {
            Eye=true;GazeX=GazeY=0;Mark(SC::Eye);
        }
        else Focused=true;
    }
    if(!Down(EKeys::RightMouseButton)&&!Down(EKeys::V)){Eye=false;Focused=false;}
    if(S.Grip>0&&!Left&&!Down(EKeys::R))Law.Release();
    if(Start)Use();
    if(Panel!=EPanel::Walk)return;
    if(S.Grip)
    {
        MoveGrip(DX,DY);
        if(Down(EKeys::Right)||Down(EKeys::Up))Law.Drag(266*Delta);
        if(Down(EKeys::Left)||Down(EKeys::Down))Law.Drag(-266*Delta);
        if(Tap(EKeys::MouseScrollUp))Law.Drag(57);
        if(Tap(EKeys::MouseScrollDown))Law.Drag(-57);
    }
    else
    {
        DX+=(int(Down(EKeys::Right))-int(Down(EKeys::Left)))*Delta*673;
        DY+=(int(Down(EKeys::Down))-int(Down(EKeys::Up)))*Delta*531;
        const float Rate=(Focused?.0716f:.13464f)*LookSpeed;
        if(Eye){GazeX=SC::Limit(GazeX+DX*.12f,-30,30);GazeY=SC::Limit(GazeY-DY*.12f,-17.76f,22.35f);}
        else {TargetYaw+=DX*Rate;TargetPitch=SC::Limit(TargetPitch-DY*Rate,-79.53f,76.55f);}
    }
    if(S.N.FloorNo==3&&S.X<-3.02&&S.Y>1.55)
    {
        if(Tap(EKeys::SpaceBar))BeatPattern();
        for(int32 I=0;I<3;I++)if(Tap(Choice[I]))HitPipe(I);
    }
    else if(Tap(EKeys::SpaceBar)&&Focus.Act==EAct::Knock)Use();
}
