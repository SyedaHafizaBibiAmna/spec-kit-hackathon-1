# Data Model: ROS 2 Education Module

## Content Entities

### Module
- **Name**: ROS 2 Education Module
- **Description**: Educational module covering ROS 2 fundamentals, Python integration, and URDF modeling
- **Properties**:
  - title: string (e.g., "The Robotic Nervous System (ROS 2)")
  - description: string (module overview)
  - target_audience: string (e.g., "AI students with basic Python knowledge")
  - prerequisites: array of strings (e.g., ["Basic Python"])
  - duration: number (estimated completion time in hours)

### Chapter
- **Name**: Educational Chapter
- **Description**: Individual chapter within the ROS 2 education module
- **Properties**:
  - title: string (chapter title)
  - slug: string (URL-friendly identifier)
  - content: string (Markdown content)
  - objectives: array of strings (learning objectives)
  - prerequisites: array of strings (what student should know before this chapter)
  - estimated_reading_time: number (in minutes)
  - order: number (chapter sequence)

### Chapter 1: ROS 2 Fundamentals
- **Title**: ROS 2 Fundamentals
- **Content Areas**:
  - ROS 2 architecture overview
  - Nodes, topics, and services
  - Role in Physical AI
  - Communication patterns
- **Learning Objectives**:
  - Understand ROS 2 architecture
  - Identify core components (nodes, topics, services)
  - Explain ROS 2's role in humanoid robotics

### Chapter 2: Python Agents with ROS 2
- **Title**: Python Agents with ROS 2
- **Content Areas**:
  - rclpy basics
  - Publishers and subscribers
  - Services implementation
  - Bridging AI logic to robot control
- **Learning Objectives**:
  - Create Python nodes using rclpy
  - Implement publishers and subscribers
  - Understand service communication

### Chapter 3: Humanoid Robot Description (URDF)
- **Title**: Humanoid Robot Description (URDF)
- **Content Areas**:
  - Links and joints concepts
  - Humanoid anatomy representation
  - Connection to simulation and control
- **Learning Objectives**:
  - Create URDF files for robot models
  - Understand links and joints relationships
  - Connect models to simulation

## Navigation Structure
- **Sidebar Configuration**: Hierarchical navigation with module as top-level and chapters as sub-items
- **Breadcrumbs**: Path showing current location in module
- **Next/Previous**: Links to navigate between chapters in sequence

## Content Relationships
- Module contains 3 Chapters
- Each Chapter has specific Learning Objectives
- Chapters build upon each other in sequence (Chapter 1 → Chapter 2 → Chapter 3)
- All content must be accessible to students with basic Python knowledge only