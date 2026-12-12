func foo():
	var t = TYPE_NIL
	if !(
		t == TYPE_NIL
		|| t == TYPE_AABB
		# || t == TYPE_VECTOR2I
		# || t == TYPE_VECTOR3I
	):
		return
	if (
		t == TYPE_NIL
		or t == TYPE_AABB
		# or t == TYPE_VECTOR2I
	):
		pass
	var x = ((t + 1  # c1
	))
	var y = [1, 2][t + 1
		# c2
	]
	var callback = func(
		# c3
		arg
	):
		pass
