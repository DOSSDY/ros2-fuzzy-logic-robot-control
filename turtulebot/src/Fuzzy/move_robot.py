
import rclpy
import math
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from tf2_ros import TransformRegistration
from rclpy.qos import QoSProfile, ReliabilityPolicy
import pandas as pd
import numpy as np
from config import (
    sensor_ranges_obstacle,
    sensor_ranges_rightwall,
    output_ranges,
    speed_centroids,
    direction_centroids,
    rule_df_rightwall,
    rule_df_obstacle,
)
from fuzyy_logic import(
    membership_function,
    defuzzification
)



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
    if ( twstmsg_ != None ):
        pub_.publish(twstmsg_)


def clbk_laser(msg):
    global regions_, twstmsg_

    regions_ = {
        #LIDAR readings are anti-clockwise
        'front1':  find_nearest (msg.ranges[0:5]),
        'front2':  find_nearest (msg.ranges[355:360]),
        'right':  find_nearest(msg.ranges[265:275]),
        'fright': find_nearest (msg.ranges[310:320]),
        'fleft':  find_nearest (msg.ranges[40:50]),
        'left':   find_nearest (msg.ranges[85:95]),
        'bright': find_nearest (msg.ranges[210:220])

    }
    twstmsg_= movement()
front = min(regions_['front1'],regions_['front2'])

# Find nearest point
def find_nearest(list):
    f_list = filter(lambda item: item > 0.0, list)  # exclude zeros
    return min(min(f_list, default=0.9999), 0.9999)

#Basic movement method
def movement():
    #print("here")
    global regions_, mynode_
    regions = regions_
    msg = Twist()
    print("Min distance in front region: ", regions_['front1'],regions_['front2'])
    
    
    if min(front,regions_['fleft'],regions_['fright'])<=0.25:
        #use fuzzy logic for obstacle avoidance
        obstacle_membership_input1 = membership_function(regions_['fright'],sensor_ranges_obstacle["FRS"])
        obstacle_membership_input2 = membership_function(front,sensor_ranges_obstacle["FS"])
        obstacle_membership_input3 = membership_function(regions_['fleft'],sensor_ranges_obstacle["FLS"])

        #calculate firing strengths for obstacle avoidance
        firing_strengths = []
        for index, rule in rule_df_obstacle.iterrows():
            frs_region = rule["FRS"]
            fs_region = rule["FS"]
            fls_region = rule["FLS"]

            if frs_region in obstacle_membership_input1 and fs_region in obstacle_membership_input2 and fls_region in obstacle_membership_input3:
                fs = min(obstacle_membership_input1[frs_region],obstacle_membership_input2[fs_region],obstacle_membership_input3[fls_region])
                firing_strengths.append({
                    "fs": fs,
                    "Speed": rule["Speed"],
                    "Direction": rule["Direction"]
                })
        #defuzzify to get crisp speed and direction for obstacle avoidance
        crisp_speed = defuzzification(firing_strengths,speed_centroids,"Speed")
        crisp_direction = defuzzification(firing_strengths,direction_centroids,"Direction")
        print(f"Firing Strengths: {firing_strengths}")
        print(f"Crisp Speed: {crisp_speed}, Crisp Direction: {crisp_direction}")
        msg.linear.x = crisp_speed
        msg.angular.z = crisp_direction
        return msg

    # If no obstacle needed to avoid, apply right wall following
    
    
    elif min(regions_['fright'],regions_['bright']) <= 0.25:
    
        rightwall_membership_input1 = membership_function(regions_['fright'],sensor_ranges_rightwall["FRS"])
        rightwall_membership_input2 = membership_function(regions_['bright'],sensor_ranges_rightwall['BRS'])

        #calculate firing strengths for right wall following
        firing_strengths = []
        for index, rule in rule_df_rightwall.iterrows():
            frs_region = rule["FRS"]
            brs_region = rule["BRS"]

            if frs_region in rightwall_membership_input1 and brs_region in rightwall_membership_input2:
                    fs = min(rightwall_membership_input1[frs_region],rightwall_membership_input2[brs_region])
                    firing_strengths.append({
                            "fs": fs,
                            "Speed":rule["Speed"],
                            "Direction":rule["Direction"]
                    })
                #defuzzify to get crisp speed and direction for right edge following
            crisp_speed = defuzzification(firing_strengths,speed_centroids,"Speed")
            defuzz_direction = defuzzification(firing_strengths,direction_centroids,"Direction")
            crisp_direction = defuzz_direction
            print(f"Firing Strengths: {firing_strengths}")
            print(f"Crisp Speed: {crisp_speed}, Crisp Direction: {crisp_direction}")



        msg.linear.x = crisp_speed
        msg.angular.z = crisp_direction
        return  msg

#used to stop the rosbot
def stop():
    global pub_
    msg = Twist()
    msg.angular.z = 0.0
    msg.linear.x = 0.0
    pub_.publish(msg)


def main():
    global pub_, mynode_

    rclpy.init()
    mynode_ = rclpy.create_node('reading_laser')

    # define qos profile (the subscriber default 'reliability' is not compatible with robot publisher 'best effort')
    qos = QoSProfile(
        depth=10,
        reliability=ReliabilityPolicy.BEST_EFFORT,
    )

    # publisher for twist velocity messages (default qos depth 10)
    pub_ = mynode_.create_publisher(Twist, '/cmd_vel', 10)

    # subscribe to laser topic (with our qos)
    sub = mynode_.create_subscription(LaserScan, '/scan', clbk_laser, qos)

    # Configure timer
    timer_period = 0.2  # seconds
    timer = mynode_.create_timer(timer_period, timer_callback)

    # Run and handle keyboard interrupt (ctrl-c)
    try:
        rclpy.spin(mynode_)
    except KeyboardInterrupt:
        stop()  # stop the robot
    except:
        stop()  # stop the robot
    finally:
        # Clean up
        mynode_.destroy_timer(timer)
        mynode_.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()