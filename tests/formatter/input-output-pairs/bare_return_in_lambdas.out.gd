func foo():
	var x = func(): return
	var y = func(): return
	bar(func(): return, true)
	bar(
		func():
			pass
			return,
		true
	)


func bar(_f, _b):
	pass
