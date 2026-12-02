# ==============================================================================
# Wildewood Robotics — Team 97379A
# 2026-2027 VIQRC "Level Up" — Hero Bot "Flop" Starter Program (VEX IQ 2nd Gen)
# ==============================================================================
# Recommended Brain Slot:
#   Slot 1 -> Driver Control (stable competition code)
#   Slot 4-7 -> Sandbox (use these slots while testing changes tonight!)
#
# TIP: Before downloading, check the PORT CONFIGURATION section below to verify
#      each motor/sensor matches the physical Smart Cable ports on your robot!
# ==============================================================================

from vex import *

# ------------------------------------------------------------------------------
# 1. HARDWARE & PORT CONFIGURATION  <-- UPDATE PORTS TO MATCH YOUR ROBOT WIRING
# ------------------------------------------------------------------------------
brain = Brain()
controller = Controller()
brain_inertial = Inertial()

# Drivetrain motors (check reverse True/False if a side spins backward)
left_drive_motor = Motor(Ports.PORT1, False)
right_drive_motor = Motor(Ports.PORT6, True)
drivetrain = SmartDrive(
    left_drive_motor,
    right_drive_motor,
    brain_inertial,
    200,   # Wheel travel in mm (200mm = standard VEX IQ omni/travel wheel)
    173,   # Track width in mm (distance between left & right wheel centers)
    130,   # Wheelbase in mm (distance between front & rear axles)
    MM,
    1.0    # External gear ratio (1.0 = direct drive)
)

# Manipulator motors (Flop Hero Bot: Arm + Bean-Bag Intake)
arm_motor = Motor(Ports.PORT12, False)
intake_motor = Motor(Ports.PORT11 , False)

# Optional front bumper sensor (set to your port if installed)
# front_bumper = Bumper(Ports.PORT3)

# ------------------------------------------------------------------------------
# 2. TUNABLE CONSTANTS (Great first parameters for students to iterate on!)
# ------------------------------------------------------------------------------
DEADBAND = 5            # Ignore joystick drift below 5%
NORMAL_DRIVE_SPEED = 100
SLOW_DRIVE_SPEED = 45   # Precision mode for lining up on Level Up pyramid goals
ARM_SPEED = 75          # Arm speed (%)
INTAKE_SPEED = 90       # Intake speed (%)
DRIVE_MODE = "ARCADE"   # Change to "TANK" if your driver prefers Tank Drive

# ------------------------------------------------------------------------------
# 3. HELPER FUNCTIONS
# ------------------------------------------------------------------------------
def apply_deadband(value, threshold=DEADBAND):
    """Returns 0 if joystick value is within the deadband."""
    return 0 if abs(value) < threshold else value


def setup_robot():
    """Initializes motor stopping modes, velocities, and Brain display."""
    arm_motor.set_stopping(HOLD)      # Prevents arm from drooping under load
    intake_motor.set_stopping(HOLD)
    left_drive_motor.set_stopping(BRAKE)
    right_drive_motor.set_stopping(BRAKE)

    arm_motor.set_velocity(ARM_SPEED, PERCENT)
    intake_motor.set_velocity(INTAKE_SPEED, PERCENT)

    brain.screen.clear_screen()
    brain.screen.set_cursor(1, 1)
    brain.screen.print("Team 97379A - Level Up")
    brain.screen.set_cursor(2, 1)
    brain.screen.print("Calibrating Gyro...")
    brain_inertial.calibrate()
    while brain_inertial.is_calibrating():
        wait(50, MSEC)
    brain.screen.set_cursor(2, 1)
    brain.screen.print("Ready! Mode: " + DRIVE_MODE)


def update_brain_hud(slow_mode):
    """Displays live telemetry on the VEX IQ 2nd Gen Brain screen."""
    brain.screen.set_cursor(3, 1)
    brain.screen.print("Batt: " + str(brain.battery.capacity()) + "%   ")
    brain.screen.set_cursor(4, 1)
    speed_label = "SLOW (45%)" if slow_mode else "FULL (100%)"
    brain.screen.print("Speed: " + speed_label + "  ")
    brain.screen.set_cursor(5, 1)
    brain.screen.print("Arm Deg: " + str(round(arm_motor.position(DEGREES))) + "    ")


# ------------------------------------------------------------------------------
# 4. DRIVER CONTROL (Slot 1)
#    Controls:
#      - Left/Right Joysticks : Drive (Split Arcade or Tank)
#      - L-Up / L-Down        : Raise / Lower Arm
#      - R-Up / R-Down        : Intake In / Out
#      - E-Up                 : Toggle Precision Slow Mode (45% speed)
# ------------------------------------------------------------------------------
def driver_control():
    slow_mode = False
    e_up_was_pressed = False
    hud_counter = 0

    while True:
        # Toggle Precision Slow Mode on E-Up press (edge-triggered)
        e_up_now = controller.buttonEUp.pressing()
        if e_up_now and not e_up_was_pressed:
            slow_mode = not slow_mode
            # brain.play_sound(SoundType.TADA if not slow_mode else SoundType.DOORBELL)
        e_up_was_pressed = e_up_now

        scale = (SLOW_DRIVE_SPEED / 100.0) if slow_mode else (NORMAL_DRIVE_SPEED / 100.0)

        # --- Drivetrain Control ---
        if DRIVE_MODE == "TANK":
            left_power = apply_deadband(controller.axisA.position()) * scale
            right_power = apply_deadband(controller.axisD.position()) * scale
        else:
            # Split Arcade: Left stick (Axis A) = Forward/Back, Right stick (Axis C) = Turn
            forward = apply_deadband(controller.axisA.position())
            turn = apply_deadband(controller.axisC.position())
            left_power = (forward + turn) * scale
            right_power = (forward - turn) * scale

        left_drive_motor.spin(FORWARD, left_power, PERCENT)
        right_drive_motor.spin(FORWARD, right_power, PERCENT)

        # --- Arm Control (L-Up / L-Down) ---
        if controller.buttonLUp.pressing():
            arm_motor.spin(FORWARD, ARM_SPEED, PERCENT)
        elif controller.buttonLDown.pressing():
            arm_motor.spin(REVERSE, ARM_SPEED, PERCENT)
        else:
            arm_motor.stop()

        # --- Intake Control (R-Up / R-Down) ---
        if controller.buttonRUp.pressing():
            intake_motor.spin(FORWARD, INTAKE_SPEED, PERCENT)
        elif controller.buttonRDown.pressing():
            intake_motor.spin(REVERSE, INTAKE_SPEED, PERCENT)
        else:
            intake_motor.stop()

        # Refresh Brain screen every ~200ms (avoids slowing down the control loop)
        hud_counter += 1
        if hud_counter >= 10:
            update_brain_hud(slow_mode)
            hud_counter = 0

        wait(20, MSEC)


# ------------------------------------------------------------------------------
# 5. AUTONOMOUS SKILLS STARTER (Copy into a Slot 2/4 project to iterate!)
# ------------------------------------------------------------------------------
def autonomous_skills_starter():
    """Simple example autonomous routine for students to test and expand."""
    drivetrain.set_drive_velocity(60, PERCENT)
    drivetrain.set_turn_velocity(45, PERCENT)

    # Example Step 1: Start intake & drive forward 300 mm to collect a bean bag
    intake_motor.spin(FORWARD, INTAKE_SPEED, PERCENT)
    drivetrain.drive_for(FORWARD, 300, MM)
    wait(300, MSEC)
    intake_motor.stop()

    # Example Step 2: Turn 90 degrees right toward a goal
    drivetrain.turn_for(RIGHT, 90, DEGREES)

    # Example Step 3: Raise arm, drive forward, and outtake to score
    arm_motor.spin_for(FORWARD, 180, DEGREES)
    drivetrain.drive_for(FORWARD, 200, MM)
    intake_motor.spin_for(REVERSE, 360, DEGREES)

    # Example Step 4: Back away safely
    drivetrain.drive_for(REVERSE, 150, MM)


# ------------------------------------------------------------------------------
# 6. MAIN ENTRY POINT
# ------------------------------------------------------------------------------
setup_robot()

# Run Driver Control by default (swap to autonomous_skills_starter() to test Auto!)
driver_control()
