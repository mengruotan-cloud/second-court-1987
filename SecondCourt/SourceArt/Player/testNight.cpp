#include "../HouseCore.h"
#include <cstdio>
#include <cmath>
#include <initializer_list>
#include <cstdlib>
using namespace SecondCourt;
#define ASSERT(expr) do{if(!(expr)){std::printf("Failed line %d, %s, msg=%d %s\n",__LINE__,#expr,int(n.NoticeNo),NightMessage(int(n.NoticeNo)));return 2;}}while(false)
static void run(FHouse& h,float sec,float x=0,float y=0){for(int i=0;i<int(sec*120+.5f);++i)h.Tick(x,y);}
using N=FNights;
static int play(int seed,int shade,int broadcast,int ending){
    FHouse h;h.Reset(seed);auto& s=h.S;auto& n=s.N;
    auto tap=[&](int id){h.Contact(id);h.Release();};
    auto pull=[&](int id,float pixels=800.f){h.Contact(id);h.Drag(pixels);h.Release();};
    auto travel=[&](bool up){
        run(h,.8f);s.X=up?6.04f:7.36f;s.Y=up?-1.99f:-2.384f;
        run(h,.32f,0,-1.4f);
    };
    for(int id:{Slip,Signal,Cassette,Receipt,Heard,Housing,Witness,Transfer,Statement,Letter})h.Mark(id);
    s.WaterDone=s.Valve=1;h.Unlock();
    ASSERT(!h.Submit(1)&&h.FirstPass());travel(false);
    ASSERT(n.FloorNo==2&&h.Clear(s.X,s.Y)&&!h.Eligible(4));
    travel(false);ASSERT(n.FloorNo==2&&n.NoticeNo==129);
    tap(N::Duty);ASSERT(n.NeedVoice()==0);n.Heard(0);
    tap(N::Board);tap(N::Seat);tap(N::TicketStub);
    pull(N::Screen);ASSERT(n.Net==1);
    for(int i=0;i<3;i++){pull(N::Wash0+i);pull(N::Pot0+i);pull(N::Cot0+i);}
    ASSERT(n.HasMap());
    tap(N::Pot0);tap(N::Cot2);ASSERT(n.Tray==1&&!n.Delivered);
    for(int i=0;i<3;i++){
        if(n.Tray!=n.Wanted(i)+1)tap(N::Pot0+n.Wanted(i));
        tap(N::Cot0+i);
        h.Restore();ASSERT(!n.Tray&&n.CountBits(n.Delivered)==i+1);
    }
    ASSERT(n.NeedVoice()==1);n.Heard(1);
    tap(N::Even0);ASSERT(!n.ClockStep);
    tap(N::Even1);tap(N::Even2);tap(N::Even0);ASSERT(n.Watch);
    pull(shade==1?N::Shade:N::Beacon);ASSERT(n.Choice==shade);run(h,9);ASSERT(n.Search==1);
    travel(false);ASSERT(n.FloorNo==1&&h.Clear(s.X,s.Y));
    travel(true);ASSERT(n.FloorNo==1&&n.NoticeNo==127);
    tap(N::Phone);ASSERT(n.NeedVoice()==2);n.Heard(2);
    pull(N::PostDoor);ASSERT(n.Letterbox==0&&n.NoticeNo==107);
    pull(N::Roller);ASSERT(!n.Printed);pull(N::Hood);pull(N::Roller);tap(N::Ticket);
    ASSERT(n.Ready(1));
    for(int i=0;i<3;i++)pull(N::Gauge0+i,(n.TargetDial(i)-n.Dial[i])*436);
    ASSERT(n.Ready(0));tap(N::Frame);tap(N::Frame);pull(N::Focus,(.63f-n.Sharp)*481);tap(N::Blackboard);ASSERT(n.Ready(2));
    int ids[]={N::Call0,N::Call1,N::Call2};
    for(int i=0;i<3;i++){
        tap(N::Line0+i);
        if(!i){tap(ids[(n.SoundAt(i)+1)%3]);ASSERT(n.NoticeNo==50&&!n.Links);}
        tap(ids[n.SoundAt(i)]);ASSERT(N::Bit(n.Links,i)&&!n.Line);
    }
    ASSERT(n.NeedVoice()==3);n.Heard(3);
    s.X=3.48f;s.Y=-1.783f;
    for(int i=0;i<3;i++){
        int t=7^(1<<i);
        for(int k=0;k<3;k++)if((int(n.Silenced)^t)&(1<<k))tap(N::Bank0+k);
        if(!i){tap(N::ListenAgain);ASSERT(!n.Matched);}
        run(h,7.12f);ASSERT(N::Bit(n.Live,i));
        h.Restore();
    }
    ASSERT(n.Live==7);
    for(int i=0;i<3;i++)if((int(n.Silenced)^(7^(1<<n.LiveTrack())))&(1<<i))tap(N::Bank0+i);
    tap(N::ListenAgain);ASSERT(n.Matched&&n.NeedVoice()==4);n.Heard(4);
    pull(N::PostDoor);tap(N::MailPiece);ASSERT(n.Mail==1);tap(N::PublicLine);ASSERT(!n.Privacy);
    n.Mail=2;n.Heard(5);
    const int option=broadcast==1?N::Local:N::PublicLine;
    tap(option==N::Local?N::PublicLine:N::Local);tap(option);ASSERT(!n.Privacy);tap(option);
    ASSERT(n.Privacy==broadcast);travel(true);ASSERT(n.FloorNo==2&&h.Clear(s.X,s.Y));
    for(int i=0;i<3;i++)tap(N::Put0+n.ReturnOrder(i));
    ASSERT(n.Revisit==7);pull(N::Reverse);ASSERT(n.ReturnOK()&&n.NeedVoice()==6);n.Heard(6);
    travel(true);ASSERT(n.FloorNo==3&&n.IsFinal()&&!h.Submit(1)&&h.Clear(s.X,s.Y));
    tap(N::Find2);ASSERT(!n.Found);
    tap(N::Find0);ASSERT(!n.Found);h.ToggleTV();tap(N::Find0);pull(N::Find1);
    tap(N::Find2);ASSERT(n.Found==3);h.Begin(Cloth,false);h.Drag(501);h.Release();tap(N::Find2);ASSERT(n.Found==7);
    tap(N::Ask);run(h,.29f);tap(N::Ask);run(h,.83f);tap(N::Ask);run(h,1.67f);
    ASSERT(n.Rolled==1);tap(N::Marble);ASSERT(n.CanPost()&&h.Eligible(1)&&h.Eligible(2)&&!h.Eligible(3));
    h.Mark(Card305);ASSERT(h.Eligible(3)&&!h.Eligible(4));h.Mark(Card309);h.Mark(Card310);
    ASSERT(h.Eligible(4)&&h.Submit(ending));if(ending==4)travel(false);
    ASSERT(s.End==ending&&!h.Submit(2));return 0;
}
int main(){
    for(int i=0;i<6;i++)for(int j=1;j<3;++j)for(int k=1;k<3;++k)for(int q=1;q<5;q++){
        int rc=play(i,j,k,q);if(rc)return rc;
    }
    std::puts("96 route combinations checked (6 cords x 2 inspection decisions x 2 listening decisions x 4 reports)");
    for(int level=1;level<=2;level++){
        FHouse h;h.Reset(1);auto& n=h.S.N;h.ChangeFloor(level);
        ASSERT(h.Clear(h.S.X,h.S.Y));
        for(int i=0;i<32000;i++){
            h.Tick((std::rand()%5-2)*.761f,(std::rand()%5-2)*.85f);
            ASSERT(h.Free(h.S.X,h.S.Y));
        }
    }
    std::puts("64,000 collision steps on floors 1 and 2 checked");
}
