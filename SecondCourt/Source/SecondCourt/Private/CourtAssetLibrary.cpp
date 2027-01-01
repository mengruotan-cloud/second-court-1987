#include "CourtAssetLibrary.h"

#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "NiagaraEmitter.h"
#include "NiagaraEmitterHandle.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "StaticMeshAttributes.h"
#include "UObject/Package.h"
#include "UObject/SavePackage.h"
#include "UObject/UnrealType.h"

namespace CourtBuild
{
    struct FCorner
    {
        float X,Y,Z,NX,NY,NZ,U,V,U1,V1,R,G,B;
    };
    static_assert(sizeof(FCorner)==52,"Court v3 stores 13 tightly packed floats");

    bool InRange(int64 Start,int64 Bytes,int64 End)
    {
        return Start>=0 && Start%4==0 && Bytes>0 && Bytes<=End && Start<=End-Bytes;
    }

    bool AssetName(const FString& Text)
    {
        if(Text.IsEmpty() || Text.Len()>96)return false;
        for(TCHAR Ch:Text)if(!FChar::IsAlnum(Ch) && Ch!=TEXT('_'))return false;
        return true;
    }

    bool BuildOne(const TSharedPtr<FJsonObject>& Record,const TArray<uint8>& Data,bool Rebuild)
    {
        const FString Key=Record->GetStringField(TEXT("name"));
        if(!AssetName(Key))return false;
        const FString Name=TEXT("SM_")+Key;
        const FString LongName=TEXT("/Game/House/Geo/")+Name;
        const FString Ref=LongName+TEXT(".")+Name;
        UStaticMesh* Existing=FPackageName::DoesPackageExist(LongName)?LoadObject<UStaticMesh>(nullptr,*Ref):nullptr;
        if(Existing && !Rebuild)return true;

        const int64 Start=static_cast<int64>(Record->GetNumberField(TEXT("v")));
        const int32 PointCount=Record->GetIntegerField(TEXT("n"));
        if(PointCount<3 || !InRange(Start,int64(PointCount)*sizeof(FCorner),Data.Num()))return false;
        const FCorner* Rows=reinterpret_cast<const FCorner*>(Data.GetData()+Start);
        FMeshDescription Mesh;
        FStaticMeshAttributes Attr(Mesh);
        Attr.Register();
        auto P=Attr.GetVertexPositions();
        auto Normals=Attr.GetVertexInstanceNormals();
        auto Colors=Attr.GetVertexInstanceColors();
        auto UV=Attr.GetVertexInstanceUVs();
        auto SlotNames=Attr.GetPolygonGroupMaterialSlotNames();
        UV.SetNumChannels(2);
        TArray<FVertexID> Vertices;
        Vertices.Reserve(PointCount);
        for(int32 Index=0;Index<PointCount;++Index)
        {
            const FCorner& In=Rows[Index];
            const FVector3f Position(In.Y*100.0f,In.X*100.0f,In.Z*100.0f);
            if(Position.ContainsNaN())return false;
            const FVertexID Id=Mesh.CreateVertex();
            P[Id]=Position;
            Vertices.Add(Id);
        }

        TArray<FStaticMaterial> Mats;
        int32 Faces=0;
        for(const auto& Json:Record->GetArrayField(TEXT("groups")))
        {
            const auto& Block=Json->AsObject();
            const FString Slot=Block->GetStringField(TEXT("slot"));
            if(!AssetName(Slot))return false;
            const FString MatName=TEXT("/Game/House/Mat/M_")+Slot+TEXT(".M_")+Slot;
            UMaterialInterface* Material=LoadObject<UMaterialInterface>(nullptr,*MatName);
            if(!Material){ UE_LOG(LogTemp,Error,TEXT("Missing imported material %s"),*MatName);return false; }
            const FName SlotId(*Slot);
            Mats.Emplace(Material,SlotId,SlotId);
            const FPolygonGroupID Poly=Mesh.CreatePolygonGroup();
            SlotNames[Poly]=SlotId;
            const int64 Offset=static_cast<int64>(Block->GetNumberField(TEXT("offset")));
            const int32 Count=Block->GetIntegerField(TEXT("count"));
            if(Count<3 || Count%3 || !InRange(Offset,int64(Count)*4,Data.Num()))return false;
            const uint32* Corners=reinterpret_cast<const uint32*>(Data.GetData()+Offset);
            for(int32 Base=0;Base<Count;Base+=3)
            {
                TArray<FVertexInstanceID,TInlineAllocator<3>> VI;
                for(int32 J=0;J<3;++J)
                {
                    const uint32 Id=Corners[Base+J];
                    if(Id>=uint32(PointCount))return false;
                    const FCorner& C=Rows[Id];
                    FVertexInstanceID V=Mesh.CreateVertexInstance(Vertices[Id]);
                    Normals[V]=FVector3f(C.NY,C.NX,C.NZ).GetSafeNormal();
                    Colors[V]=FVector4f(C.R,C.G,C.B,1.f);
                    UV.Set(V,0,FVector2f(C.U,1-C.V));
                    UV.Set(V,1,FVector2f(C.U1,1-C.V1));
                    VI.Add(V);
                }
                // Swapping X and Y already changes the handedness. UE fronts are clockwise.
                Mesh.CreateTriangle(Poly,VI);
                ++Faces;
            }
        }
        if(!Faces)return false;
        UPackage* Package=Existing?Existing->GetOutermost():CreatePackage(*LongName);
        Package->FullyLoad();
        UStaticMesh* SM=Existing?Existing:NewObject<UStaticMesh>(Package,*Name,RF_Public|RF_Standalone|RF_Transactional);
        SM->Modify();
        SM->PreEditChange(nullptr);
        SM->SetStaticMaterials(Mats);
        if(!SM->GetNumSourceModels())SM->AddSourceModel();
        FMeshBuildSettings& Build=SM->GetSourceModel(0).BuildSettings;
        Build.bRecomputeNormals=false;
        Build.bRecomputeTangents=true;
        Build.bUseMikkTSpace=true;
        Build.bUseFullPrecisionUVs=true;
        Build.bUseHighPrecisionTangentBasis=true;
        Build.bRemoveDegenerates=true;
        Build.bGenerateLightmapUVs=false;
        SM->SetLightMapCoordinateIndex(1);
        SM->SetLightMapResolution(128);
        SM->CreateMeshDescription(0,MoveTemp(Mesh));
        SM->CommitMeshDescription(0);
        const bool Nanite=!Record->GetBoolField(TEXT("interactive")) && Faces>=256;
        FStructProperty* Setting=FindFProperty<FStructProperty>(SM->GetClass(),TEXT("NaniteSettings"));
        FBoolProperty* Flag=Setting?FindFProperty<FBoolProperty>(Setting->Struct,TEXT("bEnabled")):nullptr;
        if(!Flag){ UE_LOG(LogTemp,Error,TEXT("This engine build has no Nanite mesh setting"));return false; }
        Flag->SetPropertyValue_InContainer(Setting->ContainerPtrToValuePtr<void>(SM),Nanite);
        SM->Build(false);
        SM->PostEditChange();
        if(!Existing)FAssetRegistryModule::AssetCreated(SM);
        Package->MarkPackageDirty();
        const FString Filename=FPackageName::LongPackageNameToFilename(LongName,FPackageName::GetAssetPackageExtension());
        FSavePackageArgs Save;
        Save.TopLevelFlags=RF_Public|RF_Standalone;
        Save.SaveFlags=SAVE_NoError;
        UE_LOG(LogTemp,Display,TEXT("%s: %d triangles, Nanite %d"),*Name,Faces,int(Nanite));
        return UPackage::SavePackage(Package,SM,*Filename,Save);
    }
}
#endif

int32 UCourtAssetLibrary::ImportCourtGeometry(const FString& Manifest,const FString& Binary,bool Rebuild)
{
#if WITH_EDITOR
    FString Text;
    TArray<uint8> Data;
    if(!FFileHelper::LoadFileToString(Text,*Manifest)||!FFileHelper::LoadFileToArray(Data,*Binary))return -1;
    TSharedPtr<FJsonObject> Top;
    const TSharedRef<TJsonReader<>> Reader=TJsonReaderFactory<>::Create(Text);
    if(!FJsonSerializer::Deserialize(Reader,Top)||!Top.IsValid()||Top->GetIntegerField(TEXT("version"))!=3)return -2;
    int32 Counter=0;
    for(const auto& It:Top->GetArrayField(TEXT("objects")))
    {
        if(!CourtBuild::BuildOne(It->AsObject(),Data,Rebuild))
        {
            UE_LOG(LogTemp,Error,TEXT("SecondCourt import stopped at index %d"),Counter);
            return -3;
        }
        ++Counter;
    }
    return Counter;
#else
    return -4;
#endif
}

bool UCourtAssetLibrary::ConfigureCourtParticles(UNiagaraSystem* System)
{
#if WITH_EDITOR
    if(!IsValid(System)||!System->GetPathName().StartsWith(TEXT("/Game/House/FX/")))return false;
    int32 Count=0;
    System->Modify();
    for(auto& Handle:System->GetEmitterHandles())
    {
        FVersionedNiagaraEmitterData* Data=Handle.GetEmitterData();
        if(!Data)continue;
        Data->SimTarget=ENiagaraSimTarget::GPUComputeSim;
        Data->CalculateBoundsMode=ENiagaraEmitterCalculateBoundMode::Fixed;
        Data->FixedBounds=FBox(FVector(-700,-700,-400),FVector(700,700,650));
        ++Count;
    }
    if(!Count)return false;
    System->PostEditChange();
    System->MarkPackageDirty();
    return true;
#else
    return false;
#endif
}
