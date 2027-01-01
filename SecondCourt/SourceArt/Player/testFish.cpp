#include "../HouseCore.h"
#include <cstdio>
#include <initializer_list>
using namespace SecondCourt;
using Q=FNights;
#define REQUIRE(x) do{if(!(x)){std::printf("failed at %d, stage=%g msg=%d\n", __LINE__,n.FishStage,int(n.NoticeNo));return 1;}}while(false)
int main(){
    for(int seed=0;seed<6;seed++)for(int order=0;order<6;order++)for(int ring=0;ring<2;ring++) {
        FHouse h;h.Reset(seed);auto& s=h.S;auto& n=s.N;
        int ids[6][3]={{0,1,2},{0,2,1},{1,2,0},{1,0,2},{2,1,0},{2,0,1}};
        auto pull=[&](int idx,float travel){h.Contact(idx);h.Drag(travel);h.Release();};
        REQUIRE(n.Visible(Q::FishPull));
        pull(Q::FishPull,72);REQUIRE(!n.FishStage);
        if(ring){pull(Q::FishPull,228);REQUIRE(n.FishStage==1);}
        h.ChangeFloor(2);
        pull(Q::FishMid,-15);REQUIRE(n.FishStage==1);
        for(int i:ids[order]){
            float travel=322*(Q::TargetFish(i)-n.FishSlide[i]);
            pull(Q::FishLeft+i,travel+6);
            REQUIRE(n.FishFit(i));
        }
        REQUIRE(n.FishStage==2);
        h.Restore();
        REQUIRE(n.FishStage==2);
        h.ChangeFloor(1);
        pull(Q::FishFile,89);REQUIRE(n.FishStage==2);
        pull(Q::FishFile,264);REQUIRE(n.FishStage==3);
        for(int i=3;i<6;i++){
            REQUIRE(n.View(Q::FishWax).Axis==(i==4?4:3));
            h.Contact(Q::FishWax);h.Drag(318);h.Drag(188);
            REQUIRE(n.FishStage==i+1);
            h.Release();
        }
        n.ReadTracing();REQUIRE(n.FishStage==6);
        h.Contact(Q::FishPaper);REQUIRE(n.FishSeen);
        n.ReadTracing();REQUIRE(n.FishStage==7);
        h.ChangeFloor(2);
        h.Contact(Q::FishTake);REQUIRE(n.FishStage==8);
        h.ChangeFloor(3);
        pull(Q::FishHang,261);REQUIRE(n.FishStage==9);
        pull(Q::FishPull,221);REQUIRE(n.FishStage==10);
        h.Restore();
        for(int i=0;i<335;i++)h.Tick(0,0);
        REQUIRE(n.FishStage==11);
        REQUIRE(n.NoticeNo==171);
        REQUIRE(n.View(Q::FishPull).Axis==0);
        REQUIRE(s.Facts==0&&n.Privacy==0&&!h.FirstPass());
        REQUIRE(!n.Visible(Q::FishLast));
        h.StartCoda(2,1,1);
        REQUIRE(!n.Visible(Q::FishLast));
        n.FishStage=11;
        REQUIRE(n.Visible(Q::FishLast)&&!n.Visible(Q::FishPull));
        h.Contact(Q::FishLast);REQUIRE(n.NoticeNo==173);
    }
    std::puts("PASS paper fish 72 routes, snap order / release debounce / reply delay / coda");
}
