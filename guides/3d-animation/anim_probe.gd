# anim_probe.gd - headless animation metrics for agents (Godot 4.4+).
# Usage:
#   godot --headless --script anim_probe.gd -- <model.glb|.tscn> <animation> [fps=30] \
#         [feet=BoneA,BoneB] [effector=BoneC] [contact_eps=0.02]
# Prints JSON: per-foot slide while planted, root travel, effector speed curve,
# detected holds (low-speed runs) and the peak-speed frame (candidate impact).
extends SceneTree

func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() < 2:
		push_error("usage: -- <model> <animation> [fps] [feet=A,B] [effector=C] [contact_eps=E]")
		quit(2); return
	var opts := {"fps": 30.0, "feet": "", "effector": "", "contact_eps": 0.02}
	for i in range(2, a.size()):
		var kv := a[i].split("=")
		if kv.size() == 2: opts[kv[0]] = kv[1]
		elif i == 2: opts["fps"] = a[i]
	var root := _load(a[0])
	if root == null: quit(3); return
	get_root().add_child(root)
	var player: AnimationPlayer = root.find_children("*", "AnimationPlayer", true, false)[0]
	var skel: Skeleton3D = root.find_children("*", "Skeleton3D", true, false)[0]
	if not player.has_animation(a[1]):
		print(JSON.stringify({"error": "no animation", "available": player.get_animation_list()}))
		quit(4); return
	var fps := float(opts["fps"])
	var feet: Array = _pick_feet(skel, str(opts["feet"]))
	var eff := _pick_effector(skel, str(opts["effector"]))
	var anim := player.get_animation(a[1])
	player.play(a[1]); player.pause()
	var n := int(ceil(anim.length * fps)) + 1
	var track := {}  # bone name -> Array[Vector3]
	for b in feet + [eff, skel.get_bone_name(0)]: track[b] = []
	for f in n:
		player.seek(min(f / fps, anim.length), true)
		player.advance(0.0)
		for b in track.keys():
			var idx := skel.find_bone(b)
			track[b].append((skel.global_transform * _global_pose(skel, idx)).origin)
	var out := {"animation": a[1], "length_s": anim.length, "fps": fps, "frames": n,
		"feet": {}, "root_bone": skel.get_bone_name(0), "effector": eff}
	var eps := float(opts["contact_eps"])
	for b in feet:
		out["feet"][b] = _foot_slide(track[b], eps, fps)
	var rt: Array = track[skel.get_bone_name(0)]
	out["root_travel_xz"] = Vector2(rt[-1].x - rt[0].x, rt[-1].z - rt[0].z).length()
	out["effector_motion"] = _speed_profile(track[eff], fps)
	print(JSON.stringify(out, "  "))
	quit(0)

func _load(path: String) -> Node:
	if path.ends_with(".tscn") or path.ends_with(".scn"):
		return load(path).instantiate()
	var doc := GLTFDocument.new(); var st := GLTFState.new()
	if doc.append_from_file(path, st) != OK:
		push_error("cannot load " + path); return null
	return doc.generate_scene(st)

func _pick_feet(skel: Skeleton3D, given: String) -> Array:
	if given != "": return Array(given.split(","))
	var found := []
	for i in skel.get_bone_count():
		var nm := skel.get_bone_name(i)
		if nm.to_lower().contains("foot") or nm.to_lower().contains("ankle"): found.append(nm)
	if found.is_empty():  # fall back to the lowest two leaf bones in the rest pose
		var leaves := []
		for i in skel.get_bone_count():
			if skel.get_bone_children(i).is_empty(): leaves.append(i)
		leaves.sort_custom(func(x, y): return skel.get_bone_global_rest(x).origin.y < skel.get_bone_global_rest(y).origin.y)
		for i in leaves.slice(0, 2): found.append(skel.get_bone_name(i))
	return found

func _pick_effector(skel: Skeleton3D, given: String) -> String:
	if given != "": return given
	for i in skel.get_bone_count():
		var nm := skel.get_bone_name(i).to_lower()
		if nm.contains("hand") or nm.contains("wrist"): return skel.get_bone_name(i)
	return skel.get_bone_name(skel.get_bone_count() - 1)

func _foot_slide(p: Array, eps: float, fps: float) -> Dictionary:
	var floor_y := INF
	for v in p: floor_y = min(floor_y, v.y)
	var planted := 0; var slide := 0.0; var worst := 0.0
	for i in range(1, p.size()):
		if p[i].y <= floor_y + eps and p[i - 1].y <= floor_y + eps:
			planted += 1
			var d := Vector2(p[i].x - p[i - 1].x, p[i].z - p[i - 1].z).length()
			slide += d; worst = max(worst, d * fps)
	return {"planted_frames": planted, "slide_total_m": snappedf(slide, 0.0001),
		"slide_max_speed_mps": snappedf(worst, 0.001), "floor_y": snappedf(floor_y, 0.0001)}

func _speed_profile(p: Array, fps: float) -> Dictionary:
	var sp := [0.0]
	for i in range(1, p.size()): sp.append(p[i].distance_to(p[i - 1]) * fps)
	var peak := 0
	for i in sp.size(): if sp[i] > sp[peak]: peak = i
	var thr: float = sp[peak] * 0.1
	var holds := []; var start := -1
	for i in sp.size():
		if sp[i] < thr and start < 0: start = i
		if (sp[i] >= thr or i == sp.size() - 1) and start >= 0:
			var end := i if sp[i] >= thr else i + 1
			if end - start >= 2: holds.append([start, end - 1])
			start = -1
	var bars := " .:-=+*#%@"
	var spark := ""
	for s in sp: spark += bars[clampi(int(s / max(sp[peak], 1e-6) * 9.0), 0, 9)]
	return {"peak_frame": peak, "peak_speed_mps": snappedf(sp[peak], 0.001),
		"holds_frames": holds, "speed_spark": spark}

# Chain local poses up the hierarchy. Skeleton3D's cached global pose is only
# refreshed on a processed frame, so a stepped headless loop computes it here.
# (Skeleton modifiers such as IK or spring bones are not included.)
func _global_pose(skel: Skeleton3D, idx: int) -> Transform3D:
	var t := skel.get_bone_pose(idx)
	var parent := skel.get_bone_parent(idx)
	while parent >= 0:
		t = skel.get_bone_pose(parent) * t
		parent = skel.get_bone_parent(parent)
	return t
