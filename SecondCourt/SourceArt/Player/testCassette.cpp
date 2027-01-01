#include "../HouseCore.h"
#include <cstdio>
#include <initializer_list>
using namespace SecondCourt;
#define CHECK(x) do{if(!(x)){std::printf("Cassette line %d failed\n",__LINE__);return 1;}}while(false)
int main(){
    int runs=0;
    for(int hz:{10,24,30,60,90,144})for(int light=0;light<3;++light){
        FHouse h;h.Reset(1);
        const float dt=1.f/hz;
        const bool torch=light==2;
        const float side=light==0?.5f:light==1?-.5f:0.f;
        for(int i=0;i<hz;++i)CHECK(h.ReadMark(-.866f,side,1,torch,dt)==0);
        h.Mark(Cassette);
        for(int i=0;i<hz;++i){
            CHECK(!h.ReadMark(1,.1f,1,true,dt));
            CHECK(!h.ReadMark(-1,0,1,false,dt));
            CHECK(!h.ReadMark(-.85f,side,-1,true,dt));
            CHECK(!h.ReadMark(-.45f,.89f,1,false,dt));
        }
        CHECK(!h.S.HalfYear);
        h.ReadMark(-1,0,1,true,5.4f);CHECK(!h.S.HalfYear);
        h.BeginLabel();CHECK(!h.ReadMark(-.86f,side,1,torch,-1));
        for(int i=0;i<hz/2;++i)h.ReadMark(-.866f,side,1,torch,dt);
        CHECK(!h.S.HalfYear);h.ReadMark(-1,0,1,false,dt);CHECK(!h.TraceAge);
        for(int i=0;i<hz/2;++i)h.ReadMark(-.866f,side,1,torch,dt);
        CHECK(!h.S.HalfYear);h.Restore();CHECK(!h.TraceAge&&!h.S.HalfYear);
        float last=0;
        for(int i=0;i<hz;++i){
            float t=h.ReadMark(-.866f,side,1,torch,dt);
            CHECK(t>=last&&t<=1);last=t;
        }
        CHECK(last==1&&h.S.HalfYear==1);
        FHouse g;g.Reset(4);g.S=h.S;g.Restore();
        CHECK(g.ReadMark(-1,0,1,false,dt)>.64f&&g.S.HalfYear==1);
        CHECK(!g.ReadMark(1,0,1,true,dt));
        g.S.HalfYear=1.2f;g.Restore();CHECK(!g.S.HalfYear);
        g.S.HalfYear=1;g.S.Facts=0;g.Restore();CHECK(!g.S.HalfYear);
        g.StartCoda(3,1,1);g.S.HalfYear=1;g.Restore();CHECK(g.S.HalfYear==1);
        g.Reset(1);CHECK(!g.S.HalfYear&&!g.TraceAge);++runs;
    }
    std::printf("PASS 3D tape, %d lighting and frame-rate cases, save, coda and reset\n",runs);
}
