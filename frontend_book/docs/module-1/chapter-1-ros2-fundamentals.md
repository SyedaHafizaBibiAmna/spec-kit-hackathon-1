---
id: chapter-1-ros2-fundamentals
title: Chapter 1 - ROS 2 Fundamentals
sidebar_label: ROS 2 Fundamentals
sidebar_position: 1
description: Learn the fundamentals of ROS 2 architecture, nodes, topics, and services
---

# Chapter 1: ROS 2 Fundamentals

## Learning Objectives

By the end of this chapter, you will be able to:
- Understand ROS 2 architecture and its core components
- Identify and explain the roles of nodes, topics, and services
- Explain ROS 2's role in humanoid robotics and Physical AI
- Describe communication patterns in ROS 2 systems

## Introduction to ROS 2

Robot Operating System 2 (ROS 2) is not an operating system in the traditional sense, but rather a flexible framework for writing robot software. It is a collection of tools, libraries, and conventions that aim to simplify the task of creating complex and robust robot behavior across a wide variety of robot platforms.

ROS 2 represents a significant evolution from its predecessor, ROS 1, addressing critical requirements for robotics applications such as real-time support, security, and deployment in production environments.

## ROS 2 Architecture

The ROS 2 architecture is built on a distributed system model where multiple processes (nodes) communicate with each other over a network. This architecture enables:

1. **Distributed Computing**: Nodes can run on the same machine or across multiple machines
2. **Modularity**: Components can be developed and tested independently
3. **Scalability**: Systems can grow by adding more nodes
4. **Fault Tolerance**: Failure of one node doesn't necessarily bring down the entire system

### The DDS Foundation

ROS 2 uses Data Distribution Service (DDS) as its communication middleware. DDS provides:
- Reliable message delivery
- Quality of Service (QoS) policies
- Discovery mechanisms
- Language and platform independence

## Core Components

### Nodes

A **node** is a fundamental unit of computation in ROS 2. It's an executable process that performs specific tasks within the robot system. Nodes are the building blocks that implement robot functionality.

Key characteristics of nodes:
- Each node runs a specific task (e.g., sensor processing, path planning, motor control)
- Nodes can be written in different programming languages (C++, Python, etc.)
- Nodes can run on different machines
- Nodes must be part of a ROS 2 graph to communicate

Here's a simple example of a node in Python:

```python
import rclpy
from rclpy.node import Node

class MinimalNode(Node):
    def __init__(self):
        super().__init__('minimal_publisher')
        self.get_logger().info('Hello from ROS 2!')

def main(args=None):
    rclpy.init(args=args)
    minimal_node = MinimalNode()

    # Keep the node running
    rclpy.spin(minimal_node)

    # Cleanup
    minimal_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Topics

**Topics** are named buses over which nodes exchange messages. Topics enable asynchronous communication between nodes using a publish-subscribe pattern.

Key concepts about topics:
- **Publisher**: A node that sends messages to a topic
- **Subscriber**: A node that receives messages from a topic
- **Message**: The data structure sent over topics
- **Unidirectional**: Data flows from publisher to subscriber
- **Many-to-many**: Multiple publishers can send to a topic, multiple subscribers can receive from it

Topic communication is asynchronous and loosely coupled, meaning publishers don't need to know about subscribers and vice versa.

### Services

**Services** provide a request-response communication pattern between nodes. Unlike topics, services are synchronous and establish a direct connection between client and server nodes.

Key concepts about services:
- **Service Server**: A node that provides a service
- **Service Client**: A node that requests a service
- **Service Request**: The data sent by the client
- **Service Response**: The data returned by the server
- **Synchronous**: The client waits for a response before continuing

Services are ideal for operations that require a response, such as requesting sensor data, executing actions, or changing parameters.

## Communication Patterns

ROS 2 supports several communication patterns:

1. **Publish-Subscribe (Topics)**: Asynchronous, one-way communication
2. **Request-Response (Services)**: Synchronous, two-way communication
3. **Action**: Long-running tasks with feedback and goal management
4. **Parameters**: Configuration values shared across nodes

### Quality of Service (QoS)

QoS settings allow fine-tuning communication behavior:
- **Reliability**: Reliable vs. best-effort delivery
- **Durability**: Volatile vs. transient local history
- **History**: Keep all messages vs. keep last N messages
- **Deadline**: Maximum time between consecutive messages
- **Liveliness**: How to determine if a publisher is alive

## ROS 2 in Physical AI and Humanoid Robotics

ROS 2 plays a crucial role in Physical AI and humanoid robotics by providing:

### Middleware for Complex Systems

Humanoid robots require coordination between many subsystems:
- Perception (cameras, LIDAR, IMU)
- Planning (path planning, motion planning)
- Control (motor control, balance)
- Communication (human-robot interaction)

ROS 2 provides the infrastructure to connect these subsystems reliably.

### Standardized Interfaces

ROS 2 offers standardized message types and services, making it easier to:
- Integrate different robot platforms
- Share code and algorithms
- Build reusable components
- Collaborate across teams and organizations

### Real-time and Safety Requirements

Modern humanoid robotics applications require:
- Deterministic timing
- Safety-critical operations
- Security features
- Deployment in production environments

ROS 2 addresses these requirements with improved real-time capabilities and security features compared to ROS 1.

## Summary

This chapter introduced the fundamental concepts of ROS 2:
- Nodes as computational units
- Topics for asynchronous communication
- Services for synchronous communication
- The DDS-based architecture
- ROS 2's role in humanoid robotics

Understanding these concepts is essential for working with ROS 2 in humanoid robotics applications. The next chapter will explore how to implement these concepts in Python using the rclpy library.