## A top-level docstring for this file.
extends Node


## Performs a simple action on the agent blackboard.
func do_something() -> void:
	var actions: Array[Dictionary] = [
		{
			"name": "MyAction",
			"cost_callable": func(_agent: Dictionary, _world: Dictionary) -> float:
				return 1.0,
			"effect_callable": func(agent: Dictionary, _world: Dictionary) -> void:
				var x = agent.get("value", 0)
				agent["value"] = x + 1,
		}
	]
	print(actions)
