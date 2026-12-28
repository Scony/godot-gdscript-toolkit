extends Node

const TEXT = \
	# comment 1
	"""first
second"""

var delegated: set \
	# comment 2
	= set_delegated


func set_delegated(_value):
	pass


func conditions(a, b, c):
	if a \
			# comment 3
			and (b or c) \

			# comment 4
			# comment 5
			and c:
		pass
	while a and \
		# comment 6
		b:
			pass
	return a \
		# comment 7
		or b


func calls(a: String):
	var x = a.replace("a", "b") \
		# comment 8
		.replace("b", "c")
	x += "abc" \
		# comment 9
		+ "def"

	x = \
		# comment 10
		a

	print(x)
	return \
		# comment 11
		a
