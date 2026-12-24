func foo():
	bar(
		func():
			x()
			y(),
		[
			# comment 1
			1
		]
	)
	bar(
		func():
			if x:
				y(),  # comment 2
				# comment 3
		func(): y()
		# comment 4
	)
	(
		bar(
			func():
				x()
				y()
		)
		. baz(
			[
				# comment 5
				1
			]
		)
	)
