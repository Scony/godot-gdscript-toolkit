func foo():
	var x = 1
	var a = +x
	var b = + x
	var c = +foo()
	var d = -+x
	var e = +-x
	var f = 1 + +x
	var g = +x.y[0]
	var h = +(1)
	return (
		+ foo()
		- foo()
	)
