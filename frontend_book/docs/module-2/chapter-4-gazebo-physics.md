---
id: chapter-4-gazebo-physics
title: Chapter 4 - Physics Simulation with Gazebo
sidebar_label: Physics Simulation with Gazebo
sidebar_position: 4
description: Learn physics-based simulation using Gazebo for humanoid robots
---

# Chapter 4: Physics Simulation with Gazebo

## Learning Objectives

By the end of this chapter, you will be able to:
- Understand Gazebo physics simulation concepts and architecture
- Configure gravity, collisions, and dynamics parameters for humanoid robots
- Simulate robot-environment interactions with realistic physics
- Connect Gazebo simulation to ROS 2 for control and sensing

## Introduction to Gazebo Physics

Gazebo is a powerful physics simulator that uses advanced physics engines like ODE (Open Dynamics Engine), Bullet, and DART to create realistic simulation environments for robotics applications. For humanoid robotics, Gazebo provides the essential physics-based environment where you can test control algorithms, sensor configurations, and robot behaviors in a safe, controlled setting.

Gazebo's physics engine handles several critical aspects:
- **Gravity simulation**: Modeling gravitational forces on robots and objects
- **Collision detection and response**: Determining when objects make contact and how they react
- **Joint dynamics**: Simulating the movement and constraints of robot joints
- **Contact forces**: Calculating forces when objects touch or interact

## Setting Up Physics Properties

### World Configuration

A Gazebo world file defines the global physics properties and environment. Here's a basic world configuration:

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="humanoid_world">
    <!-- Gravity vector (Earth standard: 0, 0, -9.8) -->
    <gravity>0 0 -9.8</gravity>

    <!-- Physics engine configuration -->
    <physics type="ode">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
      <real_time_update_rate>1000.0</real_time_update_rate>
      <gravity>0 0 -9.8</gravity>
    </physics>

    <!-- Lighting -->
    <light name="sun" type="directional">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <attenuation>
        <range>1000</range>
        <constant>0.9</constant>
        <linear>0.01</linear>
        <quadratic>0.001</quadratic>
      </attenuation>
      <direction>-0.6 0.4 -0.8</direction>
    </light>

    <!-- Ground plane -->
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
          <surface>
            <friction>
              <ode>
                <mu>1.0</mu>
                <mu2>1.0</mu2>
              </ode>
            </friction>
          </surface>
        </collision>
        <visual name="visual">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
          <material>
            <ambient>0.7 0.7 0.7 1</ambient>
            <diffuse>0.7 0.7 0.7 1</diffuse>
            <specular>0.0 0.0 0.0 1</specular>
          </material>
        </visual>
      </link>
    </model>
  </world>
</sdf>
```

### Gravity Configuration

Gravity is a fundamental force in physics simulation that affects all objects in the environment. In Gazebo, gravity is defined as a 3D vector representing acceleration in x, y, and z directions (in m/s²).

```xml
<gravity>0 0 -9.8</gravity>
```

This standard Earth gravity vector means objects accelerate downward at 9.8 m/s². For different environments:
- Moon gravity: `<gravity>0 0 -1.62</gravity>`
- Mars gravity: `<gravity>0 0 -3.71</gravity>`
- Zero gravity (space): `<gravity>0 0 0</gravity>`

### Collision Properties

Collision properties define how objects interact when they come into contact. There are several key aspects:

#### Collision Geometries
Gazebo supports multiple collision geometry types:
- **Box**: Rectangular prisms for simple objects
- **Sphere**: Perfect spheres for round objects
- **Cylinder**: Cylindrical shapes
- **Mesh**: Complex 3D models for detailed objects
- **Plane**: Infinite flat surfaces (typically for ground)

```xml
<collision name="collision">
  <geometry>
    <!-- Box collision -->
    <box>
      <size>0.1 0.1 0.1</size>
    </box>

    <!-- Sphere collision -->
    <!-- <sphere><radius>0.05</radius></sphere> -->

    <!-- Cylinder collision -->
    <!-- <cylinder><radius>0.05</radius><length>0.1</length></cylinder> -->

    <!-- Mesh collision -->
    <!-- <mesh><uri>model://my_robot/meshes/link.stl</uri></mesh> -->
  </geometry>

  <!-- Surface properties -->
  <surface>
    <friction>
      <ode>
        <mu>0.5</mu>    <!-- Primary friction coefficient -->
        <mu2>0.5</mu2>  <!-- Secondary friction coefficient -->
        <fdir1>0 0 1</fdir1>  <!-- Friction direction -->
      </ode>
    </friction>
    <bounce>
      <restitution_coefficient>0.1</restitution_coefficient>  <!-- Bounciness -->
      <threshold>100000</threshold>  <!-- Velocity threshold for bounce -->
    </bounce>
  </surface>
</collision>
```

### Dynamics Configuration

For links in your robot model, dynamics properties define how they respond to forces:

```xml
<link name="link_name">
  <inertial>
    <mass>1.0</mass>  <!-- Mass in kg -->
    <inertia>
      <!-- Inertia tensor (Ixx, Iyy, Izz, Ixy, Ixz, Iyz) -->
      <ixx>0.01</ixx>
      <ixy>0.0</ixy>
      <ixz>0.0</ixz>
      <iyy>0.01</iyy>
      <iyz>0.0</iyz>
      <izz>0.01</izz>
    </inertia>
  </inertial>

  <collision name="collision">
    <geometry>
      <box><size>0.1 0.1 0.1</size></box>
    </geometry>
  </collision>

  <visual name="visual">
    <geometry>
      <box><size>0.1 0.1 0.1</size></box>
    </geometry>
    <material>
      <ambient>0.8 0.2 0.2 1</ambient>
      <diffuse>0.8 0.2 0.2 1</diffuse>
    </material>
  </visual>
</link>
```

## Robot-Environment Interaction

### Creating Terrain and Obstacles

For humanoid robots, realistic environments are crucial for testing navigation, balance, and interaction capabilities:

```xml
<!-- Simple obstacle -->
<model name="obstacle_box">
  <pose>1 0 0.1 0 0 0</pose>
  <link name="link">
    <inertial>
      <mass>10.0</mass>
      <inertia>
        <ixx>0.1</ixx>
        <ixy>0.0</ixy>
        <ixz>0.0</ixz>
        <iyy>0.1</iyy>
        <iyz>0.0</iyz>
        <izz>0.1</izz>
      </inertia>
    </inertial>
    <collision name="collision">
      <geometry>
        <box><size>0.5 0.5 0.5</size></box>
      </geometry>
    </collision>
    <visual name="visual">
      <geometry>
        <box><size>0.5 0.5 0.5</size></box>
      </geometry>
      <material>
        <ambient>0.5 0.5 0.8 1</ambient>
        <diffuse>0.5 0.5 0.8 1</diffuse>
      </material>
    </visual>
  </link>
</model>
```

### Contact Sensors

Contact sensors detect when objects touch each other:

```xml
<sensor name="contact_sensor" type="contact">
  <always_on>true</always_on>
  <update_rate>30</update_rate>
  <contact>
    <collision>link_collision</collision>
  </contact>
  <plugin name="contact_plugin" filename="libgazebo_ros_contact.so">
    <alwaysOn>true</alwaysOn>
    <updateRate>30.0</updateRate>
    <topicName>contact_states</topicName>
    <frameName>world</frameName>
  </plugin>
</sensor>
```

## Practical Exercise: Simple Falling Object Simulation

Let's create a simple simulation to demonstrate physics concepts:

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="falling_object_world">
    <physics type="ode">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>

    <light name="sun" type="directional">
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.6 0.4 -0.8</direction>
    </light>

    <!-- Ground plane -->
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <plane><normal>0 0 1</normal></plane>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <plane><normal>0 0 1</normal></plane>
          </geometry>
          <material>
            <ambient>0.7 0.7 0.7 1</ambient>
            <diffuse>0.7 0.7 0.7 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <!-- Falling sphere -->
    <model name="falling_sphere">
      <pose>0 0 5 0 0 0</pose>  <!-- Start 5m above ground -->
      <link name="link">
        <inertial>
          <mass>1.0</mass>
          <inertia>
            <ixx>0.1</ixx>
            <ixy>0.0</ixy>
            <ixz>0.0</ixz>
            <iyy>0.1</iyy>
            <iyz>0.0</iyz>
            <izz>0.1</izz>
          </inertia>
        </inertial>
        <collision name="collision">
          <geometry>
            <sphere><radius>0.1</radius></sphere>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <sphere><radius>0.1</radius></sphere>
          </geometry>
          <material>
            <ambient>0.8 0.2 0.2 1</ambient>
            <diffuse>0.8 0.2 0.2 1</diffuse>
          </material>
        </visual>
      </link>
    </model>
  </world>
</sdf>
```

## Connecting Gazebo to ROS 2

To control your simulated robot and receive sensor data, you need to connect Gazebo to ROS 2 using the Gazebo ROS packages:

### ROS 2 Control Interface

```xml
<plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
  <robotNamespace>/my_robot</robotNamespace>
  <robotSimType>gazebo_ros_control/DefaultRobotHWSim</robotSimType>
</plugin>
```

### Sensor Plugins

For each sensor in your robot, you'll need appropriate ROS 2 plugins:

```xml
<!-- IMU sensor plugin -->
<sensor name="imu_sensor" type="imu">
  <always_on>true</always_on>
  <update_rate>100</update_rate>
  <plugin name="imu_plugin" filename="libgazebo_ros_imu.so">
    <ros>
      <namespace>/my_robot</namespace>
      <remapping>~/out:=imu/data</remapping>
    </ros>
    <initial_orientation_as_reference>false</initial_orientation_as_reference>
  </plugin>
</sensor>
```

## Summary

This chapter introduced the fundamentals of physics simulation with Gazebo:
- World configuration and global physics properties
- Gravity, collision, and dynamics settings
- Robot-environment interaction concepts
- Connecting simulation to ROS 2

Understanding these concepts is essential for creating realistic humanoid robot simulations that can be used for testing control algorithms, navigation systems, and interaction behaviors. The next chapter will explore how to create high-fidelity visual environments in Unity for enhanced visualization and human-robot interaction concepts.