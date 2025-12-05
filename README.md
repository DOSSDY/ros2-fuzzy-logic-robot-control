# TurtleBot Control: Fuzzy Logic Controller & PID Tuning

This repository contains ROS2 (Robot Operating System 2) implementations for controlling a TurtleBot using two different control strategies:
1. **Fuzzy Logic Controller** - For obstacle avoidance and right wall following
2. **PID Controller** - For precise wall following with tuned parameters

## 📁 Project Structure

```
Robotic/
└── turtulebot/
    └── src/
        ├── Fuzzy/
        │   ├── config.py              # Fuzzy logic configuration (membership functions, rules)
        │   ├── fuzyy_logic.py        # Core fuzzy logic functions (membership, defuzzification)
        │   ├── move_robot_oa.py      # Obstacle avoidance using fuzzy logic
        │   ├── move_robot_re.py      # Right wall following using fuzzy logic
        │   ├── move_robot.py          # General robot movement controller
        │   ├── OA.fis                 # Fuzzy Inference System file for obstacle avoidance
        │   └── RE.fis                 # Fuzzy Inference System file for right wall following
        └── PID/
            ├── PIDcontrol.py         # PID controller implementation
            └── PID_rightwall.py      # Right wall following using PID control
```

## 📋 Overview

This project implements two control strategies for autonomous robot navigation:

### 1. Fuzzy Logic Controller

**Features:**
- **Obstacle Avoidance**: Uses fuzzy rules to navigate around obstacles
- **Right Wall Following**: Maintains distance from right wall using fuzzy logic
- **Triangular Membership Functions**: For sensor readings (near, medium, far)
- **Rule-Based System**: Comprehensive rule tables for different scenarios
- **Defuzzification**: Converts fuzzy outputs to crisp control values

**Key Components:**
- Membership function calculation
- Firing strength computation
- Centroid-based defuzzification
- Multi-sensor fusion (Front Right Sensor, Front Sensor, Front Left Sensor)

### 2. PID Controller

**Features:**
- **Proportional-Integral-Derivative Control**: Classic control algorithm
- **Right Wall Following**: Maintains target distance from wall
- **Tuned Parameters**: Optimized Kp, Ki, Kd values
- **Real-time Adjustment**: Continuous error correction

**Key Components:**
- Error calculation
- Proportional, Integral, Derivative terms
- Output clamping for safety

## 🔬 Fuzzy Logic Implementation

### Membership Functions

**Sensor Ranges (Obstacle Avoidance):**
- **Front Right Sensor (FRS)**: near [0.0, 0.25, 0.6], medium [0.25, 0.6, 0.7], far [0.6, 0.7, 1.0]
- **Front Sensor (FS)**: near [0.0, 0.25, 0.75], medium [0.25, 0.75, 0.85], far [0.75, 0.85, 1.0]
- **Front Left Sensor (FLS)**: near [0.0, 0.25, 0.6], medium [0.25, 0.6, 0.7], far [0.6, 0.7, 1.0]

**Sensor Ranges (Right Wall Following):**
- **Front Right Sensor (FRS)**: near [0, 0.6, 0.65], medium [0.6, 0.65, 0.7], far [0.65, 0.7, 1]
- **Back Right Sensor (BRS)**: near [0, 0.6, 0.65], medium [0.6, 0.65, 0.7], far [0.65, 0.7, 1]

### Output Ranges

**Speed:**
- slow: [0.01, 0.05, 0.1]
- medium: [0.1, 0.15, 0.2]
- high: [0.2, 0.25, 0.3]

**Direction:**
- left: [-0.3, -0.2, -0.1]
- straight: [-0.1, 0, 0.1]
- right: [0.1, 0.2, 0.3]

### Rule Tables

**Obstacle Avoidance Rules:**
- 27 rules covering all combinations of FRS, FS, and FLS sensor states
- Rules determine speed and direction based on obstacle proximity

**Right Wall Following Rules:**
- 9 rules covering combinations of FRS and BRS sensor states
- Rules maintain optimal distance from right wall

### Defuzzification

Uses **centroid method** (weighted average):
```
crisp_value = Σ(firing_strength × centroid) / Σ(firing_strength)
```

**Centroids:**
- Speed: slow=0.05, medium=0.15, high=0.25
- Direction: left=-0.2, straight=0, right=0.2

## 🎛️ PID Controller Implementation

### PID Parameters

**Current Tuning:**
- **Kp (Proportional)**: 0.55
- **Ki (Integral)**: 0
- **Kd (Derivative)**: 0
- **Setpoint**: 0.6 meters (target distance from wall)

### PID Algorithm

```python
error = setpoint - current_value
proportional = Kp × error
integral += error
derivative = Kd × (error - previous_error)
output = proportional + (Ki × integral) + derivative
```

### Tuning Strategy

1. **Start with P-only control** (Ki=0, Kd=0)
2. **Adjust Kp** to reduce steady-state error
3. **Add Ki** if persistent offset exists
4. **Add Kd** to reduce oscillations and improve stability

## 🛠️ Dependencies

### ROS2 Requirements
- **ROS2** (Humble/Iron/Jazzy recommended)
- **rclpy** - ROS2 Python client library
- **sensor_msgs** - LaserScan messages
- **geometry_msgs** - Twist messages for velocity commands
- **nav_msgs** - Odometry messages

### Python Libraries
- **numpy** - Numerical computations
- **pandas** - Data manipulation for rule tables

### Installation

```bash
# Install ROS2 (Ubuntu)
sudo apt install ros-humble-desktop

# Install Python dependencies
pip install numpy pandas

# Build the ROS2 workspace
cd turtulebot
colcon build
source install/setup.bash
```

## 🚀 Usage

### Running Fuzzy Logic Controller

**Obstacle Avoidance:**
```bash
ros2 run turtulebot move_robot_oa.py
```

**Right Wall Following:**
```bash
ros2 run turtulebot move_robot_re.py
```

### Running PID Controller

**Right Wall Following with PID:**
```bash
ros2 run turtulebot PID_rightwall.py
```

### ROS2 Topics

**Subscribed:**
- `/scan` (sensor_msgs/LaserScan) - LiDAR sensor data

**Published:**
- `/cmd_vel` (geometry_msgs/Twist) - Velocity commands

### LiDAR Sensor Regions

The robot divides LiDAR readings into regions:
- **front1**: 0-5° (front left)
- **front2**: 355-360° (front right)
- **fright**: 310-320° (front-right)
- **right**: 265-275° (direct right)
- **fleft**: 40-50° (front-left)
- **left**: 85-95° (direct left)
- **bright**: 210-220° (back-right)

## 📊 Control Strategy Comparison

### Fuzzy Logic Controller

**Advantages:**
- Handles uncertainty and imprecision naturally
- Human-readable rules
- Robust to sensor noise
- Good for complex, multi-objective control

**Use Cases:**
- Obstacle avoidance in cluttered environments
- Wall following with varying conditions
- Multi-sensor fusion

### PID Controller

**Advantages:**
- Simple and well-understood
- Fast response time
- Precise control
- Easy to tune

**Use Cases:**
- Precise distance maintenance
- Smooth wall following
- Single-objective control tasks

## 🔍 Implementation Details

### Fuzzy Logic Flow

1. **Fuzzification**: Convert crisp sensor readings to membership values
2. **Rule Evaluation**: Calculate firing strengths for each rule
3. **Aggregation**: Combine firing strengths
4. **Defuzzification**: Convert fuzzy output to crisp control value

### PID Control Flow

1. **Read Sensor**: Get current distance from wall
2. **Calculate Error**: Error = target_distance - current_distance
3. **Compute PID Output**: Apply PID algorithm
4. **Apply Control**: Set angular velocity based on PID output

## 📝 Configuration

### Adjusting Fuzzy Logic Parameters

Edit `src/Fuzzy/config.py` to modify:
- Membership function ranges
- Rule tables
- Output centroids

### Adjusting PID Parameters

Edit `src/PID/PID_rightwall.py` to modify:
```python
pid_controller = PIDController(Kp=0.55, Ki=0, Kd=0, setpoint=0.6)
```

### Tuning Guidelines

**Fuzzy Logic:**
- Adjust membership function ranges based on sensor characteristics
- Modify rule tables based on desired behavior
- Tune centroids for output scaling

**PID:**
- Increase Kp for faster response (but may cause oscillations)
- Add Ki to eliminate steady-state error
- Add Kd to reduce overshoot and improve stability

## 🧪 Testing

### Simulation Environment

Test in Gazebo or other ROS2-compatible simulators:
```bash
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

### Real Robot

Ensure proper ROS2 setup and sensor calibration before testing on physical hardware.

## 📄 License

This project is part of academic coursework. Please respect academic integrity policies.

## 🙏 Acknowledgments

- ROS2 community and documentation
- TurtleBot platform
- Fuzzy logic and control theory resources

---

*For questions or issues, please refer to the course materials or contact the course instructor.*

