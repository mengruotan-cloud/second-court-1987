"""Run inside Blender 4.5 against a fresh Build307 full output, not an open production scene."""
import bpy,sys,json,math
from pathlib import Path
import numpy as np
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
D=Path(args[0]).resolve()
data=json.loads((D/'Court.json').read_text(encoding='utf8'))
def sample(label,native):
    scene=bpy.context.scene
    objects=[o for o in scene.objects if o.type=='MESH']
    assert len(objects)>100
    counts={'meshes':len(objects),'triangles':0,'bevels':0,'at_origin':0,'uv':0,'materials':0,'vertices':0,'nonfinite':0,'backNormals':0}
    minv=np.array([1e5]*3);maxv=-minv
    for ob in objects:
        m=ob.data
        mins=np.min(np.array(ob.bound_box),axis=0)
        high=np.max(np.array(ob.bound_box),axis=0)
        if np.max(np.abs(((mins[0]+high[0])*.5,(mins[1]+high[1])*.5,mins[2])))<.000151:counts['at_origin']+=1
        if native and np.max(np.abs(((mins[0]+high[0])*.5,(mins[1]+high[1])*.5,mins[2])))>=.000151:
            print('pivot',ob.name, ((mins[0]+high[0])*.5,(mins[1]+high[1])*.5,mins[2]),flush=True)
        if native:
            assert max((abs(v-1) for v in ob.scale))<1e-6
            assert max((abs(v) for v in ob.rotation_euler))<1e-6
            assert 'Patina' in m.color_attributes and 'assembly' in ob
        counts['uv']+=int(len(m.uv_layers)>=2)
        counts['bevels']+=int(any(b.type=='BEVEL' for b in ob.modifiers))
        counts['materials']+=int(len(m.materials)>=1)
        counts['vertices']+=len(m.vertices)
        m.calc_loop_triangles()
        counts['triangles']+=len(m.loop_triangles)
        for layer in m.uv_layers:
            a=np.zeros(len(layer.data)*2,'f')
            layer.data.foreach_get('uv',a)
            counts['nonfinite']+=int(not np.isfinite(a).all())
        world_bounds=np.array([tuple(ob.matrix_world@Vector(q)) for q in ob.bound_box])
        minv=np.minimum(minv,world_bounds.min(0));maxv=np.maximum(maxv,world_bounds.max(0))
        if not native:
            N=np.empty((len(m.loops),3),'f')
            m.corner_normals.foreach_get('vector',N.reshape(-1))
            tri=np.empty((len(m.loop_triangles),3),'i')
            m.loop_triangles.foreach_get('loops',tri.reshape(-1))
            F=np.empty((len(m.loop_triangles),3),'f')
            m.loop_triangles.foreach_get('normal',F.reshape(-1))
            counts['backNormals']+=int((np.sum(N[tri].mean(1)*F,1)<-.35).sum())
    counts['bounds']=[minv.tolist(),maxv.tolist()]
    print(label,counts,flush=True)
    assert counts['uv']==len(objects) and counts['materials']==len(objects) and counts['nonfinite']==0
    if native:assert counts['bevels']>120
    return counts
def check_native():
    bpy.ops.wm.open_mainfile(filepath=str(D/'House307.blend'),load_ui=False)
    info=sample('BLEND',True)
    packed=[im for im in bpy.data.images if im.packed_file]
    assert len(packed)>=50
    assert all(m.node_tree is not None and any(q.type=='BSDF_PRINCIPLED' for q in m.node_tree.nodes) for m in bpy.data.materials if m.name.startswith('M307_'))
    print('packed',len(packed),'assemblies',len(data['objects']),'materials',len(data['materials']),flush=True)
    return info
def check_fbx(pre):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(D/'House307.fbx'),use_image_search=False,use_custom_normals=True,ignore_leaf_bones=True)
    bpy.context.view_layer.update()
    after=sample('FBX',False)
    linked={n.image for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
    resolved=[img for img in linked if img.packed_file or Path(bpy.path.abspath(img.filepath)).is_file()]
    print('FBX maps',len(linked),'embedded or resolved',len(resolved),flush=True)
    after['imageRefs']=len(linked)
    after['resolved']=len(resolved)
    assert len(linked)>=105 and len(resolved)==len(linked),'FBX texture payload incomplete'
    delta=abs(np.array(pre['bounds'])-np.array(after['bounds'])).max()
    print('FBX world bounds change in m',delta,'raw triangle delta vs nondegenerate count',after['triangles']-data['triangles'],flush=True)
    assert pre['meshes']==after['meshes'] and delta<.011
    assert abs(after['triangles']/data['triangles']-1)<.01
    return after
def check_stream():
    wrong=0
    for obj in data['objects']:
        V=np.fromfile(D/'Court.bin',dtype='<f4',count=obj['n']*13,offset=obj['v']).reshape(-1,13)
        assert np.isfinite(V).all()
        N=V[:,3:6]
        assert (abs(np.linalg.norm(N,axis=1)-1)<.001).all()
        mins=V[:,:3].min(0)
        high=V[:,:3].max(0)
        assert max(abs(v) for v in (mins[2],.5*(mins[0]+high[0]),.5*(mins[1]+high[1])))<.00005
        for group in obj['groups']:
            ix=np.fromfile(D/'Court.bin',dtype='<u4',count=group['count'],offset=group['offset']).reshape(-1,3)
            a,b,c=V[ix,:3].transpose(1,0,2)
            normals=np.cross(b-a,c-a)
            n=(np.einsum('ij,ij->i',normals,N[ix].mean(1))< -1e-9).sum()
            if n and wrong<20: print(obj['name'],group['slot'],'opposed',n,flush=True)
            wrong+=int(n)
    print('Corner normal reversals',wrong,flush=True)
    return wrong
native=check_native()
fbx=check_fbx(native)
wrong=check_stream()
if len(args)>1:
    Path(args[1]).write_text(json.dumps(dict(blend=native,fbx=fbx,rtOpposed=wrong),ensure_ascii=False,indent=2),encoding='utf8')
assert native['at_origin']==native['meshes'] and fbx['at_origin']==fbx['meshes']
assert wrong==0 and fbx['backNormals']==0, 'Fix exported corner normals before delivery'
print('Finished asset check',flush=True)
