from .common import format_and_compare


def test_custom_inden():
    input_code = """
@tool
extends BTAction
## Moves the agent to the specified position, favoring horizontal movement. [br]
## Returns [code]SUCCESS[/code] when close to the target position (see [member tolerance]);
## otherwise returns [code]RUNNING[/code].

## Blackboard variable that stores the target position (Vector2)
@export var target_position_var := &"pos"

## Variable that stores desired speed (float)
@export var speed_var := &"speed"

## How close should the agent be to the target position to return SUCCESS.
@export var tolerance := 50.0

## Specifies the node to avoid (valid Node2D is expected).
## If not empty, agent will circle around the node while moving into position.
@export var avoid_var: StringName


func _generate_name() -> String:
    return (
        "Arrive  pos: %s%s"
        % [
            LimboUtility.decorate_var(target_position_var),
            "" if avoid_var.is_empty() else "  avoid: " + LimboUtility.decorate_var(avoid_var)
        ]
    )


func _tick(_delta: float) -> Status:
    var target_pos: Vector2 = blackboard.get_var(target_position_var, Vector2.ZERO)
    # Main check horizontal distance离
    if absf(agent.global_position.x - target_pos.x) < tolerance:
        return SUCCESS

    var speed: float = blackboard.get_var(speed_var, 10.0)
    var dir: Vector2 = Vector2.ZERO
    # Only consider the horizontal movement direction
    if agent.global_position.x < target_pos.x:
        dir.x = 1.0
    else:
        dir.x = -1.0

    # Avoid specifying nodes
    if not avoid_var.is_empty():
        var avoid_node: Node2D = blackboard.get_var(avoid_var)
        if is_instance_valid(avoid_node):
            var distance_vector: Vector2 = avoid_node.global_position - agent.global_position
            if dir.dot(distance_vector) > 0.0:
                var side := Vector2(dir.y, -dir.x).normalized()
                var strength: float = remap(distance_vector.length(), 200.0, 400.0, 1.0, 0.0)
                strength = clampf(strength, 0.0, 1.0)
                var avoidance := side * signf(-side.dot(distance_vector)) * strength

                dir += avoidance

    # move horizontally
    var desired_velocity: Vector2 = dir.normalized() * speed
    desired_velocity.y = 0 # Does not directly control vertical movement
    agent.move(desired_velocity)
    agent.update_facing()
    return RUNNING
"""
    expected_output_code = (
        input_code.lstrip("\n")
        .replace("    ", "  ")
        .replace(" # Does not", "  # Does not")
    )
    format_and_compare(input_code, expected_output_code, spaces_for_indent=2)
