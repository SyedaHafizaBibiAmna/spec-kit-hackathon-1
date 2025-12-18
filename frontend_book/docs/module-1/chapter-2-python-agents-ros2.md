---
id: chapter-2-python-agents-ros2
title: Chapter 2 - Python Agents with ROS 2
sidebar_label: Python Agents with ROS 2
sidebar_position: 2
description: Learn how to create Python agents using rclpy to interact with ROS 2 systems
---

# Chapter 2: Python Agents with ROS 2

## Learning Objectives

By the end of this chapter, you will be able to:
- Create Python nodes using rclpy
- Implement publishers and subscribers
- Understand service communication in Python
- Bridge AI logic to robot control systems
- Follow educational progression from basics to advanced concepts

## Introduction to rclpy

`rclpy` is the Python client library for ROS 2. It provides Python bindings for the ROS 2 runtime, allowing you to create nodes, publish and subscribe to topics, and provide and use services. `rclpy` makes it easy to integrate Python-based AI algorithms with ROS 2-based robot systems.

## Setting Up rclpy

Before creating ROS 2 nodes in Python, you need to initialize the ROS 2 Python client library:

```python
import rclpy
from rclpy.node import Node

def main(args=None):
    # Initialize the ROS client library
    rclpy.init(args=args)

    # Create a node
    my_node = MyNode()

    # Spin the node to process callbacks
    rclpy.spin(my_node)

    # Destroy the node explicitly
    my_node.destroy_node()

    # Shutdown the ROS client library
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Creating a Simple Node

Let's create a basic ROS 2 node by inheriting from the `Node` class:

```python
import rclpy
from rclpy.node import Node

class SimpleNode(Node):
    def __init__(self):
        # Initialize the parent class with the node name
        super().__init__('simple_node')

        # Log a message to indicate the node has started
        self.get_logger().info('Simple node has been started')

def main(args=None):
    rclpy.init(args=args)

    simple_node = SimpleNode()

    try:
        rclpy.spin(simple_node)
    except KeyboardInterrupt:
        pass
    finally:
        simple_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Publishers

A publisher sends messages to a topic. Here's how to create a publisher in Python:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class PublisherNode(Node):
    def __init__(self):
        super().__init__('publisher_node')

        # Create a publisher with String message type on the 'topic' topic
        self.publisher_ = self.create_publisher(String, 'topic', 10)

        # Create a timer to publish messages periodically
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = f'Hello World: {self.i}'
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing: "{msg.data}"')
        self.i += 1

def main(args=None):
    rclpy.init(args=args)

    publisher_node = PublisherNode()

    try:
        rclpy.spin(publisher_node)
    except KeyboardInterrupt:
        pass
    finally:
        publisher_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Subscribers

A subscriber receives messages from a topic. Here's how to create a subscriber in Python:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class SubscriberNode(Node):
    def __init__(self):
        super().__init__('subscriber_node')

        # Create a subscription to the 'topic' topic
        self.subscription = self.create_subscription(
            String,
            'topic',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info(f'I heard: "{msg.data}"')

def main(args=None):
    rclpy.init(args=args)

    subscriber_node = SubscriberNode()

    try:
        rclpy.spin(subscriber_node)
    except KeyboardInterrupt:
        pass
    finally:
        subscriber_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Services

Services provide request-response communication. Here's how to create a service server:

```python
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class ServiceServerNode(Node):
    def __init__(self):
        super().__init__('service_server_node')

        # Create a service server
        self.srv = self.create_service(
            AddTwoInts,
            'add_two_ints',
            self.add_two_ints_callback)

    def add_two_ints_callback(self, request, response):
        response.sum = request.a + request.b
        self.get_logger().info(f'Returning {request.a} + {request.b} = {response.sum}')
        return response

def main(args=None):
    rclpy.init(args=args)

    service_server_node = ServiceServerNode()

    try:
        rclpy.spin(service_server_node)
    except KeyboardInterrupt:
        pass
    finally:
        service_server_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

And here's how to create a service client:

```python
import sys
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class ServiceClientNode(Node):
    def __init__(self):
        super().__init__('service_client_node')

        # Create a client for the service
        self.cli = self.create_client(AddTwoInts, 'add_two_ints')

        # Wait for the service to be available
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')

        # Create a request
        self.request = AddTwoInts.Request()

    def send_request(self, a, b):
        self.request.a = a
        self.request.b = b
        self.future = self.cli.call_async(self.request)
        rclpy.spin_until_future_complete(self, self.future)
        return self.future.result()

def main(args=None):
    rclpy.init(args=args)

    service_client_node = ServiceClientNode()

    # Send a request
    response = service_client_node.send_request(1, 2)
    service_client_node.get_logger().info(f'Result: {response.sum}')

    service_client_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Actions

Actions are used for long-running tasks that provide feedback and can be canceled. Here's how to create an action server:

```python
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node
from example_interfaces.action import Fibonacci

class FibonacciActionServer(Node):
    def __init__(self):
        super().__init__('fibonacci_action_server')
        self._action_server = ActionServer(
            self,
            Fibonacci,
            'fibonacci',
            execute_callback=self.execute_callback,
            callback_group=rclpy.callback_groups.ReentrantCallbackGroup(),
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback)

    def destroy(self):
        self._action_server.destroy()
        super().destroy_node()

    def goal_callback(self, goal_request):
        self.get_logger().info('Received goal request')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    async def execute_callback(self, goal_handle):
        self.get_logger().info('Executing goal...')

        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled')
                return Fibonacci.Result()

            feedback_msg.sequence.append(
                feedback_msg.sequence[i] + feedback_msg.sequence[i-1])

            self.get_logger().info(f'Publishing feedback: {feedback_msg.sequence}')
            goal_handle.publish_feedback(feedback_msg)

        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence

        self.get_logger().info(f'Returning result: {result.sequence}')
        return result

def main(args=None):
    rclpy.init(args=args)

    fibonacci_action_server = FibonacciActionServer()

    try:
        rclpy.spin(fibonacci_action_server)
    except KeyboardInterrupt:
        pass
    finally:
        fibonacci_action_server.destroy()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Bridging AI Logic to Robot Control

One of the key advantages of using Python with ROS 2 is the ability to integrate AI algorithms with robot control systems. Here's an example of how to bridge AI logic with robot control:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist
import numpy as np

class AIBridgeNode(Node):
    def __init__(self):
        super().__init__('ai_bridge_node')

        # Publisher for robot velocity commands
        self.cmd_vel_publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        # Subscriber for sensor data
        self.sensor_subscriber = self.create_subscription(
            String,
            'sensor_data',
            self.sensor_callback,
            10)

        # Timer for AI processing
        self.timer = self.create_timer(0.1, self.ai_control_loop)

        # Store sensor data
        self.sensor_data = None

    def sensor_callback(self, msg):
        # Process incoming sensor data
        self.sensor_data = msg.data
        self.get_logger().info(f'Received sensor data: {self.sensor_data}')

    def ai_control_loop(self):
        if self.sensor_data is not None:
            # Apply AI logic to determine robot action
            cmd_vel = self.ai_decision_process(self.sensor_data)

            # Publish the command to the robot
            self.cmd_vel_publisher.publish(cmd_vel)

    def ai_decision_process(self, sensor_data):
        # Simple AI decision making (in practice, this could be complex ML model)
        cmd_vel = Twist()

        # Example: If sensor detects obstacle ahead, turn
        if 'obstacle' in sensor_data:
            cmd_vel.linear.x = 0.0
            cmd_vel.angular.z = 0.5  # Turn right
        else:
            cmd_vel.linear.x = 0.5   # Move forward
            cmd_vel.angular.z = 0.0

        return cmd_vel

def main(args=None):
    rclpy.init(args=args)

    ai_bridge_node = AIBridgeNode()

    try:
        rclpy.spin(ai_bridge_node)
    except KeyboardInterrupt:
        pass
    finally:
        ai_bridge_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Best Practices for Python ROS 2 Development

### Error Handling

Always include proper error handling in your nodes:

```python
import rclpy
from rclpy.node import Node

class RobustNode(Node):
    def __init__(self):
        super().__init__('robust_node')
        try:
            # Initialize components
            self.setup_components()
        except Exception as e:
            self.get_logger().error(f'Failed to initialize: {e}')
            raise

    def setup_components(self):
        # Component initialization code here
        pass

def main(args=None):
    rclpy.init(args=args)

    try:
        robust_node = RobustNode()
        rclpy.spin(robust_node)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'Error occurred: {e}')
    finally:
        try:
            robust_node.destroy_node()
        except:
            pass
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Parameter Management

Use parameters to make your nodes configurable:

```python
import rclpy
from rclpy.node import Node

class ParameterNode(Node):
    def __init__(self):
        super().__init__('parameter_node')

        # Declare parameters with default values
        self.declare_parameter('frequency', 1.0)
        self.declare_parameter('message', 'Hello')

        # Get parameter values
        self.frequency = self.get_parameter('frequency').value
        self.message = self.get_parameter('message').value

        self.get_logger().info(f'Frequency: {self.frequency}, Message: {self.message}')

def main(args=None):
    rclpy.init(args=args)

    parameter_node = ParameterNode()

    try:
        rclpy.spin(parameter_node)
    except KeyboardInterrupt:
        pass
    finally:
        parameter_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Summary

This chapter covered how to create Python agents with ROS 2:
- Using rclpy to create ROS 2 nodes
- Implementing publishers, subscribers, and services
- Working with actions for long-running tasks
- Bridging AI logic to robot control systems
- Best practices for robust Python ROS 2 development

These concepts provide the foundation for integrating Python-based AI algorithms with ROS 2-based robotic systems, enabling sophisticated robot behaviors and applications.