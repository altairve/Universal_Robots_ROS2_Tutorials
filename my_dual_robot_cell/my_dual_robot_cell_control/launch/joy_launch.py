"""
dual_arm_joy.launch.py

Launch file for a dual-arm system controlled by two joysticks.

Assumptions / conventions
──────────────────────────
  alice  arm  → /alice_arm  namespace, joy device /dev/input/js0, joy_topic: /alice_arm/joy
  bob arm  → /bob_arm namespace, joy device /dev/input/js1, joy_topic: /bob_arm/joy

Each joystick node publishes sensor_msgs/Joy messages that are consumed by
the corresponding arm's joy_teleop / MoveIt servo node (not started here –
add your arm controller nodes in the sections marked TODO).

Adjust the parameters below (device paths, deadzone, autorepeat_rate, etc.)
to match your hardware setup.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, LogInfo
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, PushRosNamespace


def generate_launch_description():

    # ── Tunable launch arguments ────────────────────────────────────────────
    alice_joy_dev_arg = DeclareLaunchArgument(
        "alice_joy_dev",
        default_value="/dev/input/js0",
        description="Device path for the alice arm joystick",
    )
    bob_joy_dev_arg = DeclareLaunchArgument(
        "bob_joy_dev",
        default_value="/dev/input/js1",
        description="Device path for the bob arm joystick",
    )
    deadzone_arg = DeclareLaunchArgument(
        "deadzone",
        default_value="0.05",
        description="Joystick axis deadzone (0.0 – 1.0)",
    )
    autorepeat_rate_arg = DeclareLaunchArgument(
        "autorepeat_rate",
        default_value="20.0",
        description="Rate (Hz) at which joy messages are republished when no new input arrives",
    )
    coalesce_interval_ms_arg = DeclareLaunchArgument(
        "coalesce_interval_ms",
        default_value="1",
        description="Coalesce interval in milliseconds to reduce redundant messages",
    )

    # ── Convenience substitutions ───────────────────────────────────────────
    alice_joy_dev       = LaunchConfiguration("alice_joy_dev")
    bob_joy_dev      = LaunchConfiguration("bob_joy_dev")
    deadzone           = LaunchConfiguration("deadzone")
    autorepeat_rate    = LaunchConfiguration("autorepeat_rate")
    coalesce_interval  = LaunchConfiguration("coalesce_interval_ms")

    # ── alice arm group ──────────────────────────────────────────────────────
    alice_arm_group = GroupAction(actions=[
        PushRosNamespace("alice_arm"),

        # Joy driver node – publishes to /alice_arm/joy
        Node(
            package="joy",
            executable="joy_node",
            name="joy_node",
            parameters=[{
                "device_name":         "",          # leave empty → use device_id
                "device_id":           0,           # matches js0
                "dev":                 alice_joy_dev,
                "deadzone":            deadzone,
                "autorepeat_rate":     autorepeat_rate,
                "coalesce_interval_ms": coalesce_interval,
            }],
            remappings=[
                ("joy",  "joy"),      # resolves to /alice_arm/joy
            ],
            output="screen",
        ),

        # ── TODO: add alice arm controller / teleop node here ──────────────
        # Example (joy_teleop):
        # Node(
        #     package="joy_teleop",
        #     executable="joy_teleop",
        #     name="joy_teleop",
        #     parameters=["config/alice_arm_teleop.yaml"],
        #     remappings=[("joy", "joy")],
        #     output="screen",
        # ),
        #
        # Example (MoveIt Servo):
        # Node(
        #     package="moveit_servo",
        #     executable="servo_node",
        #     name="servo_node",
        #     parameters=["config/alice_arm_servo.yaml"],
        #     output="screen",
        # ),
    ])

    # ── bob arm group ─────────────────────────────────────────────────────
    bob_arm_group = GroupAction(actions=[
        PushRosNamespace("bob_arm"),

        # Joy driver node – publishes to /bob_arm/joy
        Node(
            package="joy",
            executable="joy_node",
            name="joy_node",
            parameters=[{
                "device_name":         "",
                "device_id":           1,           # matches js1
                "dev":                 bob_joy_dev,
                "deadzone":            deadzone,
                "autorepeat_rate":     autorepeat_rate,
                "coalesce_interval_ms": coalesce_interval,
            }],
            remappings=[
                ("joy", "joy"),       # resolves to /bob_arm/joy
            ],
            output="screen",
        ),

        # ── TODO: add bob arm controller / teleop node here ─────────────
        # Node(
        #     package="joy_teleop",
        #     executable="joy_teleop",
        #     name="joy_teleop",
        #     parameters=["config/bob_arm_teleop.yaml"],
        #     remappings=[("joy", "joy")],
        #     output="screen",
        # ),
    ])

    # ── Assemble LaunchDescription ──────────────────────────────────────────
    return LaunchDescription([
        # Arguments
        alice_joy_dev_arg,
        bob_joy_dev_arg,
        deadzone_arg,
        autorepeat_rate_arg,
        coalesce_interval_ms_arg,

        # Info
        LogInfo(msg="[dual_arm_joy] Starting alice  joy_node on device: "),
        LogInfo(msg="[dual_arm_joy] Starting bob joy_node on device: "),

        # Arm groups
        alice_arm_group,
        bob_arm_group,
    ])