class PIDController():
    def __init__(self,setpoint,Kp,Ki,Kd):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd

        #target value we want to reach
        self.setpoint = setpoint
        #Internal variables to store the error and integral for next calculation
        self.previous_error = 0
        self.integral = 0


    def update(self, current_value):
        # Step 1: Calculate the error
        error = self.setpoint - current_value

        # Step 2: Calculate the Proportional output
        proportional_output = self.Kp * error

        # Step 3: Calculate the Integral output
        self.integral += error
        integral_output = self.Ki * self.integral

        # Step 4: Calculate the Derivative output
        derivative_output = self.Kd * (error - self.previous_error)
        self.previous_error = error

        # Combine the three outputs
        output = proportional_output + integral_output + derivative_output

        # Step 5: Clamp the output to be non-negative
        output = max(0.0, output)  # Ensure the output is not negative

        return output

