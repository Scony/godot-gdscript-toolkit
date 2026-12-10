extends Node

@warning_ignore_start("unused_signal")
signal a

@warning_ignore_start("unused_private_class_variable")

var _x


@warning_ignore_restore("unused_signal", "unused_private_class_variable")
signal b


func foo():
	@warning_ignore_start("unused_variable")
	var y = 1
	@warning_ignore_restore("unused_variable")


class Inner:
	@warning_ignore_start("unused_signal")
	signal c
