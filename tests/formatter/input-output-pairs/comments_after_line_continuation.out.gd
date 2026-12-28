extends Node

const TEXT = """first
second"""
# comment 1

var delegated:
	set = set_delegated
	# comment 2


func set_delegated(_value):
	pass


func conditions(a, b, c):
	if (
		a
		# comment 3
		and (b or c)
		# comment 4
		# comment 5
		and c
	):
		pass
	while (
		a
		# comment 6
		and b
	):
		pass
	return (
		a
		# comment 7
		or b
	)


func calls(a: String):
	var x = (
		a
		. replace("a", "b")
		# comment 8
		. replace("b", "c")
	)
	x += (
		"abc"
		# comment 9
		+ "def"
	)

	x = a
	# comment 10

	print(x)
	return a
	# comment 11
