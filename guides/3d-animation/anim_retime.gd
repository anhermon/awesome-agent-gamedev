# anim_retime.gd - time-warp helpers for imported clips (Godot 4.x).
# Adds the timing a library clip lacks: a pose hold before the strike and a
# faster strike, without touching the poses. Works on a duplicate so the
# imported resource stays untouched; save the result with ResourceSaver.
class_name AnimRetime

# Freeze the pose at time `at` for `hold` seconds; later keys shift right.
static func insert_hold(src: Animation, at: float, hold: float) -> Animation:
	return warp(src, [[0.0, 0.0], [at, at], [src.length, src.length + hold]], at, hold)

# Scale the segment [t0, t1] by `factor` (0.5 = twice as fast).
static func scale_segment(src: Animation, t0: float, t1: float, factor: float) -> Animation:
	var d := (t1 - t0) * (factor - 1.0)
	return warp(src, [[0.0, 0.0], [t0, t0], [t1, t1 + d], [src.length, src.length + d]])

# Piecewise-linear time map over every key. `pairs` is [[src_t, dst_t], ...];
# an optional hold inserts a copy of the pose at `hold_at` (so the hold is flat).
static func warp(src: Animation, pairs: Array, hold_at := -1.0, hold := 0.0) -> Animation:
	var out: Animation = src.duplicate(true)
	for tr in out.get_track_count():
		var keys := []
		for k in out.track_get_key_count(tr):
			keys.append([out.track_get_key_time(tr, k), out.track_get_key_value(tr, k),
				out.track_get_key_transition(tr, k)])
		var held = _sample(src, tr, hold_at) if hold > 0.0 else null
		while out.track_get_key_count(tr) > 0: out.track_remove_key(tr, 0)
		for kv in keys:
			var t: float = kv[0]
			var nt := _map(pairs, t) if (hold <= 0.0 or t <= hold_at) else t + hold
			out.track_insert_key(tr, nt, kv[1], kv[2])
		if held != null:
			out.track_insert_key(tr, hold_at, held)
			out.track_insert_key(tr, hold_at + hold, held)
	out.length = _map(pairs, src.length) if hold <= 0.0 else src.length + hold
	return out

static func _map(pairs: Array, t: float) -> float:
	for i in range(1, pairs.size()):
		var a: Array = pairs[i - 1]; var b: Array = pairs[i]
		if t <= b[0]:
			var span: float = max(b[0] - a[0], 1e-6)
			return a[1] + (t - a[0]) / span * (b[1] - a[1])
	return pairs[-1][1]

static func _sample(a: Animation, tr: int, t: float):
	match a.track_get_type(tr):
		Animation.TYPE_POSITION_3D: return a.position_track_interpolate(tr, t)
		Animation.TYPE_ROTATION_3D: return a.rotation_track_interpolate(tr, t)
		Animation.TYPE_SCALE_3D: return a.scale_track_interpolate(tr, t)
		Animation.TYPE_BLEND_SHAPE: return a.blend_shape_track_interpolate(tr, t)
		Animation.TYPE_VALUE: return a.value_track_interpolate(tr, t)
	return null
