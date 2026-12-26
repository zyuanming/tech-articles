extends SceneTree

func _initialize():
	call_deferred("run")

func v2(v):
	return [v.x, v.y]

func run():
	var layer = TileMapLayer.new()
	var ts = TileSet.new()
	ts.tile_size = Vector2i(128, 64)
	ts.tile_shape = TileSet.TILE_SHAPE_ISOMETRIC
	ts.tile_layout = TileSet.TILE_LAYOUT_DIAMOND_DOWN
	ts.tile_offset_axis = TileSet.TILE_OFFSET_AXIS_HORIZONTAL
	layer.tile_set = ts
	root.add_child(layer)
	var centers = []
	var points = []
	for i in range(-5,6):
		for j in range(-5,6):
			var c = Vector2i(i,j)
			var center = layer.map_to_local(c)
			centers.append({"cell":v2(c),"local":v2(center),"roundtrip":v2(layer.local_to_map(center))})
			for o in [Vector2(13,5),Vector2(-19,-4),Vector2(41,9),Vector2(-39,10)]:
				var p = center+o
				points.append({"local":v2(p),"cell":v2(layer.local_to_map(p))})
	var examples = []
	for p in [Vector2(143,130),Vector2(181,150),Vector2(-7,2),Vector2(128,128)]:
		examples.append({"local":v2(p),"cell":v2(layer.local_to_map(p))})
	layer.position = Vector2(200,100)
	layer.scale = Vector2(2,2)
	var chosen = Vector2(143,130)
	var global_p = layer.to_global(chosen)
	var recovered = layer.to_local(global_p)
	var result = {
		"engine":Engine.get_version_info().string,
		"size":v2(ts.tile_size),
		"layout":"TILE_LAYOUT_DIAMOND_DOWN",
		"origin":v2(layer.map_to_local(Vector2i.ZERO)),
		"centers":centers,"points":points,"examples":examples,
		"transform":{"position":v2(layer.position),"scale":v2(layer.scale),"global":v2(global_p),"local":v2(recovered),"correct":v2(layer.local_to_map(recovered)),"wrong":v2(layer.local_to_map(global_p))}
	}
	var f = FileAccess.open("res://godot-results.json",FileAccess.WRITE)
	f.store_string(JSON.stringify(result)+"\n")
	f.close()
	print(JSON.stringify({"engine":result.engine,"examples":examples,"transform":result.transform,"centers":centers.size(),"points":points.size()}))
	quit()
