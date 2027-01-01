#include "CourtPawn.h"
#include "CourtPrivate.h"
#include "Engine/Canvas.h"
#include "Engine/Font.h"

FString ACourtPawn::PageTitle() const
{
    const bool Back=FMath::Cos(FMath::DegreesToRadians(InspectYaw))*FMath::Cos(FMath::DegreesToRadians(InspectPitch))<0;
    if(PageID==SC::Statement&&Back)return TEXT("小禾来信");
    return FString(CourtLocal::Paper(PageID))+(Back?TEXT("　／　背面"):TEXT("　／　正面"));
}
FString ACourtPawn::Heading() const
{
    switch(Panel)
    {
    case EPanel::Cover:return TEXT("对 门 也 在 听");
    case EPanel::Log:return FString(TEXT("随身簿　／　"))+UTF8_TO_TCHAR(SC::NightChapter(Law.S.N));
    case EPanel::Filing:return TEXT("回执箱");
    case EPanel::Confirm:return TEXT("入箱前　／　")+FString(CourtLocal::Ending(Which));
    case EPanel::Pause:return TEXT("稍歇一会儿");
    case EPanel::Ending:return Which==5?TEXT("两张票"):CourtLocal::Ending(Which);
    case EPanel::Visit:
    {
        const TCHAR* Names[]={TEXT("三〇五　／　孙建军"),TEXT("三〇九　／　陶卫国"),TEXT("三一〇　／　胡兰香")};
        return Names[Visitor];
    }
    case EPanel::Lock:return TEXT("赵秉义　／　行李牌");
    case EPanel::Paper:return PageTitle();
    case EPanel::Failure:return TEXT("二舍　／　装配检查");
    default:return TEXT("");
    }
}
FString ACourtPawn::RowLabel(int32 Key) const
{
    auto On=[](bool B)->FString{return B?FString(TEXT("开")):FString(TEXT("关"));};
    switch(Panel)
    {
    case EPanel::Cover:
        if(Key==3)return TEXT("日光灯微闪　")+On(Flicker);
        if(Key==4)return TEXT("离开");
        if(Key==5)return StartLit?TEXT("屋灯　　留灯　　·　 L 切换"):TEXT("屋灯　　熄灯　　·　 L 切换");
        if(Key==7)return StartTorch?(BeamIndex==0?TEXT("手电　　近照　　·　 G 调焦"):BeamIndex==2?TEXT("手电　　远照　　·　 G 调焦"):TEXT("手电　　常用　　·　 G 调焦")):TEXT("手电　　关　　　·　 F 切换");
        if(Key==6)return RelayAvailable?TEXT("继续　／　两张票"):TEXT("十二月二十日　／　两张票");
        return Key==1?TEXT("接着查下去"):HasSave?TEXT("从头开始"):TEXT("走进三〇七");
    case EPanel::Log:case EPanel::Visit:return CourtLocal::Paper(Key);
    case EPanel::Pause:
        if(Key==1)return TEXT("继续");
        if(Key==2)return TEXT("日光灯微闪　")+On(Flicker);
        if(Key==3)return TEXT("呼吸与步态　")+On(Sway>.5f);
        if(Key==4)return TEXT("关键声音字幕　")+On(SoundCaptions);
        if(Key==5)return FString::Printf(TEXT("曝光补偿　%+.1f EV"),ExposureOffset);
        return Key==6?TEXT("回到标题"):TEXT("保存并离开");
    case EPanel::Filing:
    {
        const TCHAR* Items[]={TEXT(""),TEXT("原样交回“陆人到齐”"),TEXT("写上许禾的名字，由我担保"),TEXT("把证词、交接联和存根一起交上去"),TEXT("把三户的补签夹在小禾的信旁边")};
        FString Missing;
        if(!Law.Eligible(Key))
        {
            if(Key==2)Missing=TEXT("　·　缺暗号");
            if(Key==3)Missing=TEXT("　·　旁证不齐");
            if(Key==4)Missing=TEXT("　·　缺信或补签");
        }
        return FString(Items[Key])+Missing;
    }
    case EPanel::Confirm:return Key==1?TEXT("投进箱口"):TEXT("再想想");
    case EPanel::Ending:return Key==3?TEXT("三天后　／　赴约"):Key==1?TEXT("回到投递前"):TEXT("回到标题");
    default:return TEXT("");
    }
}

void ACourtHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* G=Cast<ACourtPawn>(GetOwningPawn());
    if(!G||!Canvas||!GEngine)return;
    using MenuType=ACourtPawn::EPanel;
    const MenuType Panel=G->Panel;
    const auto& S=G->Law.S;
    const auto& Q=S.N;
    const float W=Canvas->SizeX,H=Canvas->SizeY;
    const float U=FMath::Clamp(FMath::Min(W/1536.f,H/864.f),.4f,2.9f);
    UFont* Body=GEngine->GetMediumFont();
    if(!Body)return;
    float RefW=0,RefH=0;
    GetTextSize(TEXT("一"),RefW,RefH,Body,1.f);
    const FLinearColor Milk(.89f,.802f,.629f,1),Dim(.617f,.529f,.399f,1),Ink(.012f,.019f,.016f,.922f),Rust(.512f,.147f,.072f,1),Gray(.278f,.284f,.248f,1);
    auto Text=[&](const FString& Str,float X,float Y,float Pt,FLinearColor Color,bool Center=false)
    {
        float Scale=Pt*U/FMath::Max(RefH,10.f),TW=0,TH=0;
        GetTextSize(Str,TW,TH,Body,Scale);
        const float Width=Center?W*.928f:W-X-20*U;
        if(TW>Width){Scale*=Width/TW;TW=Width;}
        if(Center)X-=TW*.5f;
        DrawText(Str,FLinearColor(.013f,.009f,.007f,.84f),X+1.6f*U,Y+1.9f*U,Body,Scale);
        DrawText(Str,Color,X,Y,Body,Scale);
    };
    auto Mid=[&](const FString& Str,float Y,float Pt=24){Text(Str,W*.5f,H*Y,Pt,Milk,true);};
    if(Panel==MenuType::Walk)
    {
        if(!G->ShowControls)return;
        if(!G->Eye)
        {
            DrawRect(Milk,W*.5f-1.9f*U,H*.5f-1.9f*U,3.8f*U,3.8f*U);
            DrawRect(Rust,W*.033f,H*.05f,3*U,28*U);
            Text(G->Goal(),W*.048f,H*.051f,20,Milk);
            Text(FString(UTF8_TO_TCHAR(SC::NightChapter(Q))),W*.048f,H*.093f,15,Dim);
        }
        if(G->Now<G->MessageUntil)Mid(G->Toast,.169f,22);
        if(S.Grip)
        {
            FString Hint;
            if(S.Grip==1||S.Grip==2||S.Grip==8)
            {
                const float Degrees=S.Grip==1?S.AngleA:S.Grip==2?S.AngleB:S.AngleC;
                Hint=Degrees<12?FString::Printf(TEXT("门缝  %.0f 毫米"),878*FMath::Sin(Degrees*SC::FHouse::Deg)):FString::Printf(TEXT("%.1f°"),Degrees);
                Hint+=G->GripSign>0?TEXT("　　下拉开门　上推合门"):TEXT("　　上推开门　下拉合门");
                if(S.Bump>0)Hint=TEXT("门被挡住了，退半步再拉。");
            }
            else if(S.Grip>=13)
            {
                const int32 K=int32(S.Grip)-13;
                const auto Station=Q.View(K);
                const float Done=SC::Limit(G->Law.S.N.Control(K));
                const TCHAR* Drag[]={TEXT("松手"),TEXT("向上推"),TEXT("往下拉"),TEXT("向右拖"),TEXT("向左拖")};
                Hint=FString::Printf(TEXT("%s　　%.0f %%"),Drag[FMath::Clamp(int32(Station.Axis),0,4)],Done*100);
                float MarkAt=-1;
                if(K>=20&&K<=22)
                {
                    MarkAt=Q.TargetDial(K-20);
                    Hint=Q.GaugeFit(K-20)?TEXT("压住白线，松手"):TEXT("横拖指针，对准小白线");
                }
                if(K==71&&Done>.925f)Hint=TEXT("松手，看看门里");
                if(K>=72&&K<=74)
                {
                    MarkAt=SC::FNights::TargetFish(K-72);
                    Hint=Q.FishFit(K-72)?TEXT("红线接上了，松手"):Done<MarkAt?TEXT("向上推，让鱼身平齐"):TEXT("向下拉，让鱼身平齐");
                }
                if(K==76)Hint=Q.FishStage>=6?TEXT("拓好了，松手拿纸"):Q.Stamp?TEXT("松手，再换方向"):Q.FishStage==4?TEXT("向左慢拖　·　铅笔侧锋"):TEXT("向右慢拖　·　铅笔侧锋");
                if(K==28)Hint=Q.ClearSlide()?TEXT("焦点清楚了，松手"):TEXT("慢慢左右转，调出清楚的画面");
                if(K==64)
                {
                    const int32 Digit=FMath::RoundToInt(Done*10);
                    Hint=Digit?FString::Printf(TEXT("拨到 %d　·　松手回盘"),Digit%10):TEXT("向右慢拖 · 松手自动回盘");
                }
                if(K==68){MarkAt=.689f;Hint=Q.MikeClear()?TEXT("跑道很清楚了，松手"):TEXT("左右慢转，听清脚步声");}
                DrawRect(Ink,W*.5f-163*U,H*.633f,326*U,10*U);
                DrawRect(Rust,W*.5f-160*U,H*.633f+2*U,320*U*Done,6*U);
                if(MarkAt>=0)DrawRect(Milk,W*.5f+(320*MarkAt-161)*U,H*.633f-4*U,3*U,18*U);
            }
            else
            {
                const float P[]={0,0,0,S.Curtain,S.WheelTurn,S.Drawer,S.Valve,S.Hatch,0,S.Lid,S.CardPos[0],S.CardPos[1],S.CardPos[2]};
                const TCHAR* Names[]={TEXT(""),TEXT(""),TEXT(""),TEXT("向左拨开"),TEXT("向下倒转"),TEXT("下拉抽屉"),TEXT("向右拧紧"),TEXT("向上掀开"),TEXT(""),TEXT("向上掀开"),TEXT("下拉回条"),TEXT("下拉回条"),TEXT("下拉回条")};
                Hint=FString::Printf(TEXT("%s　　%.0f %%"),Names[int32(S.Grip)],P[int32(S.Grip)]*100);
            }
            Mid(Hint,.594f,22);
        }
        else if(G->Eye)Mid(TEXT("猫眼　·　松开返回"),.653f,21);
        else if(!G->Focus.Hint.IsEmpty())Mid(G->Focus.Hint,.594f,22);
        if(Q.Coda&&Q.FloorNo==1&&Q.Test&&Q.Prefix)
            Mid(FString::Printf(TEXT("拨号　%01d　%s"),int32(Q.Prefix)%10,Q.Connected?TEXT("7　　已接通"):TEXT("·")),.68f,20);
        if(Q.Tray)
        {
            const TCHAR* Meals[]={TEXT(""),TEXT("红扣"),TEXT("玻璃球"),TEXT("蓝布角")};
            Mid(FString(TEXT("手里　"))+Meals[FMath::Clamp(int32(Q.Tray),1,3)]+TEXT("饭盒"),.69f,20);
        }
        if(!Q.Coda&&Q.FloorNo==1&&CourtLocal::RoomAt(S)==5&&Q.Links==7&&!Q.Matched)
        {
            FString Tape;
            const TCHAR* Tracks[]={TEXT("左"),TEXT("中"),TEXT("右")};
            for(int32 I=0;I<3;++I)
            {
                Tape+=Tracks[I];
                Tape+=Q.Bit(Q.Silenced,2-I)?TEXT(" 停"):TEXT(" 听");
                Tape+=Q.Bit(Q.Live,2-I)?TEXT(" ✓　"):TEXT("　　");
            }
            Mid(Tape,.688f,20);
        }
        if(Q.Knocks&&!Q.Rolled)Mid(Q.Knocks==1?TEXT("●　○　　　○"):TEXT("●　●　　　○"),.671f,19);
        if(S.BeatCount)Mid(S.BeatCount==1?TEXT("●　○　　　○"):TEXT("●　●　　　○"),.647f,19);
        if(Q.FloorNo==3&&S.Valve==1&&S.Y>1.55&&S.X<-3.03&&!S.WaterDone)
            Mid(FString::Printf(TEXT("%s　%d / 5"),G->Beat>=0?TEXT("听"):TEXT("敲"),G->Beat>=0?G->Beat:int32(S.PipeStep)),.699f,19);
        if(G->SoundCaptions&&G->Now<G->NoiseUntil)Mid(TEXT("〔 ")+G->Noise+TEXT(" 〕"),.79f,20);
        if(!G->Caption.IsEmpty())
        {
            DrawRect(Ink,W*.21f,H*.855f,W*.58f,49*U);
            Mid(G->Caption,.864f,25);
        }
        if(!G->Eye)Text(TEXT("WASD 移动　Shift 轻步　C 蹲下　F 手电　滚轮调焦　L 拉灯　Tab 随身簿　H 提示　Q 隐藏　P 暂停"),W*.035f,H*.949f,16,Dim);
        return;
    }
    if(Panel==MenuType::Resolving)
    {
        float T=G->Clock-G->CutTime;
        const float Fade=SC::Ease((T-3.41f)/2.3f);
        DrawRect(FLinearColor(.007f,.011f,.009f,Fade*.818f),0,0,W,H);
        if((G->Which==3&&T>3.5f)||(G->Which==4&&T>2.31f))Mid(TEXT("这回，齐了。"),.841f);
        return;
    }
    if(Panel==MenuType::Paper||Panel==MenuType::Lock)
    {
        DrawRect(Ink,0,0,W,H*.132f);
        DrawRect(Ink,0,H*.875f,W,H*.125f);
        Mid(G->Heading(),.044f,28);
        if(Panel==MenuType::Paper)
        {
            if(G->PageID==SC::Cassette)
            {
                const bool Turned=FMath::Cos(FMath::DegreesToRadians(G->InspectYaw))*FMath::Cos(FMath::DegreesToRadians(G->InspectPitch))<-.52f;
                Mid(!Turned?TEXT("A 面　·　翻到背面看看"):S.HalfYear?TEXT("B 面　·　她把“半”字挤在了格子外头。"):G->Flash?TEXT("B 面　·　照一会儿标签右边的擦痕"):TEXT("B 面　·　左右侧转借光，或按 F 打手电"),.092f,18);
                Mid(TEXT("拖动或左右键旋转　·　F 手电　·　滚轮缩放　·　空格翻面　·　回车收好"),.914f,20);
            }
            else Mid(TEXT("左键拖动旋转　·　滚轮缩放　·　空格翻面　·　回车收好"),.914f,21);
        }
        else
        {
            Mid(G->DialReady?TEXT("嗒。锁舌弹开了。"):TEXT("头一位　家里几口人　　后两位　分房排第几"),.17f,24);
            Mid(FString::Printf(TEXT("第 %d 轮　　%d　%d　%d"),G->Which+1,int32(S.DigitA),int32(S.DigitB),int32(S.DigitC)),.77f);
            Mid(TEXT("1 / 2 / 3 顺拨　·　Q / W / E 逆拨　·　左右选择　·　滚轮拨动　·　回车起身"),.916f,20);
        }
        return;
    }

    const bool Title=Panel==MenuType::Cover;
    const float Width=Title?W*.525f:FMath::Min(W*.938f,1008*U);
    const float X=Title?0:(W-Width)*.5f;
    const float Left=X+Width*.087f;
    DrawRect(FLinearColor(.004f,.007f,.006f,Title?.091f:.49f),0,0,W,H);
    DrawRect(Ink,X,Title?0:H*.041f,Width,Title?H:H*.918f);
    auto Line=[&](const FString& Str,float Y,float Pt=22){Text(Str,Left,H*Y,Pt,Milk);};
    DrawRect(Rust,Left,H*.11f,42*U,3*U);
    Text(TEXT("北 岭 量 具 厂　　 /　　 家 属 二 舍"),Left+63*U,H*.096f,18,Dim);
    Line(G->Heading(),Title?.184f:.15f,Title?59:38);
    float Y0=.382f;
    if(Title)
    {
        Line(TEXT("北岭家属院　　／　　一九八七年十二月十七日"),.315f,22);
        Line(TEXT("母亲住院了。她让我回三〇七，"),.407f);
        Line(TEXT("替她交一张迟了六年的回执。"),.454f);
        Y0=.551f;
    }
    if(Panel==MenuType::Log)
    {
        if(Q.FloorNo==3)
        {
            Line(TEXT("西　 水房　310　308　306　候补表　东"),.237f,19);
            Line(TEXT("　　 305　　　　307　309　　红箱　东梯"),.274f,19);
        }
        else if(Q.FloorNo==2)
        {
            Line(TEXT("西　 灶间　　　208 借铺　　206 缝补　　东"),.237f,19);
            Line(TEXT("　　　　　　　207 值夜　　209 自习　　 东梯"),.274f,19);
        }
        else
        {
            Line(TEXT("西　 锅炉房　　108 油印　　106 活动　　东"),.237f,19);
            Line(TEXT("　　　　　　　107 总机　　109 监听　　 东梯"),.274f,19);
        }
        Line(G->Goal(),.327f,19);
        if(!G->Rows.Num())Line(Q.Coda?TEXT("小禾把两张票留在了二〇九。"):TEXT("还没有带走单据。转身找蓝布帘。"),.46f,22);
        const FString Extra=UTF8_TO_TCHAR(SC::FishHint(Q));
        if(!Extra.IsEmpty()&&(Q.FishStage||G->Law.Has(SC::Slip)||Q.FloorNo<3)&&!Q.Relay)
            Line(FString(TEXT("纸鱼　·　"))+Extra,.367f,17);
        Y0=.423f;
    }
    if(Panel==MenuType::Visit)
    {
        const TCHAR* Speech[]={TEXT("“谁能证明许家娘儿俩是哪年走的？”"),TEXT("“厂里的表我不信。让老赵亲笔写下来。”"),TEXT("“给我看送她来的人的交接联。我补名字。”")};
        Line(Speech[G->Visitor],.251f,24);
        Line(TEXT("选一份给门里的人看，原件会还给你。"),.316f,19);
        Y0=.409f;
    }
    if(Panel==MenuType::Filing){Line(TEXT("在册六人。可那晚，一共下来了几个人？"),.263f);Line(G->Goal(),.322f,19);Y0=.43f;}
    if(Panel==MenuType::Confirm){Line(TEXT("投递后，仍可从入箱前继续调查。"),.31f);Y0=.48f;}
    if(Panel==MenuType::Pause){Line(G->Goal(),.256f,21);Line(TEXT("左键拖抓，右键靠近或看猫眼。拿起纸张后按空格翻面。"),.302f,19);Y0=.387f;}
    if(Panel==MenuType::Failure){Line(G->Failure,.36f,23);return;}
    if(Panel==MenuType::Ending)
    {
        if(G->Which==5)
        {
            const TCHAR* After[]={TEXT(""),TEXT("我交回的旧表上还是只有六个人。"),TEXT("写了第七个名字的原件还在复核。"),
                TEXT("赵师傅进场时把工作帽捏在手里。第十七号还得接着排。"),TEXT("三张回条贴在值班桌的玻璃底下。谁住三〇八，还得等开会。")};
            Line(After[FMath::Clamp(int32(Q.Coda),1,4)],.249f,20);
            Line(Q.Privacy==1?TEXT("红扣自己缝的四个字，第二年还在。"):TEXT("红扣挑掉的小名，留下了七对细针眼。"),.304f,20);
            if(S.HalfYear)Line(TEXT("我在号码布背面写下“十三”。她接过铅笔，照旧把“半”挤在了格子外头。"),.352f,18);
            Line(TEXT("“唐姨在哪一排？”　我指了指二〇八的窗户。"),.402f);
            Line(TEXT("小禾跑过终点，又折回来，朝那一扇窗鞠了个躬。"),.462f);
            Line(TEXT("胡大夫说，她替妈举了半天听筒。"),.54f);
            Line(TEXT("妈的两只手，都用来鼓掌了。"),.601f);
        }
        else if(G->Which==1)
        {
            Line(TEXT("盖章声响了六次。值班室关了灯。"),.31f);
            Line(TEXT("走下十二级台阶，又看见门边那个“叁”字。"),.383f);
            Line(TEXT("水管里，传来第七下。"),.456f);
        }
        else if(G->Which==2)
        {
            Line(TEXT("我在六个人底下，补上了许禾。"),.31f);
            Line(TEXT("房管组在母亲的签名旁写了“待复核”。"),.383f);
            Line(TEXT("楼下有人把她的暖瓶送了上来。没人肯进门。"),.456f);
        }
        else if(G->Which==3)
        {
            Line(TEXT("赵师傅那张纸，夹在母亲的签名下面。"),.31f);
            Line(TEXT("“我排十七。该我的我等。抱出来的那个，得算。”"),.383f);
            Line(G->Law.Has(SC::Letter)?TEXT("我想起小禾信上那句“现在我敢大声答到了”。"):TEXT("天快亮时，母亲的磁带转到了头。"),.456f);
        }
        else
        {
            Line(TEXT("三〇五交出了钥匙。三〇九没撤那张复查条。"),.31f);
            Line(TEXT("胡大夫在“未报”两个字上画了两道。"),.383f);
            Line(TEXT("谁住进三〇八，天亮还得再议。"),.456f);
            Line(TEXT("我下到二楼，听见楼上有人在教孩子敲门。"),.529f);
        }
        if(G->Which!=5)
        {
            Line(Q.Choice==1?TEXT("木尺只带走一双鞋的印子。"):TEXT("值班员的本子上多了三道竖杠。"),.589f,19);
            Line(Q.Privacy==1?TEXT("三条枕巾留在缝补间。"):TEXT("第二天，院里已经有人喊出了那三个外号。"),.63f,19);
        }
        if(Q.FishStage==11)
            Line(G->Which==5?TEXT("换棒区举起一条红纸鱼。窗台上的那条也抬了头。"):TEXT("我下楼的时候，三〇九门口的纸鱼还举着。"),.665f,17);
        Y0=.717f;
    }
    const float Gap=FMath::Min(.068f,(.876f-Y0)/FMath::Max(1,G->Rows.Num()));
    for(int32 I=0;I<G->Rows.Num();++I)
    {
        const int32 Key=G->Rows[I];
        const float Y=(Y0+Gap*I)*H;
        const bool Active=G->Option==I;
        const bool Known=Panel!=MenuType::Filing||G->Law.Eligible(Key);
        if(Active){DrawRect(FLinearColor(.136f,.115f,.078f,.91f),Left-16*U,Y-5*U,Width*.841f,H*Gap*.922f);DrawRect(Rust,Left-16*U,Y-5*U,4*U,H*Gap*.922f);}
        Text(FString::Printf(TEXT("%02d"),I+1),Left,Y+1.2f*U,17,Dim);
        Text(G->RowLabel(Key),Left+63*U,Y,23,Known?(Active?Milk:Dim):Gray);
    }
    Text(Title?TEXT("↑ ↓ 选择　　 回车确认　　 建议佩戴耳机"):TEXT("↑ ↓ 选择　　 回车确认　　 P 返回"),Left,H*.896f,17,Dim);
}
