import bpy,os,glob,numpy as np,pathlib,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
for filename in sorted(glob.glob(os.environ['TEMP_M']+'/SM_*.npz')):
 n=pathlib.Path(filename).stem
 if '--' in sys.argv and n not in sys.argv[sys.argv.index('--')+1:]:continue
 mesh=bpy.data.meshes.new(n);o=bpy.data.objects.new(n,mesh);sc.collection.objects.link(o)
 bpy.context.view_layer.objects.active=o;o.select_set(True)
 a=np.load(filename)
 verts=a['v']*[100.,-100.,100.];faces=np.ascontiguousarray(a['f'][:,::-1],dtype='i')
 mesh.vertices.add(len(verts));mesh.vertices.foreach_set('co',np.asarray(verts,'f').ravel())
 mesh.loops.add(faces.size);mesh.loops.foreach_set('vertex_index',faces.ravel())
 mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i'))
 mesh.update()
 uv=mesh.uv_layers.new(name='UVMap')
 xy=a['uv'].copy();xy[:,1]=1-xy[:,1];uv.data.foreach_set('uv',xy[faces.ravel()].ravel())
 col=mesh.color_attributes.new(name='Mask',type='FLOAT_COLOR',domain='POINT')
 col.data.foreach_set('color',np.column_stack([a['col'],np.ones(len(verts),'f')]).ravel())
 mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
 mesh.update();mesh.materials.append(bpy.data.materials.new('Field'))
 bpy.ops.export_scene.fbx(filepath=os.path.join(os.environ['ME'],n+'.fbx'),object_types={'MESH'},use_selection=True,bake_anim=False,axis_forward='-Z',axis_up='Y',mesh_smooth_type='FACE',colors_type='LINEAR')
 bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
