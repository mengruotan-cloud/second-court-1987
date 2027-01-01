#pragma once
// Included by HouseCore.h within namespace SecondCourt. All coordinates local to a storey.
// No allocator, STL, RTTI, ABI-dependent fields or variable timestep physics.
struct FNights {
    float FloorNo,Serial,NoticeNo,LastThing,Queued,Finished,Listen;
    float Net,Can[3],Washing[3],Bed[3],Tray,Delivered,ClockMask,ClockStep;
    float Watch,Choice,Blind,Search,Test,Line,Links;
    float Dial[3],Slide,Sharp,PrintHood,PrintTravel,Printed;
    float Live,Silenced,Beat,BeatMark,Matched,Letterbox,Mail,Privacy;
    float Undo,Revisit,Unwind,Found,Knocks,KnockWhen,Rolled,Bead;
    float Arrival,Lift,Rattle,Stamp,PowerCut,WatchTimer,CallSign,Wrong,Flags,LineTest;
    float Coda,PairGrip,Stubs,Rotary,ReturnRotary,Prefix,Connected,Places;
    float Shutters,MicPan,Relay,Reply,CodaWatch,Picked;
    // Optional visual call bell. The last ten floats are appended to preserve v9 save offsets.
    float FishStage,FishCord,FishAge,FishSlide[3],FishDraw,FishRub,FishKnot,FishSeen;
    static constexpr int Total=81;
    enum EStation {
        Duty=0,Screen=1,Pot0=2,Pot1=3,Pot2=4,Wash0=5,Wash1=6,Wash2=7,
        Cot0=8,Cot1=9,Cot2=10,Even0=11,Even1=12,Even2=13,Shade=14,Beacon=15,
        Phone=16,Line0=17,Line1=18,Line2=19,Gauge0=20,Gauge1=21,Gauge2=22,Call0=23,
        Hood=24,Roller=25,Call1=26,Frame=27,Focus=28,Call2=29,
        Bank0=30,Bank1=31,Bank2=32,ListenAgain=33,PostDoor=34,MailPiece=35,
        Local=36,PublicLine=37,Reverse=38,Put0=39,Put1=40,Put2=41,
        Find0=42,Find1=43,Find2=44,Ask=45,Marble=46,Notice2=47,Notice1=48,
        Board=49,Ticket=50,Spool=51,Blackboard=52,Roster2=53,WallCup=54,Seat=55,
        TicketStub=56,TimeCard=57,Window1=58,ClothPatch=59,Archive=60,Exchange=61,
        Pair=62,CheckPair=63,NumberPlate=64,PlaceA=65,PlaceB=66,
        Vent=67,Microphone=68,Patch=69,Headset=70,
        FishPull=71,FishLeft=72,FishMid=73,FishRight=74,FishFile=75,FishWax=76,
        FishPaper=77,FishTake=78,FishHang=79,FishLast=80
    };
    struct FTarget {float X,Y,Z,R,Reach; int Axis; const char* Verb;};
    // Positive travel is up (1), down (2), right (3), left (4). Zero indicates contact.
    static FTarget Spot(int id){
        static constexpr FTarget points[Total]={
          {-.56f,-3.64f,1.01f,.33f,1.96f,0,"值夜桌 · 放母亲录音的反面"},
          {-4.69f,3.87f,1.26f,.66f,2.1f,1,"掀起饭罩"},
          {-5.36f,3.76f,.97f,.248f,1.86f,1,"揭开左边的盖子"},
          {-4.69f,3.76f,.97f,.248f,1.86f,1,"揭开中间的盖子"},
          {-4.02f,3.76f,.97f,.248f,1.86f,1,"揭开右边的盖子"},
          {2.69f,4.01f,1.62f,.303f,1.85f,4,"拨开第一块枕巾"},
          {3.61f,4.01f,1.62f,.303f,1.85f,4,"拨开第二块枕巾"},
          {4.53f,4.01f,1.62f,.303f,1.85f,4,"拨开第三块枕巾"},
          {-1.66f,3.23f,.79f,.456f,1.91f,2,"扯开课桌上的棉套"},
          {-.32f,4.69f,.75f,.448f,1.94f,2,"扯开窗下行军床的棉套"},
          {1.10f,3.23f,.73f,.44f,1.96f,2,"扯开长凳上的棉套"},
          {-.308f,-3.974f,1.42f,.138f,1.84f,0,"拨下 蓝角 衣夹"},
          {.098f,-3.974f,1.42f,.138f,1.84f,0,"拨下 红扣 衣夹"},
          {.504f,-3.974f,1.42f,.138f,1.84f,0,"拨下 玻璃球 衣夹"},
          {-.32f,1.912f,1.258f,.439f,1.85f,3,"把门帘拉严 · 藏住铺位"},
          {.555f,1.81f,1.416f,.206f,1.86f,2,"拉亮门灯 · 让人看见"},
          {-.797f,-3.632f,1.034f,.232f,1.89f,0,"提起听筒 · 听值班录音"},
          {-.327f,-3.78f,1.31f,.154f,1.95f,0,"试接 一 号塞绳"},
          {.11f,-3.78f,1.31f,.154f,1.95f,0,"试接 二 号塞绳"},
          {.547f,-3.78f,1.31f,.154f,1.95f,0,"试接 三 号塞绳"},
          {-5.436f,3.724f,1.28f,.249f,2.04f,3,"调整左表 · 对准白线"},
          {-4.701f,3.724f,1.28f,.249f,2.04f,3,"调整中表 · 对准白线"},
          {-3.966f,3.724f,1.28f,.249f,2.04f,3,"调整右表 · 对准白线"},
          {-4.70f,3.657f,.817f,.155f,1.98f,0,"锅炉值班室 · 按下回铃"},
          {-.42f,4.436f,1.017f,.39f,1.93f,1,"抬起油印机的压纸框"},
          {.24f,4.283f,1.03f,.211f,1.92f,2,"匀速滚过蜡纸"},
          {-.989f,4.364f,1.037f,.163f,1.93f,0,"油印室 · 按下回铃"},
          {3.231f,3.346f,1.16f,.266f,1.82f,0,"往前推一张幻灯片"},
          {3.757f,3.543f,1.177f,.208f,1.89f,3,"慢慢调清镜头"},
          {4.216f,3.41f,.912f,.187f,1.93f,0,"活动室 · 按下回铃"},
          {2.731f,-2.956f,1.213f,.239f,1.86f,0,"按停或接回 右边的磁道"},
          {3.542f,-2.956f,1.213f,.239f,1.86f,0,"按停或接回 中间的磁道"},
          {4.353f,-2.956f,1.213f,.239f,1.86f,0,"按停或接回 左边的磁道"},
          {3.542f,-2.635f,.891f,.16f,1.83f,0,"重放三路 · 比对声音"},
          {6.956f,1.263f,1.28f,.361f,1.91f,2,"拉开门房的挂号格"},
          {6.956f,.988f,1.232f,.263f,1.86f,0,"拿出写给唐素琴的明信片"},
          {-.472f,-3.555f,.877f,.166f,1.92f,0,"只接听筒 · 保留两家的隐私"},
          {.55f,-3.555f,.877f,.172f,1.92f,0,"接上楼道喇叭 · 请全楼作证"},
          {.832f,-3.63f,1.016f,.241f,1.95f,4,"倒回值夜磁带"},
          {-1.64f,3.26f,.832f,.446f,1.95f,0,"把课桌边的饭盒倒扣"},
          {-.32f,4.536f,.771f,.447f,1.95f,0,"把窗下的饭盒倒扣"},
          {1.094f,3.26f,.786f,.431f,1.93f,0,"把长凳上的饭盒倒扣"},
          {4.676f,3.19f,.835f,.527f,1.91f,0,"看清上铺和下铺"},
          {-1.865f,3.218f,.691f,.452f,1.94f,1,"把许家旧床单推向枕边"},
          {-.685f,-3.469f,.802f,.473f,1.85f,0,"贴近帘后的加铺"},
          {-.674f,-3.235f,.665f,.524f,1.87f,0,"敲床沿 · 还用她的暗号"},
          {-.315f,-2.628f,.044f,.254f,1.60f,0,"拾起滚出来的玻璃球"},
          {6.928f,1.454f,1.526f,.412f,2.10f,0,"看二楼的轮值安排"},
          {5.891f,1.452f,1.59f,.305f,2.12f,0,"看总机试线规程"},
          {3.54f,-2.989f,1.538f,.458f,2.18f,0,"看孩子们的身高线"},
          {-.593f,4.254f,.874f,.244f,1.79f,0,"看刚印出来的留底"},
          {2.589f,-2.882f,.863f,.18f,1.73f,0,"翻看剪下的废带"},
          {3.56f,4.902f,1.581f,.693f,3.11f,0,"辨认放大的图像"},
          {-4.823f,.041f,1.487f,.341f,1.82f,0,"读灶间旧规矩"},
          {-5.637f,2.219f,.912f,.28f,1.86f,0,"摸摸还热着的缸子"},
          {4.191f,-2.062f,.512f,.318f,1.92f,0,"扶正被踢过去的板凳"},
          {2.685f,-2.074f,.849f,.228f,1.83f,0,"看压在玻璃下的两张入场券"},
          {-.99f,-3.586f,.879f,.184f,1.71f,0,"看看值班人留的针线"},
          {-5.36f,.037f,1.394f,.257f,1.83f,0,"从磨砂玻璃往里看"},
          {4.937f,2.892f,.934f,.297f,1.91f,0,"翻一翻待补的衣裳"},
          {-1.647f,3.22f,1.29f,.334f,1.95f,0,"查看一排没有名字的纸袋"},
          {1.738f,-2.26f,1.57f,.281f,1.89f,0,"看墙上褪色的接线图"},
          {2.685f,-2.074f,.849f,.291f,1.83f,2,"抽出两张家长入场券"},
          {2.866f,-2.074f,.849f,.29f,1.83f,0,"拿起两张票 · 看看背后"},
          {.968f,-3.593f,.931f,.221f,1.96f,3,"拨内线，松手回盘"},
          {-1.711f,3.246f,.879f,.423f,1.96f,0,"把第一张票别在课桌上"},
          {1.105f,3.219f,.829f,.417f,1.95f,0,"把第二张票别在长凳上"},
          {-.267f,5.126f,1.604f,.328f,2.19f,1,"推开气窗的挡板"},
          {-.528f,4.608f,1.158f,.267f,1.98f,3,"转动话筒，找到跑道的方向"},
          {.137f,4.555f,.89f,.233f,1.96f,0,"接上病房 · 让妈听现场"},
          {.252f,4.584f,1.092f,.296f,1.90f,0,"接起回音"},
          {2.712f,.112f,1.087f,.173f,1.55f,2,"拉动没有铃舌的门铃"},
          {2.832f,-2.818f,1.544f,.143f,2.21f,1,"上下推左侧的透光片"},
          {2.616f,-2.818f,1.544f,.143f,2.21f,1,"上下推中间的透光片"},
          {2.4f,-2.818f,1.544f,.143f,2.21f,1,"上下推右侧的透光片"},
          {-1.341f,2.677f,.949f,.163f,1.51f,2,"拉出贴纸鱼的木屉"},
          {-1.222f,2.677f,1.13f,.201f,1.54f,3,"拿铅笔侧锋横着拓印"},
          {-1.222f,2.677f,1.13f,.218f,1.55f,0,"拿起拓下来的申请联"},
          {2.616f,-2.802f,1.547f,.311f,2.08f,0,"从描图箱取出第二条鱼"},
          {2.703f,.091f,1.561f,.192f,1.56f,1,"将第二条鱼挂回铜钩"},
          {.504f,5.012f,1.603f,.185f,1.89f,0,"看看转播台上的纸鱼"}
        };
        return points[id>=0&&id<Total?id:0];
    }
    static bool Bit(float mask,int j){return j>=0&&j<23&&(int(mask)&(1<<j));}
    static void Set(float& mask,int j){if(j>=0&&j<23)mask=float(int(mask)|(1<<j));}
    static bool Inside(int no,float x,float y,float r){
        auto zone=[=](float a,float b){
            return (a>=-6.32f&&a<=8.29f&&b>=0&&b<=1.50f)||
            (a>=-1.87f&&a<=1.85f&&b>=-4.25f&&b<=-.169f)||
            (a>=-.527f&&a<=.527f&&b>=-.246f&&b<=.053f)||
            (a>=2.06f&&a<=5.214f&&b>=-3.42f&&b<=-.169f)||
            (a>=3.018f&&a<=4.072f&&b>=-.246f&&b<=.053f)||
            (a>=-2.22f&&a<=1.64f&&b>=1.669f&&b<=5.28f)||
            (a>=-.853f&&a<=.213f&&b>=1.45f&&b<=1.705f)||
            (a>=1.985f&&a<=5.404f&&b>=1.669f&&b<=5.085f)||
            (a>=2.546f&&a<=3.798f&&b>=1.45f&&b<=1.705f)||
            (a>=-6.32f&&a<=-3.04f&&b>=1.665f&&b<=4.48f)||
            (a>=-5.416f&&a<=-3.984f&&b>=1.48f&&b<=1.677f)||
            (a>=5.423f&&a<=6.578f&&b>=-2.42f&&b<=.10f)||
            (no==2&&a>=6.81f&&a<=8.23f&&b>=-2.766f&&b<=.10f);
        };
        if(!zone(x,y)||!zone(x+r,y)||!zone(x-r,y)||!zone(x,y+r)||!zone(x,y-r))return false;
        float q=r*.70710678f;
        if(!zone(x+q,y+q)||!zone(x+q,y-q)||!zone(x-q,y+q)||!zone(x-q,y-q))return false;
        auto block=[=](float a,float b,float c,float d){
            return SqDist(x,y,Limit(x,a,c),Limit(y,b,d))<r*r;
        };
        if(block(-1.366f,-4.18f,1.268f,-3.289f)||block(1.403f,-3.068f,1.832f,-1.36f)||
           block(-1.842f,-2.822f,-1.254f,-1.201f)||block(-1.836f,-.534f,-.769f,-.171f)||
           block(-6.244f,.008f,-5.733f,.451f)||block(-3.332f,.011f,-2.414f,.293f)||
           block(-2.861f,1.197f,-1.509f,1.50f)||block(.486f,1.131f,1.68f,1.505f)||
           block(1.222f,0,2.342f,.31f)||block(4.32f,1.18f,5.061f,1.504f)||
           block(6.338f,.852f,7.752f,1.50f)||block(8.03f,.252f,8.317f,1.333f)||
           block(-6.132f,3.41f,-3.237f,4.471f)||block(-6.29f,1.91f,-5.43f,3.134f)||
           block(-3.549f,2.026f,-3.045f,3.21f)||block(-2.207f,2.264f,-1.271f,4.176f)||
           block(4.753f,2.329f,5.396f,4.012f)||block(2.012f,2.352f,2.382f,3.782f))return false;
        if(no==2)return !block(-1.393f,4.21f,.792f,5.181f)&&!block(.684f,2.25f,1.623f,4.189f)&&
          !block(2.358f,3.931f,4.995f,5.068f)&&!block(2.108f,-3.286f,3.139f,-1.58f)&&
          !block(3.757f,-2.514f,4.69f,-1.626f)&&!block(4.663f,-3.336f,5.206f,-1.152f);
        return !block(-1.43f,3.984f,.751f,5.254f)&&!block(.962f,2.516f,1.61f,4.48f)&&
          !block(2.804f,3.133f,4.473f,3.932f)&&!block(2.456f,-3.421f,4.77f,-2.622f)&&
          !block(4.69f,-2.488f,5.203f,-.815f)&&!block(2.068f,-2.391f,2.485f,-.917f);
    }
    void Init(int seed){
        *this=FNights{};FloorNo=3;LastThing=-1;KnockWhen=-8;BeatMark=-1;
        Dial[0]=.11f;Dial[1]=.847f;Dial[2]=.232f;Sharp=.045f;CallSign=float(seed%6);ClearFish();
    }
    static float TargetFish(int i){return i==0?.243f:i==1?.731f:.381f;}
    bool FishFit(int i)const{return i>=0&&i<3&&FAbs(FishSlide[i]-TargetFish(i))<.071f;}
    float FishShift(int i)const{return i>=0&&i<3?(FishSlide[i]-TargetFish(i))*.317f:0;}
    void ClearFish(){
        FishSlide[0]=.851f;FishSlide[1]=.116f;FishSlide[2]=.903f;
        FishAge=8;
    }
    void CheckFish(){
        FishStage=float(int(Limit(FishStage,0,11)));Stamp=0;
        FishCord=Limit(FishCord);FishAge=Limit(FishAge,0,8);
        FishDraw=Limit(FishDraw);FishKnot=Limit(FishKnot);FishRub=Limit(FishRub);
        if(FishStage<2&&!FishSlide[0]&&!FishSlide[1]&&!FishSlide[2])ClearFish();
        for(int i=0;i<3;i++)FishSlide[i]=FishStage>=2?TargetFish(i):Limit(FishSlide[i]);
        if(FishStage>=3)FishDraw=1;
        if(FishStage>=9)FishKnot=1;
    }
    void Tell(int msg,int id){NoticeNo=float(msg);LastThing=float(id);Serial+=1;}
    void Voice(int id){if(!Bit(Finished,id))Set(Queued,id);}
    void Heard(int id){Set(Finished,id);Queued=float(int(Queued)&~int(Finished));}
    int NeedVoice()const{for(int i=0;i<7;i++)if(Bit(Queued,i)&&!Bit(Finished,i))return i;return -1;}
    int SoundAt(int row)const{
        static constexpr int choices[6][3]={{1,0,2},{0,2,1},{2,0,1},{1,2,0},{0,1,2},{2,1,0}};
        return choices[int(Limit(CallSign,0,5))][int(Limit(float(row),0,2))];
    }
    int Wanted(int i)const{
        static constexpr int need[]={2,0,1};return need[i>=0&&i<3?i:0];
    }
    int HourOrder(int j)const{
        static constexpr int hours[]={1,2,0};return hours[j>=0&&j<3?j:0];
    }
    int ReturnOrder(int n)const{
        int j=(Choice==2)?n:2-n;
        return HourOrder(j);
    }
    int CountBits(float f)const{return int(Bit(f,0))+int(Bit(f,1))+int(Bit(f,2));}
    bool GaugeFit(int n)const{return n>=0&&n<3&&FAbs(Dial[n]-TargetDial(n))<=.079f;}
    float TargetDial(int index)const{
        int r=(index+int(CallSign))%3;
        const float arcs[3]={.673f,.345f,.515f};
        return arcs[r];
    }
    bool ClearSlide()const{return FAbs(Sharp-.63f)<.084f;}
    bool Ready(int room)const{
        if(room==0)return GaugeFit(0)&&GaugeFit(1)&&GaugeFit(2);
        if(room==1)return Printed!=0&&Bit(Flags,5);
        return Slide==2&&ClearSlide()&&Bit(Flags,6);
    }
    bool IsFinal()const{return Unwind>=1&&Revisit==7&&FloorNo==3&&!Bead;}
    bool HasMap()const{return Washing[0]==1&&Washing[1]==1&&Washing[2]==1;}
    bool AllBeds()const{return Delivered==7;}
    bool ReturnOK()const{return Privacy>0&&Revisit==7&&Unwind>=1;}
    bool CanDescend()const{return Choice>0&&Search>=1;}
    int LiveTrack()const{return (int(CallSign)+2)%3;}
    bool CanPost()const{return FloorNo==3&&Bead==1;}
    void StartCoda(int end,int privacy,int choice){
        Init(0);
        Coda=Limit(float(end),1,4);Privacy=privacy==2?2.f:1.f;Choice=choice==2?2.f:1.f;
        FloorNo=2;Search=1;MicPan=.074f;Arrival=.72f;
        Bed[0]=Bed[1]=Bed[2]=1;
    }
    bool MikeClear()const{return FAbs(MicPan-.689f)<.082f;}
    int DialNum()const{return int(Limit(Rotary*10.f+.5f,0,10));}
    void LetGo(int k){
        if(k==FishWax){Stamp=0;return;}
        if(k==FishPull){
            if(FishCord>.925f&&FishStage<10){
                FishAge=0;
                if(FishStage==9){FishStage=10;Tell(170,k);}
                else if(FishStage==0){FishStage=1;Tell(157,k);}
                else Tell(FishStage>=8?169:FishStage==6?175:FishStage>=2?174:158,k);
            }else if(FishStage<10&&FishCord>.01f)Tell(159,k);
            FishCord=0;return;
        }
        if(k>=FishLeft&&k<=FishRight&&FishStage<2){
            int slot=k-FishLeft;
            if(!FishStage)FishStage=1;
            if(FishFit(slot)){
                FishSlide[slot]=TargetFish(slot);
                if(FishFit(0)&&FishFit(1)&&FishFit(2)){
                    for(int i=0;i<3;i++)FishSlide[i]=TargetFish(i);
                    FishStage=2;Tell(162,k);
                }else Tell(161,k);
            }else Tell(160,k);
            return;
        }
        if(!Coda||k!=NumberPlate||ReturnRotary>0||Connected||!Test)return;
        int num=DialNum();
        if(num==0){Rotary=0;return;}
        ReturnRotary=float(num);Rotary=.1f*num;
        Tell(139,k);
    }
    void AdvanceRelay(float dt){
        if(ReturnRotary>0){
            Rotary=MaxVal(0,Rotary-dt*.877f);
            if(Rotary==0){
                const int num=int(ReturnRotary);Picked=ReturnRotary;ReturnRotary=0;
                if(!Prefix){Prefix=float(num);Tell(140,NumberPlate);}
                else if(Prefix==2&&num==7){Connected=1;Tell(141,NumberPlate);}
                else{Prefix=0;Wrong+=1;Tell(142,NumberPlate);}
            }
        }
        if(Relay>0&&Relay<19.4f){
           float before=Relay;Relay=MinVal(19.4f,Relay+dt);
           if(before<6.21f&&Relay>=6.21f)Tell(149,Patch);
           if(before<12.59f&&Relay>=12.59f)Tell(150,Patch);
           if(Relay>=19.4f)Tell(151,Headset);
        }
        if(Reply)CodaWatch=MinVal(6.1f,CodaWatch+dt);
    }
    bool Visible(int k)const{
        if(k<0||k>=Total)return false;
        if(k>=FishPull){
            if(Coda)return k==FishLast&&FishStage==11&&FloorNo==2&&!Reply;
            if(k==FishPull)return FloorNo==3&&FishStage!=10;
            if(k==FishHang)return FloorNo==3&&FishStage==8;
            if(k>=FishLeft&&k<=FishRight)return FloorNo==2&&FishStage<2;
            if(k==FishFile)return FloorNo==1&&FishStage==2;
            if(k==FishWax)return FloorNo==1&&FishStage>=3&&FishStage<6;
            if(k==FishPaper)return FloorNo==1&&FishStage==6;
            if(k==FishTake)return FloorNo==2&&FishStage>=2&&FishStage<=7;
            return false;
        }
        if(Coda){
            if(Reply)return false;
            if(FloorNo==1)return k==Phone||(k==NumberPlate&&Test&&!Connected);
            if(k==Pair)return PairGrip<1;
            if(k==CheckPair)return PairGrip==1&&Stubs<2;
            if(k==Seat||k==Board)return true;
            if(k>=Wash0&&k<=Wash2)return Stubs==2;
            if(k==PlaceA||k==PlaceB)return Connected&&!Bit(Places,k-PlaceA);
            if(k==Vent)return Places==3&&Shutters<1;
            if(k==Microphone)return Shutters==1&&!Relay;
            if(k==Patch)return Shutters==1&&!Relay;
            if(k==Headset)return Relay>=19.4f;
            return false;
        }
        if(FloorNo==3){
            if(!IsFinal())return false;
            if(k>=Find0&&k<=Find2)return !Bit(Found,k-Find0)&&!Rolled;
            if(k==Ask)return Found==7&&Rolled==0;
            return k==Marble&&Rolled>=1;
        }
        if(FloorNo==2){
            if(k==Duty)return Unwind==0&&!Privacy;
            if(k==Screen)return Net<1;
            if(k>=Pot0&&k<=Pot2)return !Choice&&Net==1;
            if(k>=Wash0&&k<=Wash2)return !Choice;
            if(k>=Cot0&&k<=Cot2)return !Choice;
            if(k>=Even0&&k<=Even2)return !Watch;
            if(k==Shade||k==Beacon)return Watch>0&&!Choice;
            if(k==Reverse)return Privacy>0&&Revisit==7&&Unwind<1;
            if(k>=Put0&&k<=Put2)return Privacy>0&&Revisit!=7;
            return k==Notice2||k==Board||k==Roster2||k==WallCup||k==Seat||k==TicketStub||k==TimeCard||k==ClothPatch;
        }
        if(k>=Phone&&k<=Call2)return true;
        if(k>=Bank0&&k<=ListenAgain)return Links==7&&!Matched;
        if(k==PostDoor)return Letterbox<1;
        if(k==MailPiece)return Letterbox==1;
        if(k==Local||k==PublicLine)return Mail>=1&&!Privacy;
        return k==Notice1||(k==Ticket&&Printed)||k==Spool||k==Blackboard||k==Window1||k==Archive||k==Exchange;
    }
    FTarget View(int k)const{
        auto t=Spot(k);
        if(k>=FishPull){
            if(k>=FishLeft&&k<=FishRight)t.Z+=FishShift(k-FishLeft);
            if(k==FishFile)t.X+=FishDraw*.401f;
            if(k==FishWax&&FishStage==4){t.Axis=4;t.Verb="沿原路向左拓回来";}
            if(k==FishWax&&FishStage==5)t.Verb="最后向右拓一遍";
            if(k==FishTake&&FishStage<7)t.Verb="看看鱼腹里写的字";
            if(k==FishPull&&FishStage==9)t.Verb="把绳拉到底，松开等回话";
            if(k==FishPull&&FishStage==11){t.Axis=0;t.Verb="摸摸绷紧的两根线";}
            return t;
        }
        if(Coda){
            if(k==Phone)t.Verb=Connected?"病房线接通了":Test?"挂回再提起 · 重拨":"拿起黑听筒";
            if(k==Pair)t.X+=PairGrip*.152f;
            if(k==Vent)t.Z+=Shutters*.368f;
            if(k>=Wash0&&k<=Wash2&&Washing[k-Wash0]==1){t.Axis=0;t.Verb="看他们亲手留的针脚";}
            return t;
        }
        if(k==Screen)t.Z+=Net*.522f;
        if(k>=Pot0&&k<=Pot2){
            int n=k-Pot0;
            if(Can[n]>=1){t.Axis=0;t.Verb=Bit(Delivered,n)?"原来放饭盒的湿印":(Tray==n+1?"把手里的饭盒放回去":"端起饭盒");}
            else t.Z+=Can[n]*.112f;
        }
        if(k>=Wash0&&k<=Wash2){
            int n=k-Wash0;
            if(Washing[n]>=1){t.Axis=0;t.Verb="辨认后面的轮值线脚";}
        }
        if(k>=Cot0&&k<=Cot2){
            int n=k-Cot0;
            if(Bed[n]>=1){t.Axis=0;t.Verb=Bit(Delivered,Wanted(n))?"摸摸床面留下的凹印":Tray?"放下手里的饭盒":"查看针脚和旧痕";}
        }
        if(k>=Even0&&k<=Even2&&Bit(ClockMask,k-Even0))t.Verb="已经交过班";
        if(k>=Line0&&k<=Line2&&Bit(Links,k-Line0))t.Verb="复听这路接通的声音";
        if(k>=Gauge0&&k<=Gauge2&&Bit(Links,IndexFor(0))){t.Axis=0;t.Verb="指针都停在白线上了";}
        if(k==Focus&&Bit(Links,IndexFor(2))){t.Axis=0;t.Verb="镜头锁在了空铺那一格";}
        if(k==Hood&&PrintHood>=1){t.Axis=0;t.Z+=.29f;t.Verb="检查压纸框";}
        if(k==Roller&&Printed){t.Axis=0;t.Verb="滚筒底下沾着蓝墨";}
        if(k==MailPiece&&Mail)t.Verb="重看小禾写来的明信片";
        if(k==Duty&&Listen)t.Verb="重听饭盒那一段";
        if(k==PostDoor)t.Y-=Letterbox*.254f;
        if(k==Find2&&Found!=3)t.Verb="先核对另外两户的铺位";
        return t;
    }
    int IndexFor(int src)const{for(int i=0;i<3;++i)if(SoundAt(i)==src)return i;return 0;}
    static int Room(float x,float y){
        if(y>1.55f)return x<-2.7f?1:(x>1.8f?3:2);
        if(y<-.07f&&x<5.31f)return x>1.92f?5:4;
        return 0;
    }
    int Reach(float x,float y,float z,float dx,float dy,float dz)const{
        int hit=-1;float best=100;
        const int playerRoom=Room(x,y);
        for(int i=0;i<Total;i++){
            if(!Visible(i))continue;
            auto t=View(i);
            int targetRoom=Room(t.X,t.Y);
            if(playerRoom!=targetRoom)continue;
            float ox=t.X-x,oy=t.Y-y,oz=t.Z-z;
            float d=dx*ox+dy*oy+dz*oz;
            if(d<=.022f||d>t.Reach)continue;
            float diff=Sqr(ox-d*dx)+Sqr(oy-d*dy)+Sqr(oz-d*dz);
            if(diff>t.R*t.R)continue;
            float quality=d*.36f+diff/(t.R*t.R);
            if(i==Ticket||i==MailPiece)quality-=.062f;
            if(quality<best){best=quality;hit=i;}
        }
        return hit;
    }
    void Hit(int k,float time,bool curtainOpen,bool setOff){
        if(!Visible(k))return;
        if(k>=FishPull){
            if(k==FishPaper){FishSeen=1;Tell(166,k);}
            if(k==FishTake){
                if(FishStage>=7){FishStage=8;Tell(168,k);}
                else Tell(FishStage==6?177:162,k);
            }
            if(k==FishLast)Tell(173,k);
            if(k==FishPull&&FishStage==11)Tell(172,k);
            return;
        }
        if(Coda){
            if(k==CheckPair){Stubs=1;Tell(132,k);}
            else if(k==Board)Tell(133,k);
            else if(k==Seat){Set(Flags,1);Tell(134,k);}
            else if(k>=Wash0&&k<=Wash2)Tell(135+k-Wash0+(k==Wash1&&Privacy==2?20:0),k);
            else if(k==Phone){
                if(Connected)Tell(141,k);
                else if(ReturnRotary>0)Tell(139,k);
                else{Test=1;Rotary=Prefix=Picked=0;Tell(138,k);}
            }else if(k==PlaceA||k==PlaceB){
                Set(Places,k-PlaceA);Tell(Places==3?144:143,k);
            }else if(k==Patch){
                if(!MikeClear()){Tell(147,k);return;}
                Relay=.001f;Tell(148,k);
            }else if(k==Headset){Reply=1;CodaWatch=0;Tell(152,k);}
            return;
        }
        if(k==Duty){
            if(!Listen){Listen=1;Voice(0);}else {Finished=float(int(Finished)&~1);Voice(0);}
            Tell(1,k);return;
        }
        if(k>=Pot0&&k<=Pot2){
            int p=k-Pot0;
            if(Bit(Delivered,p)){Tell(2,k);return;}
            if(Tray==p+1){Tray=0;Tell(3,k);return;}
            Tray=float(p+1);Tell(4+p,k);return;
        }
        if(k>=Wash0&&k<=Wash2){Tell(7+k-Wash0,k);return;}
        if(k>=Cot0&&k<=Cot2){
            int n=k-Cot0;int need=Wanted(n);
            if(Bit(Delivered,need)){Tell(10+n,k);return;}
            if(!Tray){Tell(13+n,k);return;}
            if(Tray!=need+1){Tell(16+n,k);Wrong++;return;}
            Tray=0;Set(Delivered,need);
            if(AllBeds()){Voice(1);Tell(19,k);}else Tell(10+n,k);
            return;
        }
        if(k>=Even0&&k<=Even2){
            int i=k-Even0;
            if(!Listen){Tell(20,k);return;}
            if(!HasMap()){Tell(21,k);return;}
            if(!AllBeds()){Tell(22,k);return;}
            if(!Bit(Flags,0)||!Bit(Flags,2)){Tell(23,k);return;}
            if(Bit(ClockMask,i)){Tell(24,k);return;}
            if(i!=HourOrder(int(ClockStep))){Tell(25,k);Wrong++;Rattle=.47f;return;}
            Set(ClockMask,i);ClockStep+=1;
            if(ClockStep>=3){Watch=1;WatchTimer=0;Tell(28,k);}
            else Tell(25+int(ClockStep),k);
            return;
        }
        if(k==Phone){
            if(!Test){Test=1;Voice(2);Tell(29,k);}
            else if(Line>0)Tell(31+SoundAt(int(Line)-1),k);
            else Tell(30,k);
            return;
        }
        if(k>=Line0&&k<=Line2){
            if(!Test){Tell(34,k);return;}
            const int i=k-Line0;
            if(!Bit(Links,i)){Line=float(i+1);LineTest=0;}
            Tell(31+SoundAt(i),k);return;
        }
        if(k>=Gauge0&&k<=Gauge2){Tell(35,k);return;}
        if(k==Frame){
            if(Bit(Links,IndexFor(2))){Tell(36,k);return;}
            Slide=float((int(Slide)+1)%4);Tell(37+int(Slide),k);return;
        }
        if(k==Focus){Tell(36,k);return;}
        if(k==Roller||k==Hood){Tell(41,k);return;}
        if(k==Ticket){Set(Flags,5);Tell(42,k);return;}
        if(k==Blackboard){
            if(!ClearSlide()){Tell(43,k);return;}
            if(Slide==2)Set(Flags,6);
            Tell(44+int(Slide),k);return;
        }
        if(k==Call0||k==Call1||k==Call2){
            const int room=k==Call0?0:(k==Call1?1:2);
            if(Bit(Links,IndexFor(room))){Tell(48,k);return;}
            if(!Line){Tell(49,k);return;}
            if(SoundAt(int(Line)-1)!=room){Tell(50,k);Wrong++;Rattle=.5f;return;}
            if(!Ready(room)){Tell(room==1&&Printed?42:(room==2&&Slide==2&&ClearSlide()?54:51+room),k);return;}
            Set(Links,int(Line)-1);Line=0;
            if(Links==7){Voice(3);Beat=0;BeatMark=-1;Tell(55,k);}
            else Tell(56+room,k);
            return;
        }
        if(k>=Bank0&&k<=Bank2){
            int index=k-Bank0;
            Silenced=float(int(Silenced)^(1<<index));Beat=0;BeatMark=-1;
            if(Silenced==7){Tell(59,k);return;}
            if(CountBits(Silenced)==2){Tell(60,k);return;}
            Tell(Bit(Silenced,index)?61:62,k);return;
        }
        if(k==ListenAgain){
            if(CountBits(Silenced)!=2){Beat=0;BeatMark=-1;Tell(63,k);return;}
            if(Live!=7){Tell(64,k);return;}
            if(Bit(Silenced,LiveTrack())){Tell(65,k);Rattle=.58f;Wrong++;return;}
            Matched=1;Voice(4);Tell(66,k);return;
        }
        if(k==MailPiece){
            if(!Mail){Mail=1;Voice(5);}
            Tell(67,k);return;
        }
        if(k==Local||k==PublicLine){
            if(Mail<2){Tell(68,k);return;}
            if(!Bit(Finished,5)){Tell(69,k);return;}
            int val=k==Local?1:2;
            if(PowerCut!=val){PowerCut=float(val);Tell(69+val,k);return;}
            Privacy=float(val);PowerCut=0;Tell(71+val,k);return;
        }
        if(k>=Put0&&k<=Put2){
            int n=k-Put0;
            if(Bit(Revisit,n)){Tell(74,k);return;}
            if(n!=ReturnOrder(CountBits(Revisit))){Wrong++;Tell(Choice==1?75:76,k);return;}
            Set(Revisit,n);Tell(Revisit==7?80:77+n,k);return;
        }
        if(k>=Find0&&k<=Find2){
            if(k==Find0&&!setOff){Tell(81,k);return;}
            if(k==Find2&&Found!=3){Tell(82,k);return;}
            if(k==Find2&&!curtainOpen){Tell(83,k);return;}
            Set(Found,k-Find0);Tell(84+k-Find0,k);return;
        }
        if(k==Ask){
            if(!curtainOpen){Tell(83,k);return;}
            float elapsed=time-KnockWhen;if(elapsed<.082f)return;
            KnockWhen=time;
            if(Knocks==1&&elapsed<.59f){Knocks=2;Tell(88,k);}
            else if(Knocks==2&&elapsed>=.62f&&elapsed<2.54f){Rolled=.001f;Knocks=0;Tell(89,k);}
            else {Knocks=1;Tell(87,k);}
            return;
        }
        if(k==Marble){Bead=1;Tell(90,k);return;}
        if(k>=Notice2){
            if(k==Board)Set(Flags,0);
            if(k==Seat)Set(Flags,1);
            if(k==TicketStub)Set(Flags,2);
            if(k==TimeCard)Set(Flags,3);
            if(k==Archive)Set(Flags,4);
            if(k==Window1)Set(Flags,7);
            if(k==Roster2)Set(Flags,8);
            if(k==Exchange)Set(Flags,9);
            if(k==WallCup)Set(Flags,10);
            if(k==ClothPatch)Set(Flags,11);
            if(k==Spool)Set(Flags,12);
            Tell(91+k-Notice2,k);
        }
    }
    bool CanHold(int k){
        if(!Visible(k)||!View(k).Axis)return false;
        if(Coda&&k==NumberPlate&&ReturnRotary>0){Tell(139,k);return false;}
        if(k==Roller&&PrintHood<1){Tell(106,k);return false;}
        if(k==PostDoor&&!Matched){Tell(107,k);Rattle=.43f;return false;}
        if(k>=Pot0&&k<=Pot2&&Tray&&Tray!=k-Pot0+1){Tray=0;Tell(3,k);}
        return true;
    }
    void ReadTracing(){if(FishStage==6&&FishSeen){FishStage=7;Tell(167,FishPaper);}}
    float& Control(int k){
        if(k==FishPull)return FishCord;
        if(k>=FishLeft&&k<=FishRight)return FishSlide[k-FishLeft];
        if(k==FishFile)return FishDraw;
        if(k==FishWax)return FishRub;
        if(k==FishHang)return FishKnot;
        if(k==Find1)return Lift;
        if(k==Pair)return PairGrip;
        if(k==NumberPlate)return Rotary;
        if(k==Microphone)return MicPan;
        if(k==Vent)return Shutters;
        if(k==Screen)return Net;
        if(k>=Pot0&&k<=Pot2)return Can[k-Pot0];
        if(k>=Wash0&&k<=Wash2)return Washing[k-Wash0];
        if(k>=Cot0&&k<=Cot2)return Bed[k-Cot0];
        if(k==Shade)return Blind;
        if(k==Beacon)return Undo;
        if(k>=Gauge0&&k<=Gauge2)return Dial[k-Gauge0];
        if(k==Focus)return Sharp;
        if(k==Hood)return PrintHood;
        if(k==Roller)return PrintTravel;
        if(k==PostDoor)return Letterbox;
        if(k==Reverse)return Unwind;
        return Spare();
    }
    float& Spare(){return Stamp;}
    void Pull(int k,float delta){
        if(k<0||k>=Total||!Spot(k).Axis||delta==0)return;
        auto& v=Control(k);float prev=v;
        if(k>=FishPull){
            if(!Visible(k))return;
            if(k==FishPull){v=Limit(v+delta/197.f);return;}
            if(k>=FishLeft&&k<=FishRight){
                if(!FishStage)FishStage=1;
                v=Limit(v+delta/322.f);return;
            }
            if(k==FishFile){
                v=Limit(v+delta/295.f);
                if(v>.991f){FishStage=3;v=1;Tell(163,k);}
            }else if(k==FishWax){
                if(Stamp>0)return;
                v=Limit(v+delta/209.f);
                if(v>.991f){++FishStage;Stamp=1;v=0;Tell(int(FishStage)+160,k);}
            }else if(k==FishHang){
                v=Limit(v+delta/242.f);
                if(v>.991f){FishStage=9;v=1;Tell(169,k);}
            }
            return;
        }
        if(Coda){
            if(!Visible(k))return;
            if(k==NumberPlate&&ReturnRotary==0){v=Limit(v+delta/512.f);return;}
            if(k==Microphone){
                const bool aligned=MikeClear();v=Limit(v+delta/481.f);
                if(!aligned&&MikeClear())Tell(146,k);
                return;
            }
            if(prev>=1)return;
            v=Limit(v+delta/(k==Vent?287.f:228.f));
            if(v>=.992f){
               v=1;
               if(k==Pair)Tell(131,k);
               else if(k==Vent)Tell(145,k);
               else if(k>=Wash0&&k<=Wash2)Tell(135+k-Wash0+(k==Wash1&&Privacy==2?20:0),k);
            }
            return;
        }
        if(k>=Gauge0&&k<=Gauge2){
            if(Bit(Links,IndexFor(0)))return;
            int j=k-Gauge0;
            const bool before=GaugeFit(j);
            v=Limit(v+delta/436.f);
            bool after=GaugeFit(j);
            if(after&&!before)Tell(108+j,k);
            return;
        }
        if(k==Focus){
            if(Bit(Links,IndexFor(2)))return;
            const bool was=ClearSlide();
            v=Limit(v+delta/481.f);
            if(ClearSlide()&&!was)Tell(111,k);
            return;
        }
        if(prev==1||!Visible(k))return;
        if(k==Roller){
            if(PrintHood<1)return;
            v=Limit(v+delta/547.f);
        }else v=Limit(v+delta/(k==Reverse?796.f:k==Shade?398.f:k==Screen?254.f:k==Beacon?135.f:k==PostDoor?278.f:221.f));
        if(v<.992f)return;
        v=1;
        if(k==Find1){Set(Found,1);Tell(85,k);}
        else if(k==Screen)Tell(112,k);
        else if(k>=Pot0&&k<=Pot2)Tell(113+k-Pot0,k);
        else if(k>=Wash0&&k<=Wash2)Tell(7+k-Wash0,k);
        else if(k>=Cot0&&k<=Cot2)Tell(13+k-Cot0,k);
        else if(k==Shade||k==Beacon){
            Choice=k==Shade?1.f:2.f;Search=.001f;Tell(115+int(Choice),k);
        }
        else if(k==Hood)Tell(118,k);
        else if(k==Roller){Printed=1;Tell(119,k);}
        else if(k==PostDoor)Tell(120,k);
        else if(k==Reverse){Voice(6);Tell(121,k);}
    }
    void Step(float dt,float time,float x,float y){
        Rattle=MaxVal(0,Rattle-dt);
        if(FishAge<8)FishAge=MinVal(8,FishAge+dt);
        if(FishStage==10&&FishAge>=2.67f){FishStage=11;Tell(171,FishPull);}
        if(Arrival>0)Arrival=MaxVal(0,Arrival-dt);
        if(Coda){AdvanceRelay(dt);return;}
        if(Knocks&&time-KnockWhen>2.54f)Knocks=0;
        if(Rolled>0&&Rolled<1)Rolled=MinVal(1,Rolled+dt*.651f);
        if(FloorNo==2&&Watch){
            if(!Choice){
                WatchTimer+=dt;
                if(WatchTimer>=12.4f)WatchTimer-=12.4f;
            }else if(Search<1){
                float prev=Search;Search=MinVal(1,Search+dt*.114f);
                if(prev<.353f&&Search>=.353f){Rattle=.47f;Tell(121+int(Choice),int(Choice==1?Shade:Beacon));}
                if(Search==1)Tell(124,kNoStation);
            }else {
                Blind=MaxVal(0,Blind-dt*1.31f);Undo=MaxVal(0,Undo-dt*2.8f);
            }
        }
        if(FloorNo==1&&Line>0)LineTest+=dt;
        if(FloorNo==1&&Links==7&&!Matched&&Room(x,y)==5){
            float prev=Beat;Beat+=dt;
            if(prev<6.72f&&Beat>=6.72f&&CountBits(Silenced)==2){
                int isolated=0;while(isolated<3&&Bit(Silenced,isolated))isolated++;
                if(!Bit(Live,isolated)){
                    Set(Live,isolated);Tell(isolated==LiveTrack()?125:126,Bank0+isolated);
                }
            }
            if(Beat>8.5f){Beat-=8.5f;BeatMark=-1;}
        }else {Beat=0;BeatMark=-1;}
    }
    static constexpr int kNoStation=-1;
};
static_assert(sizeof(FNights)==86*sizeof(float),"Night shift layout");
