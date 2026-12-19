extends RefCounted


func build(name: String, raw: String, doc: String) -> Dictionary:
	return {
		"test_entry" = name,
		"full_stack" = [1, 2, 3],
		"pattern" = raw,
		"doc" = doc,
	}


func consume(d: Dictionary) -> String:
	return d["test_entry"]
