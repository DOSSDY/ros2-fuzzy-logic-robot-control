import numpy as np
import pandas as pd

#range from sensor "Front right sensor", "Front sensor", "Front left sensor"
sensor_ranges_obstacle = {
    "FRS": {
        "near": [0.0,0.25,0.6],
        "medium": [0.25,0.6,0.7],
        "far":[0.6,0.7,1.0],
    },
    "FS" : {
        "near":[0.0,0.25,0.75],
        "medium":[0.25,0.75,0.85],
        "far":[0.75,0.85,1],
    },
    "FLS":{
        "near":[0.0,0.25,0.6],
        "medium":[0.25,0.6,0.7],
        "far":[0.6,0.7,1],
    }
}
#range from sensor "Front right sensor","Back right sensor"
sensor_ranges_rightwall = {
    "FRS": {  # Right Front Sensor
        "near": [0, 0.6, 0.65],
        "medium": [0.6, 0.65, 0.7],
        "far": [0.65, 0.7, 1]
    },
    "BRS": {  # Right Back Sensor
        "near": [0, 0.6, 0.65],
        "medium": [0.6, 0.65, 0.7],
        "far": [0.65, 0.7, 1]
    }
}


# Output ranges for speed and direction
output_ranges = {
    "speed": {
        "slow": [0.01, 0.05, 0.1],
        "medium": [0.1, 0.15, 0.2],
        "high": [0.2, 0.25, 0.3]
    },
    "direction": {
        "left": [-0.3, -0.2, -0.1],
        "straight": [-0.1, 0, 0.1],
        "right": [0.1, 0.2, 0.3]
    }
}


#Centroid for speed and direction
speed_centroids = {
    'slow': 0.05,
    'medium':0.15,
    'high': 0.25
}

direction_centroids = {
    "left":-0.2,
    "straight":0,
    "right":0.2,
}

# Define Rule Table
rule_table_rightwall = [
    {"FRS": "near", "BRS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "near", "BRS": "medium", "Speed": "slow", "Direction": "left"},
    {"FRS": "near", "BRS": "far", "Speed": "slow", "Direction": "left"},
    {"FRS": "medium", "BRS": "near", "Speed": "slow", "Direction": "right"},
    {"FRS": "medium", "BRS": "medium", "Speed": "medium", "Direction": "straight"},
    {"FRS": "medium", "BRS": "far", "Speed": "medium", "Direction": "left"},
    {"FRS": "far", "BRS": "near", "Speed": "medium", "Direction": "right"},
    {"FRS": "far", "BRS": "medium", "Speed": "high", "Direction": "right"},
    {"FRS": "far", "BRS": "far", "Speed": "high", "Direction": "right"},
]


rule_table_obstacle = [
    {"FRS": "near", "FS": "near", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "near", "FS": "near", "FLS": "medium", "Speed": "slow", "Direction": "right"},
    {"FRS": "near", "FS": "near", "FLS": "far", "Speed": "slow", "Direction": "right"},
    {"FRS": "near", "FS": "medium", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "near", "FS": "medium", "FLS": "medium", "Speed": "slow", "Direction": "right"},
    {"FRS": "near", "FS": "medium", "FLS": "far", "Speed": "slow", "Direction": "right"},
    {"FRS": "near", "FS": "far", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "near", "FS": "far", "FLS": "medium", "Speed": "slow", "Direction": "right"},
    {"FRS": "near", "FS": "far", "FLS": "far", "Speed": "slow", "Direction": "right"},
    {"FRS": "medium", "FS": "near", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "medium", "FS": "near", "FLS": "medium", "Speed": "slow", "Direction": "left"},
    {"FRS": "medium", "FS": "near", "FLS": "far", "Speed": "slow", "Direction": "right"},
    {"FRS": "medium", "FS": "medium", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "medium", "FS": "medium", "FLS": "medium", "Speed": "slow", "Direction": "left"},
    {"FRS": "medium", "FS": "medium", "FLS": "far", "Speed": "slow", "Direction": "right"},
    {"FRS": "medium", "FS": "far", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "medium", "FS": "far", "FLS": "medium", "Speed": "slow", "Direction": "left"},
    {"FRS": "medium", "FS": "far", "FLS": "far", "Speed": "slow", "Direction": "right"},
    {"FRS": "far", "FS": "near", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "far", "FS": "near", "FLS": "medium", "Speed": "slow", "Direction": "left"},
    {"FRS": "far", "FS": "near", "FLS": "far", "Speed": "slow", "Direction": "left"},
    {"FRS": "far", "FS": "medium", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "far", "FS": "medium", "FLS": "medium", "Speed": "slow", "Direction": "left"},
    {"FRS": "far", "FS": "medium", "FLS": "far", "Speed": "slow", "Direction": "left"},
    {"FRS": "far", "FS": "far", "FLS": "near", "Speed": "slow", "Direction": "left"},
    {"FRS": "far", "FS": "far", "FLS": "medium", "Speed": "slow", "Direction": "left"},
    {"FRS": "far", "FS": "far", "FLS": "far", "Speed": "slow", "Direction": "straight"},
]
# Convert to DataFrame for easier handling
rule_df_rightwall = pd.DataFrame(rule_table_rightwall)
rule_df_obstacle = pd.DataFrame(rule_table_obstacle)