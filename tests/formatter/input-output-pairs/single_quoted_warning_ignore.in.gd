@warning_ignore('unused_parameter')
func foo(x):
	pass


@warning_ignore('unused_parameter', 'shadowed_variable')
func bar(x):
	pass


class X:
	@warning_ignore('unused_parameter')
	static func baz(x):
		pass
