import numpy as np

def membership_function(x, ranges):
    """
    Calculate membership values for the input x based on the given triangular membership ranges.

    :param x: float, the input value to evaluate (normalized between 0 and 1).
    :param ranges: dict, defines the triangular membership functions.
                   Example:
                   {
                       "near": [a, b, c],
                       "medium": [a, b, c],
                       "far": [a, b, c]
                   }
    :return: dict, membership values for the relevant ranges.
    """
    membership_values = {}

    for range,(a,b,c) in ranges.items():
      if a <= x <= c: #Check if x falls within the traingle
        if b <= x <= c: #falling edge
          membership_value = (x-b) / (c-b)
        elif a <= x <= b: #rising edge
          membership_value = (b-x) / (b-a)
        else:
          memebership_value = 0.0

        membership_values[range] = membership_value

    return membership_values







#crisp value = sum of fs * centroids / sum of fs

def defuzzification(firing_strengths, centroids, output_type):
    """

    :param firing_strengths: List of dictionaries containing firing strengths and outputs.
    :param centroids: Dictionary of centroids for the output regions.
    :param output_type: The type of output to defuzzify ("Speed" or "Direction").
    :return: The crisp output value (a single number).
    """
    # Extract firing strengths and centroids for the given output type
    fs_values = []
    centroid_values = []

    for entry in firing_strengths:
      fs = entry["fs"]
      output_label = entry[output_type]

      #Ensure the output label has a defined centroid
      if output_label in centroids:
        fs_values.append(fs)
        centroid_values.append(centroids[output_label])

    #Convert to numpy arrays
    fs_array = np.array(fs_values)
    centroid_array = np.array(centroid_values)

    #Avoid division by zero: Return 0 if no firing strengths
    if fs_array.sum()== 0:
      return 0

    #Perform weighted average using numpy
    crisp_value = np.sum(fs_array * centroid_array) / np.sum(fs_array)

    return crisp_value
