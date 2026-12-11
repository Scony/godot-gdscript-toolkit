extends   Node
var   a  =  1
# gdformat: off
const   MATRIX  =  [
	[1, 0, 0],
	[0, 1, 0],
	[0, 0, 1],
]


func   foo(  x,y  ):
	return   x+y
# gdformat: on
var   b  =  1
func   bar(  ):
	var   c  =  1
	# gdformat: off
	var   d  =  [  1,
	              2  ]
	# gdformat: on
	var   e  =  [
		1,
		# gdformat: off
		2,   3,
		# gdformat: on
		4,
	]
	#gdformat:off
	#  gdformat :  on
	var   f  =  1  # gdformat: off
	var   g  =  1
	# gdformat: offx
	var   h  =  1
