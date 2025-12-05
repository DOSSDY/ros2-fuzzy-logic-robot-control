import rclpy
import math
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from tf2_ros import TransformRegistration
from rclpy.qos import QoSProfile, ReliabilityPolicy
from PIDcontrol import PIDController



# Define target distance from the wall and initialize the PID controller with chosen constants
target_distance = 0.6  # Target distance to maintain from the right wall 
pid_controller = PIDController(Kp=0.55, Ki=0, Kd=0, setpoint=target_distance)
#######################################################################################################################################################
mynode_ = None
pub_ = None
regions_ = {
    'right': 0,
    'fright': 0,
    'front1': 0,
    'front2': 0,
    'fleft': 0,
    'left': 0,
}
twstmsg_ = None

# main function attached to timer callback
def timer_callback():
    global pub_, twstmsg_
    if twstmsg_ is not None:
        pub_.publish(twstmsg_)  # Publish the updated twist message for robot movement


def clbk_laser(msg):
    global regions_, twstmsg_

    # Update regions with the latest LiDAR data (anti-clockwise readings)
    regions_ = {
        'front1': find_nearest(msg.ranges[0:5]),       # Front left
        'front2': find_nearest(msg.ranges[355:360]),   # Front right
        'right': find_nearest(msg.ranges[265:275]),    # Direct right
        'fright': find_nearest(msg.ranges[310:320]),   # Front-right
        'fleft': find_nearest(msg.ranges[40:50]),      # Front-left
        'left': find_nearest(msg.ranges[85:95])        # Direct left
    }

    # Call movement function to set the twist message based on sensor readings and PID controller output
    twstmsg_ = movement()


# Find nearest point in the specified range, excluding zeros
def find_nearest(list):
    f_list = filter(lambda item: item > 0.0, list)  # Exclude zeros (no detection)
    return min(f_list, default=10)  # Return the closest valid reading


# Basic movement method implementing wall following behavior
def movement():
    global regions_, pid_controller

    # Get the current distance to the right wall using readings from  'fright' regions
    right_target_distance = regions_['fright']
    
    angular_adjustment = pid_controller.update(right_target_distance)

    print("Min distance in front region:", regions_['front1'], regions_['front2'])
    print("Min distance from right region:", right_target_distance)
    
    # Create a Twist message for controlling linear and angular velocity
    msg = Twist()

    

        # Step 2: Maintain Forward Movement with Right Wall Following
    msg.linear.x = 0.1  # Set constant forward speed
    msg.angular.z = angular_adjustment  # Apply PID adjustment to maintain the right distance

    return msg  # Return the Twist message to be published by the timer callback


# Function to stop the robot by setting velocities to zero
def stop():
    global pub_
    msg = Twist()
    msg.angular.z = 0.0
    msg.linear.x = 0.0
    pub_.publish(msg)  # Send stop command


def main():
    global pub_, mynode_

    rclpy.init()
    mynode_ = rclpy.create_node('reading_laser')

    # Define QoS profile (ensure compatibility between subscriber and publisher)
    qos = QoSProfile(
        depth=10,
        reliability=ReliabilityPolicy.BEST_EFFORT,
    )

    # Publisher for twist velocity messages (cmd_vel)
    pub_ = mynode_.create_publisher(Twist, '/cmd_vel', 10)

    # Subscribe to laser scan data for obstacle detection and wall following
    sub = mynode_.create_subscription(LaserScan, '/scan', clbk_laser, qos)

    # Configure a timer to call the timer_callback function at regular intervals
    timer_period = 0.2  # seconds
    timer = mynode_.create_timer(timer_period, timer_callback)

    # Spin the node to keep it active and handle keyboard interrupts
    try:
        rclpy.spin(mynode_)
    except KeyboardInterrupt:
        stop()  # Stop the robot if the program is interrupted
    except:
        stop()  # Ensure robot stops in case of other exceptions
    finally:
        # Clean up ROS node and shutdown
        mynode_.destroy_timer(timer)
        mynode_.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
