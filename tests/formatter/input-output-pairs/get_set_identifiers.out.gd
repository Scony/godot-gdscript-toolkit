extends Node

var values := []:
	get:
		return values
	set(value):
		values = value


func collect(get):
	var set := get
	for item in set:
		print(item)


func iterate():
	for set in [[1]]:
		print(set)


func reset():
	print(get("values"), self.get("values"))
	set("values", [])
	self.set("values", [])
