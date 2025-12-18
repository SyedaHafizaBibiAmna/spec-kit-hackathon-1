---
id: chapter-6-sensor-simulation
title: Chapter 6 - Sensor Simulation
sidebar_label: Sensor Simulation
sidebar_position: 6
description: Learn to simulate LiDAR, depth cameras, and IMUs in simulated environments
---

# Chapter 6: Sensor Simulation

## Learning Objectives

By the end of this chapter, you will be able to:
- Configure and use simulated LiDAR, depth cameras, and IMUs in Gazebo
- Understand sensor data formats and characteristics in simulated environments
- Process and interpret simulated sensor data for robotics applications
- Connect sensor simulation to ROS 2 for perception and navigation systems

## Introduction to Sensor Simulation

Sensor simulation is a critical component of robotics development, enabling:
- Safe testing of perception algorithms without real hardware
- Controlled experimentation with different sensor configurations
- Training of machine learning models with labeled data
- Validation of navigation and mapping algorithms

Robotic perception systems typically rely on multiple sensor types that each provide different information about the environment. In simulation, we can create realistic models of these sensors while also incorporating noise, limitations, and failure modes that exist in real systems.

## LiDAR Simulation

### 2D LiDAR

2D LiDAR sensors provide distance measurements in a single horizontal plane, making them ideal for 2D navigation and mapping.

#### Configuration in Gazebo

```xml
<!-- 2D LiDAR sensor configuration -->
<sensor name="laser_2d" type="ray">
  <always_on>true</always_on>
  <visualize>true</visualize>
  <update_rate>10</update_rate>
  <ray>
    <scan>
      <horizontal>
        <samples>720</samples>  <!-- Number of rays per scan -->
        <resolution>1</resolution>  <!-- Angular resolution -->
        <min_angle>-1.570796</min_angle>  <!-- -90 degrees in radians -->
        <max_angle>1.570796</max_angle>   <!-- 90 degrees in radians -->
      </horizontal>
    </scan>
    <range>
      <min>0.1</min>    <!-- Minimum range in meters -->
      <max>30.0</max>   <!-- Maximum range in meters -->
      <resolution>0.01</resolution>  <!-- Range resolution -->
    </range>
  </ray>

  <!-- Noise model -->
  <noise>
    <type>gaussian</type>
    <mean>0.0</mean>
    <stddev>0.01</stddev>  <!-- 1cm standard deviation -->
  </noise>

  <!-- ROS 2 plugin -->
  <plugin name="laser_2d_ros" filename="libgazebo_ros_ray_sensor.so">
    <ros>
      <namespace>/my_robot</namespace>
      <remapping>~/out:=scan</remapping>
    </ros>
    <output_type>sensor_msgs/LaserScan</output_type>
    <frame_name>laser_2d_frame</frame_name>
  </plugin>
</sensor>
```

#### 3D LiDAR

3D LiDAR sensors provide distance measurements in multiple planes, creating a 3D point cloud of the environment.

```xml
<!-- 3D LiDAR sensor configuration -->
<sensor name="laser_3d" type="ray">
  <always_on>true</always_on>
  <visualize>true</visualize>
  <update_rate>10</update_rate>
  <ray>
    <scan>
      <horizontal>
        <samples>1024</samples>
        <resolution>1</resolution>
        <min_angle>-3.14159</min_angle>  <!-- -180 degrees -->
        <max_angle>3.14159</max_angle>   <!-- 180 degrees -->
      </horizontal>
      <vertical>
        <samples>64</samples>      <!-- Number of vertical beams -->
        <resolution>1</resolution>
        <min_angle>-0.5236</min_angle>  <!-- -30 degrees -->
        <max_angle>0.2618</max_angle>   <!-- 15 degrees -->
      </vertical>
    </scan>
    <range>
      <min>0.1</min>
      <max>100.0</max>
      <resolution>0.01</resolution>
    </range>
  </ray>

  <!-- Noise model -->
  <noise>
    <type>gaussian</type>
    <mean>0.0</mean>
    <stddev>0.02</stddev>
  </noise>

  <!-- ROS 2 plugin -->
  <plugin name="laser_3d_ros" filename="libgazebo_ros_ray_sensor.so">
    <ros>
      <namespace>/my_robot</namespace>
      <remapping>~/out:=points2</remapping>
    </ros>
    <output_type>sensor_msgs/PointCloud2</output_type>
    <frame_name>laser_3d_frame</frame_name>
  </plugin>
</sensor>
```

### Processing LiDAR Data

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, PointCloud2
import numpy as np
from scipy.spatial import distance

class LiDARProcessor(Node):
    def __init__(self):
        super().__init__('lidar_processor')

        # Subscribe to LiDAR data
        self.laser_subscription = self.create_subscription(
            LaserScan,
            '/my_robot/scan',
            self.laser_callback,
            10)

        self.pointcloud_subscription = self.create_subscription(
            PointCloud2,
            '/my_robot/points2',
            self.pointcloud_callback,
            10)

        # Publisher for processed data
        self.obstacle_publisher = self.create_publisher(
            LaserScan,
            '/my_robot/obstacles',
            10)

        self.get_logger().info('LiDAR Processor initialized')

    def laser_callback(self, msg):
        """Process 2D LiDAR data for obstacle detection"""
        # Convert to numpy array for processing
        ranges = np.array(msg.ranges)

        # Filter out invalid ranges (inf, nan)
        valid_ranges = ranges[np.isfinite(ranges)]

        # Detect obstacles within threshold distance
        obstacle_threshold = 1.0  # meters
        obstacle_indices = np.where(ranges < obstacle_threshold)[0]

        if len(obstacle_indices) > 0:
            # Calculate obstacle density in different sectors
            sector_size = len(ranges) // 8  # 8 sectors
            for i in range(8):
                start_idx = i * sector_size
                end_idx = (i + 1) * sector_size
                sector_ranges = ranges[start_idx:end_idx]
                valid_sector = sector_ranges[np.isfinite(sector_ranges)]
                obstacle_count = np.sum(valid_sector < obstacle_threshold)

                if obstacle_count > len(valid_sector) * 0.1:  # 10% threshold
                    self.get_logger().info(f'Obstacle detected in sector {i}')

    def pointcloud_callback(self, msg):
        """Process 3D LiDAR point cloud data"""
        # PointCloud2 processing requires conversion
        # This is a simplified example
        self.get_logger().info(f'Received point cloud with {msg.height * msg.width} points')

def main(args=None):
    rclpy.init(args=args)
    processor = LiDARProcessor()

    try:
        rclpy.spin(processor)
    except KeyboardInterrupt:
        pass
    finally:
        processor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Depth Camera Simulation

Depth cameras provide both color and depth information, essential for 3D perception and object recognition.

### Configuration in Gazebo

```xml
<!-- Depth camera configuration -->
<sensor name="depth_camera" type="depth">
  <always_on>true</always_on>
  <visualize>true</visualize>
  <update_rate>30</update_rate>

  <camera name="depth_cam">
    <horizontal_fov>1.047</horizontal_fov>  <!-- 60 degrees -->
    <image>
      <width>640</width>
      <height>480</height>
      <format>R8G8B8</format>
    </image>
    <clip>
      <near>0.1</near>
      <far>10.0</far>
    </clip>
    <noise>
      <type>gaussian</type>
      <mean>0.0</mean>
      <stddev>0.007</stddev>
    </noise>
  </camera>

  <plugin name="depth_camera_ros" filename="libgazebo_ros_camera.so">
    <ros>
      <namespace>/my_robot</namespace>
      <remapping>image_raw:=depth/image_raw</remapping>
      <remapping>camera_info:=depth/camera_info</remapping>
      <remapping>depth/image_raw:=depth/depth/image_raw</remapping>
    </ros>
    <frame_name>depth_camera_frame</frame_name>
    <hack_baseline>0.07</hack_baseline>
    <distortion_k1>0.0</distortion_k1>
    <distortion_k2>0.0</distortion_k2>
    <distortion_k3>0.0</distortion_k3>
    <distortion_t1>0.0</distortion_t1>
    <distortion_t2>0.0</distortion_t2>
  </plugin>
</sensor>
```

### Processing Depth Camera Data

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from cv_bridge import CvBridge
import cv2
import numpy as np

class DepthCameraProcessor(Node):
    def __init__(self):
        super().__init__('depth_camera_processor')

        self.bridge = CvBridge()

        # Subscribe to depth camera data
        self.image_subscription = self.create_subscription(
            Image,
            '/my_robot/depth/image_raw',
            self.depth_image_callback,
            10)

        self.color_subscription = self.create_subscription(
            Image,
            '/my_robot/depth/image_raw',  # Color image topic
            self.color_image_callback,
            10)

        self.get_logger().info('Depth Camera Processor initialized')

    def depth_image_callback(self, msg):
        """Process depth image data"""
        try:
            # Convert ROS Image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='32FC1')

            # Process depth data
            height, width = cv_image.shape

            # Calculate distance statistics
            valid_depths = cv_image[np.isfinite(cv_image)]

            if len(valid_depths) > 0:
                avg_depth = np.mean(valid_depths)
                min_depth = np.min(valid_depths)
                max_depth = np.max(valid_depths)

                self.get_logger().info(f'Depth stats - Avg: {avg_depth:.2f}m, '
                                     f'Min: {min_depth:.2f}m, Max: {max_depth:.2f}m')

                # Find closest object in center region
                center_region = cv_image[height//3:2*height//3, width//3:2*width//3]
                center_depths = center_region[np.isfinite(center_region)]

                if len(center_depths) > 0:
                    closest_distance = np.min(center_depths)
                    if closest_distance < 1.0:  # Object closer than 1 meter
                        self.get_logger().warn(f'Object detected at {closest_distance:.2f}m in front')

        except Exception as e:
            self.get_logger().error(f'Error processing depth image: {e}')

    def color_image_callback(self, msg):
        """Process color image data"""
        try:
            # Convert ROS Image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Example: Object detection using color
            # Convert to HSV for color-based filtering
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

            # Define range for red color (example)
            lower_red = np.array([0, 50, 50])
            upper_red = np.array([10, 255, 255])
            mask1 = cv2.inRange(hsv, lower_red, upper_red)

            # Upper red range (HSV wraps around)
            lower_red = np.array([170, 50, 50])
            upper_red = np.array([180, 255, 255])
            mask2 = cv2.inRange(hsv, lower_red, upper_red)

            # Combine masks
            mask = mask1 + mask2

            # Find contours of detected objects
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 500:  # Filter small detections
                    # Draw bounding box
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(cv_image, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(cv_image, 'RED OBJECT', (x, y-10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            # Optionally publish processed image
            # processed_msg = self.bridge.cv2_to_imgmsg(cv_image, encoding='bgr8')
            # self.processed_publisher.publish(processed_msg)

        except Exception as e:
            self.get_logger().error(f'Error processing color image: {e}')

def main(args=None):
    rclpy.init(args=args)
    processor = DepthCameraProcessor()

    try:
        rclpy.spin(processor)
    except KeyboardInterrupt:
        pass
    finally:
        processor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## IMU Simulation

Inertial Measurement Units (IMUs) provide acceleration, angular velocity, and orientation data essential for robot state estimation and control.

### Configuration in Gazebo

```xml
<!-- IMU sensor configuration -->
<sensor name="imu_sensor" type="imu">
  <always_on>true</always_on>
  <update_rate>100</update_rate>

  <imu>
    <angular_velocity>
      <x>
        <noise type="gaussian">
          <mean>0.0</mean>
          <stddev>0.001745</stddev>  <!-- ~0.1 deg/s -->
          <bias_mean>0.0</bias_mean>
          <bias_stddev>0.0001745</bias_stddev>
        </noise>
      </x>
      <y>
        <noise type="gaussian">
          <mean>0.0</mean>
          <stddev>0.001745</stddev>
          <bias_mean>0.0</bias_mean>
          <bias_stddev>0.0001745</bias_stddev>
        </noise>
      </y>
      <z>
        <noise type="gaussian">
          <mean>0.0</mean>
          <stddev>0.001745</stddev>
          <bias_mean>0.0</bias_mean>
          <bias_stddev>0.0001745</bias_stddev>
        </noise>
      </z>
    </angular_velocity>

    <linear_acceleration>
      <x>
        <noise type="gaussian">
          <mean>0.0</mean>
          <stddev>0.017</stddev>  <!-- m/s^2 -->
          <bias_mean>0.0</bias_mean>
          <bias_stddev>0.0017</bias_stddev>
        </noise>
      </x>
      <y>
        <noise type="gaussian">
          <mean>0.0</mean>
          <stddev>0.017</stddev>
          <bias_mean>0.0</bias_mean>
          <bias_stddev>0.0017</bias_stddev>
        </noise>
      </y>
      <z>
        <noise type="gaussian">
          <mean>0.0</mean>
          <stddev>0.017</stddev>
          <bias_mean>0.0</bias_mean>
          <bias_stddev>0.0017</bias_stddev>
        </noise>
      </z>
    </linear_acceleration>
  </imu>

  <plugin name="imu_ros" filename="libgazebo_ros_imu.so">
    <ros>
      <namespace>/my_robot</namespace>
      <remapping>~/out:=imu/data</remapping>
    </ros>
    <frame_name>imu_frame</frame_name>
    <initial_orientation_as_reference>false</initial_orientation_as_reference>
  </plugin>
</sensor>
```

### Processing IMU Data

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Vector3
import numpy as np
import math
from scipy.spatial.transform import Rotation as R

class IMUProcessor(Node):
    def __init__(self):
        super().__init__('imu_processor')

        # Subscribe to IMU data
        self.imu_subscription = self.create_subscription(
            Imu,
            '/my_robot/imu/data',
            self.imu_callback,
            10)

        # Publisher for processed orientation
        self.orientation_publisher = self.create_publisher(
            Vector3,
            '/my_robot/orientation_rpy',
            10)

        # Store previous values for integration
        self.previous_time = None
        self.orientation = np.array([0.0, 0.0, 0.0])  # Roll, Pitch, Yaw

        self.get_logger().info('IMU Processor initialized')

    def imu_callback(self, msg):
        """Process IMU data for orientation estimation"""
        current_time = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9

        if self.previous_time is not None:
            dt = current_time - self.previous_time

            # Extract angular velocity (in body frame)
            angular_vel = np.array([
                msg.angular_velocity.x,
                msg.angular_velocity.y,
                msg.angular_velocity.z
            ])

            # Integrate angular velocity to get orientation change
            delta_orientation = angular_vel * dt

            # Update orientation (simple integration - in practice use better methods like quaternions)
            self.orientation += delta_orientation

            # Convert quaternion to roll-pitch-yaw for publishing
            quat = np.array([
                msg.orientation.x,
                msg.orientation.y,
                msg.orientation.z,
                msg.orientation.w
            ])

            rpy = self.quaternion_to_rpy(quat)

            # Publish orientation as Vector3 message
            orientation_msg = Vector3()
            orientation_msg.x = rpy[0]  # Roll
            orientation_msg.y = rpy[1]  # Pitch
            orientation_msg.z = rpy[2]  # Yaw
            self.orientation_publisher.publish(orientation_msg)

            # Log orientation
            self.get_logger().info(
                f'Orientation - Roll: {math.degrees(rpy[0]):.2f}°, '
                f'Pitch: {math.degrees(rpy[1]):.2f}°, '
                f'Yaw: {math.degrees(rpy[2]):.2f}°'
            )

            # Check for significant orientation changes
            if abs(rpy[0]) > 0.5 or abs(rpy[1]) > 0.5:  # 28.6 degrees
                self.get_logger().warn('Large orientation change detected')

        self.previous_time = current_time

    def quaternion_to_rpy(self, quat):
        """Convert quaternion to roll-pitch-yaw angles"""
        # Normalize quaternion
        quat_norm = quat / np.linalg.norm(quat)

        # Extract components
        x, y, z, w = quat_norm

        # Convert to rotation object
        r = R.from_quat([x, y, z, w])
        rpy = r.as_euler('xyz')

        return rpy

def main(args=None):
    rclpy.init(args=args)
    processor = IMUProcessor()

    try:
        rclpy.spin(processor)
    except KeyboardInterrupt:
        pass
    finally:
        processor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Sensor Data in Simulated Environments

### Data Generation and Noise Modeling

Realistic sensor simulation requires proper noise modeling to match real-world sensor behavior:

```python
#!/usr/bin/env python3

import numpy as np
import random

class SensorNoiseSimulator:
    """Simulate realistic sensor noise for different sensor types"""

    def __init__(self):
        # LiDAR noise parameters
        self.lidar_bias = 0.02  # 2cm systematic error
        self.lidar_stddev = 0.01  # 1cm random error

        # IMU noise parameters
        self.imu_acc_bias = 0.01  # m/s^2
        self.imu_acc_stddev = 0.005  # m/s^2
        self.imu_gyro_bias = 0.001  # rad/s
        self.imu_gyro_stddev = 0.0005  # rad/s

        # Camera noise parameters
        self.camera_noise_stddev = 5.0  # pixel noise

    def add_lidar_noise(self, true_distance):
        """Add realistic noise to LiDAR measurements"""
        # Add bias and random noise
        noisy_distance = true_distance + self.lidar_bias + np.random.normal(0, self.lidar_stddev)

        # Add distance-dependent noise (noise increases with distance)
        distance_dependent_noise = true_distance * 0.001  # 0.1% of distance
        noisy_distance += np.random.normal(0, distance_dependent_noise)

        return max(0.01, noisy_distance)  # Ensure positive distance

    def add_imu_noise(self, true_acc, true_gyro):
        """Add realistic noise to IMU measurements"""
        # Add noise to accelerometer
        noisy_acc = np.array([
            true_acc[0] + self.imu_acc_bias + np.random.normal(0, self.imu_acc_stddev),
            true_acc[1] + self.imu_acc_bias + np.random.normal(0, self.imu_acc_stddev),
            true_acc[2] + self.imu_acc_bias + np.random.normal(0, self.imu_acc_stddev)
        ])

        # Add noise to gyroscope
        noisy_gyro = np.array([
            true_gyro[0] + self.imu_gyro_bias + np.random.normal(0, self.imu_gyro_stddev),
            true_gyro[1] + self.imu_gyro_bias + np.random.normal(0, self.imu_gyro_stddev),
            true_gyro[2] + self.imu_gyro_bias + np.random.normal(0, self.imu_gyro_stddev)
        ])

        return noisy_acc, noisy_gyro

    def add_camera_noise(self, image):
        """Add realistic noise to camera images"""
        # Add Gaussian noise
        noise = np.random.normal(0, self.camera_noise_stddev, image.shape)
        noisy_image = np.clip(image + noise, 0, 255).astype(np.uint8)

        return noisy_image

# Example usage
noise_sim = SensorNoiseSimulator()

# Simulate LiDAR measurement
true_distance = 2.5  # meters
noisy_distance = noise_sim.add_lidar_noise(true_distance)
print(f"True distance: {true_distance}m, Noisy measurement: {noisy_distance:.3f}m")

# Simulate IMU measurements
true_acc = [0.0, 0.0, 9.81]  # gravity vector
true_gyro = [0.01, 0.02, 0.005]  # small rotation rates
noisy_acc, noisy_gyro = noise_sim.add_imu_noise(true_acc, true_gyro)
print(f"Acc - True: {true_acc}, Noisy: [{noisy_acc[0]:.3f}, {noisy_acc[1]:.3f}, {noisy_acc[2]:.3f}]")
```

### Sensor Fusion

Combining multiple sensors for better perception:

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu
from geometry_msgs.msg import PoseWithCovarianceStamped
import numpy as np

class SensorFusionNode(Node):
    def __init__(self):
        super().__init__('sensor_fusion_node')

        # Subscribe to multiple sensors
        self.lidar_subscription = self.create_subscription(
            LaserScan,
            '/my_robot/scan',
            self.lidar_callback,
            10)

        self.imu_subscription = self.create_subscription(
            Imu,
            '/my_robot/imu/data',
            self.imu_callback,
            10)

        # Publisher for fused state
        self.pose_publisher = self.create_publisher(
            PoseWithCovarianceStamped,
            '/my_robot/fused_pose',
            10)

        # Initialize state estimation
        self.position = np.array([0.0, 0.0, 0.0])
        self.orientation = np.array([0.0, 0.0, 0.0])
        self.velocity = np.array([0.0, 0.0, 0.0])

        self.previous_time = None

        self.get_logger().info('Sensor Fusion Node initialized')

    def lidar_callback(self, msg):
        """Process LiDAR data for position estimation"""
        # Example: Use LiDAR to detect known landmarks
        # In practice, this would involve more complex SLAM algorithms
        pass

    def imu_callback(self, msg):
        """Process IMU data for orientation and acceleration"""
        current_time = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9

        if self.previous_time is not None:
            dt = current_time - self.previous_time

            # Integrate acceleration to get velocity and position
            linear_acc = np.array([
                msg.linear_acceleration.x,
                msg.linear_acceleration.y,
                msg.linear_acceleration.z
            ])

            # Update velocity (simple integration)
            self.velocity += linear_acc * dt

            # Update position (simple integration)
            self.position += self.velocity * dt + 0.5 * linear_acc * dt**2

            # Update orientation from angular velocity
            angular_vel = np.array([
                msg.angular_velocity.x,
                msg.angular_velocity.y,
                msg.angular_velocity.z
            ])

            delta_orientation = angular_vel * dt
            self.orientation += delta_orientation

        self.previous_time = current_time

        # Publish fused state
        self.publish_fused_state()

    def publish_fused_state(self):
        """Publish the fused state estimate"""
        pose_msg = PoseWithCovarianceStamped()
        pose_msg.header.stamp = self.get_clock().now().to_msg()
        pose_msg.header.frame_id = 'map'

        # Set position
        pose_msg.pose.pose.position.x = float(self.position[0])
        pose_msg.pose.pose.position.y = float(self.position[1])
        pose_msg.pose.pose.position.z = float(self.position[2])

        # Set orientation (simplified - would use quaternions in practice)
        # Convert RPY to quaternion
        cy = np.cos(self.orientation[2] * 0.5)
        sy = np.sin(self.orientation[2] * 0.5)
        cp = np.cos(self.orientation[1] * 0.5)
        sp = np.sin(self.orientation[1] * 0.5)
        cr = np.cos(self.orientation[0] * 0.5)
        sr = np.sin(self.orientation[0] * 0.5)

        pose_msg.pose.pose.orientation.w = float(cr * cp * cy + sr * sp * sy)
        pose_msg.pose.pose.orientation.x = float(sr * cp * cy - cr * sp * sy)
        pose_msg.pose.pose.orientation.y = float(cr * sp * cy + sr * cp * sy)
        pose_msg.pose.pose.orientation.z = float(cr * cp * sy - sr * sp * cy)

        # Set covariance (simplified)
        pose_msg.pose.covariance = [0.1, 0.0, 0.0, 0.0, 0.0, 0.0,  # Position covariance
                                   0.0, 0.1, 0.0, 0.0, 0.0, 0.0,
                                   0.0, 0.0, 0.1, 0.0, 0.0, 0.0,
                                   0.0, 0.0, 0.0, 0.1, 0.0, 0.0,
                                   0.0, 0.0, 0.0, 0.0, 0.1, 0.0,
                                   0.0, 0.0, 0.0, 0.0, 0.0, 0.1]

        self.pose_publisher.publish(pose_msg)

def main(args=None):
    rclpy.init(args=args)
    fusion_node = SensorFusionNode()

    try:
        rclpy.spin(fusion_node)
    except KeyboardInterrupt:
        pass
    finally:
        fusion_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Practical Exercise: Multi-Sensor Integration

Here's a complete example that integrates all three sensor types:

```xml
<!-- Complete robot with all sensors -->
<robot name="sensor_robot" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Base link -->
  <link name="base_link">
    <inertial>
      <mass value="10.0"/>
      <inertia ixx="0.1" ixy="0.0" ixz="0.0" iyy="0.1" iyz="0.0" izz="0.1"/>
    </inertial>
    <visual>
      <geometry>
        <box size="0.5 0.3 0.2"/>
      </geometry>
      <material name="blue">
        <color rgba="0.2 0.2 0.8 1.0"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <box size="0.5 0.3 0.2"/>
      </geometry>
    </collision>
  </link>

  <!-- LiDAR mount -->
  <joint name="laser_mount" type="fixed">
    <parent link="base_link"/>
    <child link="laser_frame"/>
    <origin xyz="0.2 0 0.15" rpy="0 0 0"/>
  </joint>

  <link name="laser_frame"/>

  <!-- IMU mount -->
  <joint name="imu_mount" type="fixed">
    <parent link="base_link"/>
    <child link="imu_frame"/>
    <origin xyz="0 0 0" rpy="0 0 0"/>
  </joint>

  <link name="imu_frame"/>

  <!-- Camera mount -->
  <joint name="camera_mount" type="fixed">
    <parent link="base_link"/>
    <child link="camera_frame"/>
    <origin xyz="0.25 0 0.1" rpy="0 0 0"/>
  </joint>

  <link name="camera_frame"/>

  <!-- LiDAR sensor -->
  <gazebo reference="laser_frame">
    <sensor name="laser_2d" type="ray">
      <always_on>true</always_on>
      <visualize>true</visualize>
      <update_rate>10</update_rate>
      <ray>
        <scan>
          <horizontal>
            <samples>720</samples>
            <resolution>1</resolution>
            <min_angle>-1.570796</min_angle>
            <max_angle>1.570796</max_angle>
          </horizontal>
        </scan>
        <range>
          <min>0.1</min>
          <max>30.0</max>
          <resolution>0.01</resolution>
        </range>
      </ray>
      <noise>
        <type>gaussian</type>
        <mean>0.0</mean>
        <stddev>0.01</stddev>
      </noise>
      <plugin name="laser_2d_ros" filename="libgazebo_ros_ray_sensor.so">
        <ros>
          <namespace>/sensor_robot</namespace>
          <remapping>~/out:=scan</remapping>
        </ros>
        <output_type>sensor_msgs/LaserScan</output_type>
        <frame_name>laser_frame</frame_name>
      </plugin>
    </sensor>
  </gazebo>

  <!-- IMU sensor -->
  <gazebo reference="imu_frame">
    <sensor name="imu_sensor" type="imu">
      <always_on>true</always_on>
      <update_rate>100</update_rate>
      <plugin name="imu_ros" filename="libgazebo_ros_imu.so">
        <ros>
          <namespace>/sensor_robot</namespace>
          <remapping>~/out:=imu/data</remapping>
        </ros>
        <frame_name>imu_frame</frame_name>
        <initial_orientation_as_reference>false</initial_orientation_as_reference>
      </plugin>
    </sensor>
  </gazebo>

  <!-- Camera sensor -->
  <gazebo reference="camera_frame">
    <sensor name="camera" type="camera">
      <always_on>true</always_on>
      <visualize>true</visualize>
      <update_rate>30</update_rate>
      <camera name="head">
        <horizontal_fov>1.047</horizontal_fov>
        <image>
          <width>640</width>
          <height>480</height>
          <format>R8G8B8</format>
        </image>
        <clip>
          <near>0.1</near>
          <far>10.0</far>
        </clip>
      </camera>
      <plugin name="camera_ros" filename="libgazebo_ros_camera.so">
        <ros>
          <namespace>/sensor_robot</namespace>
          <remapping>image_raw:=camera/image_raw</remapping>
          <remapping>camera_info:=camera/camera_info</remapping>
        </ros>
        <frame_name>camera_frame</frame_name>
      </plugin>
    </sensor>
  </gazebo>
</robot>
```

## Summary

This chapter covered:
- LiDAR simulation including 2D and 3D configurations
- Depth camera simulation with realistic noise modeling
- IMU simulation with proper noise characteristics
- Sensor data processing and interpretation
- Multi-sensor fusion techniques

Sensor simulation is crucial for developing and testing robotic perception systems. By accurately modeling sensor characteristics including noise, range limitations, and failure modes, we can create realistic simulation environments that prepare robots for real-world deployment. The combination of multiple sensor types provides redundancy and complementary information that enables robust robot perception and navigation capabilities.

With this comprehensive understanding of sensor simulation, you now have the knowledge to create realistic perception systems in simulated environments, bridging the gap between simulation and real-world robotics applications.