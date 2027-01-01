"""Runs via UnrealEditor.exe -ExecutePythonScript, UE 5.4 editor.
Only the /Game/House prefix is generated. Existing assets are preserved unless
the launcher explicitly sets COURT_REBUILD=1.
"""
from pathlib import Path
import unreal as u, json, os, shutil, traceback
ROOT=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
ART=ROOT/'SourceArt'
META=ROOT/'Content'/'CourtSource'/'Court.json'
OUT=ROOT/'Saved'/'HouseImport.json'
OUT.parent.mkdir(parents=True,exist_ok=True)
AS=u.EditorAssetLibrary
AT=u.AssetToolsHelpers.get_asset_tools()
ML=u.MaterialEditingLibrary
R=os.environ.get('COURT_REBUILD','')=='1'
REPORT=dict(ok=False,warnings=[],imported=[],built=0)
def checkpoint():
    OUT.write_text(json.dumps(REPORT,ensure_ascii=False,indent=2),encoding='utf-8')
def note(msg):
    u.log_warning('SecondCourt | '+msg)
    REPORT['warnings'].append(msg)
def guard(ok,reason):
    if not ok:raise RuntimeError(reason)
def ensure(dir):
    if not AS.does_directory_exist(dir):AS.make_directory(dir)
    return dir
def save(obj):
    guard(AS.save_loaded_asset(obj,only_if_is_dirty=False),'Save failed '+obj.get_path_name())
def asset(path):
    return AS.load_asset(path) if AS.does_asset_exist(path) else None
def task(path,folder):
    key=folder+'/'+path.stem
    if not R and AS.does_asset_exist(key):return None
    t=u.AssetImportTask()
    for k,v in dict(automated=True,save=True,async_=False,replace_existing=R,replace_existing_settings=R,
                    destination_path=folder,destination_name=path.stem,filename=str(path)).items():
        if k!='async_':t.set_editor_property(k,v)
    return t
def import_media():
    items=[]
    for suffix,dest in [('Maps/*.jpg','Tex'),('Wav/*.wav','Sound'),('Flash.ies','Light')]:
        folder=ensure('/Game/House/'+dest)
        for path in sorted(ART.glob(suffix)):
            if path.stem.endswith('_RM'):continue
            items.append((path,folder))
    for i in range(0,len(items),10):
        block=items[i:i+10]
        tasks=[task(p,f) for p,f in block]
        if any(tasks):AT.import_asset_tasks([t for t in tasks if t])
        for path,folder in block:
            key=folder+'/'+path.stem
            obj=asset(key)
            guard(obj is not None,'Import failed '+str(path)+' to '+key)
            if folder.endswith('/Tex'):
                if path.stem.endswith('_N'):
                    obj.set_editor_property('srgb',False)
                    obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
                    obj.set_editor_property('flip_green_channel',True)
                elif path.stem.endswith('_R'):
                    obj.set_editor_property('srgb',False)
                    obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
                else:
                    obj.set_editor_property('srgb',True)
                    obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_DEFAULT)
                save(obj)
            if folder.endswith('/Sound'):
                obj.set_editor_property('looping',path.stem in {'Air','Steam','Needle','Wall','Ballast','Yard'})
                save(obj)
            REPORT['imported'].append(key)
        checkpoint()

class Graph:
    def __init__(self,name):
        self.name=name
        folder=ensure('/Game/House/Mat')
        self.obj=asset(folder+'/'+name)
        self.skip=bool(self.obj and not R)
        if self.skip:return
        if not self.obj:self.obj=AT.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        guard(self.obj,'Material '+name+' could not be created')
        ML.delete_all_material_expressions(self.obj)
    def nd(self,kind,x,y,**kw):
        n=ML.create_material_expression(self.obj,getattr(u,'MaterialExpression'+kind),x,y)
        guard(n,'Node '+kind+' failed')
        for k,v in kw.items():n.set_editor_property(k,v)
        return n
    def edge(self,a,b,input_name='',output_name=''):
        ok=ML.connect_material_expressions(a,output_name,b,input_name)
        guard(ok,self.name+' edge '+a.get_name()+' -> '+b.get_name()+'.'+input_name)
    def out(self,v,prop,port=''):
        guard(ML.connect_material_property(v,port,getattr(u.MaterialProperty,'MP_'+prop)),self.name+' output '+prop)
    def mul(self,a,b,x,y):
        t=self.nd('Multiply',x,y)
        self.edge(a,t,'A');self.edge(b,t,'B')
        return t
    def f(self,k,value,x,y):
        return self.nd('ScalarParameter',x,y,parameter_name=k,default_value=float(value))
    def tex(self,key,x,y,mode='COLOR'):
        t=asset('/Game/House/Tex/'+key)
        guard(t,'Missing texture '+key)
        return self.nd('TextureSample',x,y,texture=t,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
    def end(self):
        ML.recompile_material(self.obj)
        save(self.obj)
def pbr(k,info):
    g=Graph('M_'+k)
    if g.skip:return
    tile=info['tile']
    if k in {'Indigo','Paper'}:g.obj.set_editor_property('two_sided',True)
    base=g.nd('VectorParameter',-1440,-230,parameter_name='Tint',default_value=u.LinearColor(*info['color'],1.0))
    v=g.nd('VertexColor',-1180,180)
    layer=g.mul(base,v,-865,-65)
    if tile:
        full=(ART/'Maps'/(tile+'_C.jpg')).exists()
        a=g.tex(tile+'_C' if full else tile,-1520,-584)
        if k=='CassetteB':
            m=g.nd('LinearInterpolate',-861,-582)
            g.edge(a,m,'A')
            g.edge(g.tex('CassetteRead',-1520,-939),m,'B')
            g.edge(g.f('Trace',0,-1134,-995),m,'Alpha')
            a=m
        layer=g.mul(a,layer,-555,-321)
    if k=='Snow':
        tv=g.f('Power',1,-976,-741)
        t=g.nd('Time',-1590,-981)
        uv=g.nd('TextureCoordinate',-1590,-1132)
        arr=u.CustomInput()
        arr.set_editor_property('input_name','UV')
        sec=u.CustomInput()
        sec.set_editor_property('input_name','T')
        code='float2 p=floor(UV*float2(265,203)); float salt=frac(52.982*frac(dot(p,float2(0.06711056,0.00583715))+.25103*floor(T*21))); return .19+.64*salt+.06*sin(UV.y*1294+T*27);'
        noise=g.nd('Custom',-1160,-1065,code=code,inputs=[arr,sec],output_type=u.CustomMaterialOutputType.CMOT_FLOAT1)
        g.edge(t,noise,'T');g.edge(uv,noise,'UV')
        on=g.mul(tv,noise,-824,-916)
        lumen=g.mul(layer,on,-614,-805)
        layer=g.mul(layer,g.f('Glass',.053,-981,-508),-465,-72)
    else:lumen=layer
    g.out(layer,'BASE_COLOR')
    metal=g.f('Metallic',info['metal'],-489,466);g.out(metal,'METALLIC')
    if tile and (ART/'Maps'/(tile+'_N.jpg')).is_file():
        normal=g.tex(tile+'_N',-1420,638,'NORMAL')
        blank=g.nd('Constant3Vector',-1420,938,constant=u.LinearColor(0,0,1,0))
        mix=g.nd('LinearInterpolate',-819,751)
        g.edge(blank,mix,'A');g.edge(normal,mix,'B');g.edge(g.f('Relief',info['bump'],-1250,1145),mix,'Alpha')
        n=g.nd('Normalize',-534,730);g.edge(mix,n);g.out(n,'NORMAL')
        rough=g.tex(tile+'_R',-1602,308,'MASKS')
        weighted=g.nd('Multiply',-994,352)
        g.edge(rough,weighted,'A','R')
        g.edge(g.f('Wear',info['rough']/dict(Lime=.827,Oil=.44,Wood=.425,Iron=.454,Cloth=.80,Stone=.423)[tile],-1370,418),weighted,'B')
        sat=g.nd('Saturate',-521,290);g.edge(weighted,sat);g.out(sat,'ROUGHNESS')
    else:g.out(g.f('Roughness',info['rough'],-403,289),'ROUGHNESS')
    if info['glow']:
        light=g.mul(lumen,g.f('Emission',info['glow']*(9 if k=='Snow' else 3.25),-666,-596),-249,-526)
        g.out(light,'EMISSIVE_COLOR')
    g.end()

def waterline():
    g=Graph('D_Waterline')
    if g.skip:return
    g.obj.set_editor_property('material_domain',u.MaterialDomain.MD_DEFERRED_DECAL)
    g.obj.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    uv=g.nd('TextureCoordinate',-1348,-114)
    patina=g.tex('Oil_R',-1350,295,'MASKS')
    dirt=g.tex('Lime_C',-1348,-572)
    tint=g.nd('VectorParameter',-1015,-416,parameter_name='Mildew',default_value=u.LinearColor(.041,.083,.052,1.0))
    g.out(g.mul(tint,dirt,-489,-453),'BASE_COLOR')
    pins=[]
    for name in ['UV','Grout']:
        pin=u.CustomInput()
        pin.set_editor_property('input_name',name)
        pins.append(pin)
    code="""float2 p=UV.xy*2.-1.;
float spots=frac(sin(dot(floor(UV.xy*float2(93.,56.)),float2(19.223,61.935)))*28193.1);
float warp=.071*sin(p.x*25.)+.042*sin(p.x*73.+2.)+.022*sin(p.x*137.);
float m=dot(p*float2(.98,.84),p*float2(.98,.84))+warp+.64*(Grout.r-.46);
float border=1.-smoothstep(.12,.92,m);
float fade=smoothstep(0.,.1,1.-max(abs(p.x),abs(p.y)));
return saturate(border*fade*(.41+spots*.39));"""
    erosion=g.nd('Custom',-757,101,code=code,inputs=pins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1)
    g.edge(uv,erosion,'UV')
    g.edge(patina,erosion,'Grout','R')
    g.out(g.mul(erosion,g.f('Opacity',.66,-710,290),-442,138),'OPACITY')
    g.out(g.f('Dampness',.626,-442,385),'ROUGHNESS')
    g.end()

def lens():
    g=Graph('PP_Peephole')
    if g.skip:return
    g.obj.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
    pos=g.nd('ScreenPosition',-1760,-167)
    ratio=g.f('Aspect',1.777778,-1660,280)
    def expr(code,ret,y):
        u0=u.CustomInput();u0.set_editor_property('input_name','TC')
        u1=u.CustomInput();u1.set_editor_property('input_name','Aspect')
        n=g.nd('Custom',-1090,y,code=code,inputs=[u0,u1],output_type=ret)
        g.edge(pos,n,'TC');g.edge(ratio,n,'Aspect')
        return n
    init='float2 a=float2(Aspect,1); float2 p=(TC.xy-.5)*a; float r=length(p)*2.; '
    warped=expr(init+'return saturate(.5+(p/a)*(.72+.30*r*r));',u.CustomMaterialOutputType.CMOT_FLOAT2,-277)
    iris=expr(init+'return (1.-smoothstep(.84,.952,r))*(1.-.38*r*r)+.051*exp(-abs(r-.957)*170.);',u.CustomMaterialOutputType.CMOT_FLOAT1,280)
    screen=g.nd('SceneTexture',-813,-204,scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    g.edge(warped,screen,'UVs')
    mask=g.nd('ComponentMask',-580,-180,r=True,g=True,b=True,a=False)
    g.edge(screen,mask)
    g.out(g.mul(mask,iris,-311,0),'EMISSIVE_COLOR')
    g.end()
def make_blueprint(name,base):
    where=ensure('/Game/House/Blueprints')
    bp=asset(where+'/'+name)
    if not bp:
        fac=u.BlueprintFactory()
        fac.set_editor_property('parent_class',base.static_class())
        bp=AT.create_asset(name,where,u.Blueprint,fac)
    guard(bp,'Blueprint creation failed '+name)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    save(bp)
    return bp
def particles():
    # Use only local templates installed with this engine. The source template is never edited.
    folder=ensure('/Game/House/FX')
    reg=u.AssetRegistryHelpers.get_asset_registry()
    reg.scan_paths_synchronous(['/Niagara'],force_rescan=False)
    pool=[]
    for item in reg.get_assets_by_path('/Niagara',recursive=True):
        if str(item.asset_class_path.asset_name)!='NiagaraSystem':continue
        path=str(item.package_name)
        if any(k in path.lower() for k in ['dust','floating','ambient','fountain','smoke','mist','sprite','hanging','steam']):
            pool.append(path)
    for name,terms in [('NS_Dust',('dust','floating','hanging','ambient','fountain')),('NS_Steam',('steam','mist','smoke','fountain')),('NS_Coal',('smoke','dust','fountain'))]:
        target=folder+'/'+name
        obj=asset(target)
        if not obj:
            best=next((p for term in terms for p in sorted(pool) if term in p.lower().split('/')[-1]),None)
            if best:
                obj=AS.duplicate_asset(best,target)
                REPORT.setdefault('particle_sources',{})[name]=best
        if obj and u.CourtAssetLibrary.configure_court_particles(obj):
            save(obj)
            REPORT.setdefault('gpu',[]).append(name)
        else:note('Local Niagara system unavailable for '+name+'. Runtime will use moving mesh particles.')
def run():
    data=json.loads((ART/'Court.json').read_text(encoding='utf8'))
    guard(data['unit']=='m' and data['version']==3,'Unexpected source version')
    guard((ART/'Court.bin').is_file(),'Missing Court.bin')
    META.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ART/'Court.json',META)
    for d in ['Geo','Tex','Mat','Light','Blueprints','Sound','FX']:ensure('/Game/House/'+d)
    with u.ScopedSlowTask(5+len(data['materials']),'二舍　三层　装配场景') as ui:
        ui.make_dialog(False)
        ui.enter_progress_frame(1,'导入扫描件和声音')
        import_media()
        for k,m in data['materials'].items():
            ui.enter_progress_frame(1,'材质 '+k)
            pbr(k,m)
        ui.enter_progress_frame(1,'猫眼光学')
        lens()
        waterline()
        ui.enter_progress_frame(1,'静态网格 / Nanite')
        REPORT['built']=u.CourtAssetLibrary.import_court_geometry(str(ART/'Court.json'),str(ART/'Court.bin'),R)
        guard(REPORT['built']==len(data['objects']),'Incomplete mesh pass')
        ui.enter_progress_frame(1,'粉尘与蒸汽')
        particles()
        ui.enter_progress_frame(1,'蓝图与完整性校验')
        make_blueprint('BP_CourtPawn',u.CourtPawn)
        make_blueprint('BP_CourtHUD',u.CourtHUD)
        for obj in data['objects']:
            path='/Game/House/Geo/SM_'+obj['name']
            guard(AS.does_asset_exist(path),'Missing '+path)
        REPORT['triangles']=data['triangles']
        REPORT['materials']=len(data['materials'])
        REPORT['ok']=True
        checkpoint()
        u.log('SECONDCOURT_IMPORT_OK '+str(OUT))
try:
    checkpoint()
    run()
except Exception:
    REPORT['error']=traceback.format_exc()
    checkpoint()
    u.log_error(REPORT['error'])
    raise
