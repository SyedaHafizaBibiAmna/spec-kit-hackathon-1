---
id: chapter-5-unity-environment
title: Chapter 5 - Environment & Interaction in Unity
sidebar_label: Environment & Interaction in Unity
sidebar_position: 5
description: Learn high-fidelity rendering and human-robot interaction in Unity
---

# Chapter 5: Environment & Interaction in Unity

## Learning Objectives

By the end of this chapter, you will be able to:
- Create high-fidelity visual environments in Unity for robotics applications
- Understand human-robot interaction concepts and visualization techniques
- Implement visual feedback systems for robot state communication
- Connect Unity visualization to ROS 2 for real-time robot data display

## Introduction to High-Fidelity Rendering in Robotics

Unity is a powerful 3D development platform that excels at creating high-fidelity visual environments. For robotics applications, Unity provides realistic rendering capabilities that are essential for:
- Visualizing robot states and behaviors
- Creating immersive teleoperation interfaces
- Developing human-robot interaction scenarios
- Testing perception algorithms with photorealistic data

Unity's rendering pipeline includes advanced features such as:
- Physically Based Rendering (PBR) for realistic materials
- Real-time lighting and shadows
- Post-processing effects for enhanced visual quality
- Multi-platform deployment capabilities

## Creating Realistic Environments

### Terrain Generation

Creating realistic terrains is crucial for humanoid robot simulation. Unity provides powerful terrain tools for generating natural environments:

```csharp
// Example: Procedural terrain generation script
using UnityEngine;

public class TerrainGenerator : MonoBehaviour
{
    public int terrainWidth = 200;
    public int terrainLength = 200;
    public float terrainHeight = 20f;
    public int resolution = 200;

    void Start()
    {
        // Create terrain object
        Terrain terrain = GetComponent<Terrain>();
        if (terrain == null)
        {
            gameObject.AddComponent<Terrain>();
            terrain = GetComponent<Terrain>();
        }

        // Set terrain dimensions
        terrain.terrainData = new TerrainData();
        terrain.terrainData.size = new Vector3(terrainWidth, terrainHeight, terrainLength);

        // Generate heightmap
        float[,] heights = new float[resolution, resolution];
        for (int x = 0; x < resolution; x++)
        {
            for (int y = 0; y < resolution; y++)
            {
                // Generate procedural height values
                float xCoord = (float)x / resolution * 10f;
                float yCoord = (float)y / resolution * 10f;
                heights[x, y] = Mathf.PerlinNoise(xCoord, yCoord) * terrainHeight;
            }
        }

        terrain.terrainData.SetHeights(0, 0, heights);

        // Add default terrain material
        terrain.terrainData.terrainLayers = new TerrainLayer[1];
        TerrainLayer layer = new TerrainLayer();
        layer.diffuseTexture = Resources.Load<Texture2D>("DefaultTerrainTexture");
        terrain.terrainData.terrainLayers[0] = layer;
    }
}
```

### Lighting Setup

Proper lighting is essential for realistic robot visualization and accurate perception simulation:

```csharp
// Example: Advanced lighting setup for robotics environment
using UnityEngine;

public class RoboticsLightingSetup : MonoBehaviour
{
    public Light sunLight;
    public Transform robotModel;
    public float dayNightCycleSpeed = 0.1f;

    void Start()
    {
        SetupSunLight();
        SetupAdditionalLights();
    }

    void SetupSunLight()
    {
        // Create or configure directional light for sun
        if (sunLight == null)
        {
            GameObject sunObj = new GameObject("Sun");
            sunLight = sunObj.AddComponent<Light>();
            sunLight.type = LightType.Directional;
        }

        sunLight.color = Color.white;
        sunLight.intensity = 1.0f;
        sunLight.shadows = LightShadows.Soft;
        sunLight.shadowResolution = UnityEngine.Rendering.ShadowResolution.High;
        sunLight.shadowStrength = 0.8f;

        // Set sun angle for realistic lighting
        sunLight.transform.rotation = Quaternion.Euler(50f, -30f, 0f);
    }

    void SetupAdditionalLights()
    {
        // Add fill lights for indoor environments
        AddFillLight(new Vector3(5, 3, 5), Color.white, 0.3f);
        AddFillLight(new Vector3(-5, 3, -5), Color.white, 0.3f);
    }

    void AddFillLight(Vector3 position, Color color, float intensity)
    {
        GameObject fillLightObj = new GameObject("FillLight");
        Light fillLight = fillLightObj.AddComponent<Light>();
        fillLight.transform.position = position;
        fillLight.color = color;
        fillLight.intensity = intensity;
        fillLight.type = LightType.Point;
        fillLight.range = 20f;
    }
}
```

### Material Properties

Using Physically Based Rendering (PBR) materials ensures realistic appearance:

```csharp
// Example: Robot material configuration
using UnityEngine;

public class RobotMaterialSetup : MonoBehaviour
{
    public Renderer robotRenderer;
    public Texture2D robotTexture;
    public Color robotColor = Color.gray;

    void Start()
    {
        if (robotRenderer == null)
        {
            robotRenderer = GetComponent<Renderer>();
        }

        // Configure PBR material properties
        Material robotMat = new Material(Shader.Find("Standard"));

        robotMat.mainTexture = robotTexture;
        robotMat.color = robotColor;

        // Metallic and smoothness for metallic robot parts
        robotMat.SetFloat("_Metallic", 0.7f);
        robotMat.SetFloat("_Smoothness", 0.6f);

        // Normal map for surface detail
        // robotMat.SetTexture("_BumpMap", normalMap);

        robotRenderer.material = robotMat;
    }
}
```

## Human-Robot Interaction Concepts

### Visual Feedback Systems

Visual feedback is crucial for human operators to understand robot state and intentions:

```csharp
// Example: Robot state visualization system
using UnityEngine;

public class RobotStateVisualizer : MonoBehaviour
{
    public GameObject robotModel;
    public Light statusLight;
    public GameObject pathIndicator;
    public Material[] stateMaterials;

    public enum RobotState
    {
        IDLE,
        NAVIGATING,
        MANIPULATING,
        ERROR
    }

    private RobotState currentState = RobotState.IDLE;

    void Update()
    {
        UpdateVisualIndicators();
    }

    void UpdateVisualIndicators()
    {
        // Update status light based on robot state
        switch (currentState)
        {
            case RobotState.IDLE:
                statusLight.color = Color.blue;
                statusLight.intensity = 0.5f;
                break;
            case RobotState.NAVIGATING:
                statusLight.color = Color.green;
                statusLight.intensity = 1.0f;
                break;
            case RobotState.MANIPULATING:
                statusLight.color = Color.yellow;
                statusLight.intensity = 1.0f;
                break;
            case RobotState.ERROR:
                statusLight.color = Color.red;
                statusLight.intensity = 1.5f;
                statusLight.enabled = !statusLight.enabled; // Blinking
                break;
        }

        // Update path visualization
        UpdatePathVisualization();
    }

    void UpdatePathVisualization()
    {
        if (pathIndicator != null)
        {
            // Visualize planned path using line renderer or other methods
            LineRenderer lineRenderer = pathIndicator.GetComponent<LineRenderer>();
            if (lineRenderer != null)
            {
                // Set path points based on planned navigation path
                // lineRenderer.SetPositions(pathPoints);
            }
        }
    }

    public void SetRobotState(RobotState newState)
    {
        currentState = newState;
    }
}
```

### User Interface Design

Creating effective interfaces for robot control and monitoring:

```csharp
// Example: Robot control interface
using UnityEngine;
using UnityEngine.UI;

public class RobotControlInterface : MonoBehaviour
{
    public Slider linearVelocitySlider;
    public Slider angularVelocitySlider;
    public Button emergencyStopButton;
    public Text robotStatusText;
    public Text batteryLevelText;

    void Start()
    {
        SetupUIElements();
    }

    void SetupUIElements()
    {
        // Configure sliders with appropriate ranges
        linearVelocitySlider.minValue = 0f;
        linearVelocitySlider.maxValue = 2.0f; // m/s
        linearVelocitySlider.value = 0.5f;

        angularVelocitySlider.minValue = -1.0f;
        angularVelocitySlider.maxValue = 1.0f; // rad/s
        angularVelocitySlider.value = 0f;

        // Add event listeners
        linearVelocitySlider.onValueChanged.AddListener(OnLinearVelocityChanged);
        angularVelocitySlider.onValueChanged.AddListener(OnAngularVelocityChanged);
        emergencyStopButton.onClick.AddListener(OnEmergencyStop);
    }

    void OnLinearVelocityChanged(float value)
    {
        // Send linear velocity command to robot via ROS 2
        Debug.Log($"Linear velocity set to: {value} m/s");
    }

    void OnAngularVelocityChanged(float value)
    {
        // Send angular velocity command to robot via ROS 2
        Debug.Log($"Angular velocity set to: {value} rad/s");
    }

    void OnEmergencyStop()
    {
        // Send emergency stop command to robot
        Debug.Log("EMERGENCY STOP ACTIVATED");
    }

    public void UpdateRobotStatus(string status, float batteryLevel)
    {
        robotStatusText.text = $"Status: {status}";
        batteryLevelText.text = $"Battery: {batteryLevel:F1}%";
    }
}
```

### Interaction Paradigms

Different approaches to human-robot interaction in Unity environments:

```csharp
// Example: Gesture-based interaction system
using UnityEngine;

public class GestureInteractionSystem : MonoBehaviour
{
    public Camera mainCamera;
    public GameObject interactionTarget;
    public LayerMask interactionLayer;

    void Update()
    {
        HandleMouseInteraction();
        HandleTouchInteraction();
    }

    void HandleMouseInteraction()
    {
        if (Input.GetMouseButtonDown(0))
        {
            Ray ray = mainCamera.ScreenPointToRay(Input.mousePosition);
            RaycastHit hit;

            if (Physics.Raycast(ray, out hit, Mathf.Infinity, interactionLayer))
            {
                ProcessInteraction(hit.collider.gameObject, hit.point);
            }
        }
    }

    void HandleTouchInteraction()
    {
        if (Input.touchCount > 0)
        {
            Touch touch = Input.GetTouch(0);
            if (touch.phase == TouchPhase.Began)
            {
                Ray ray = mainCamera.ScreenPointToRay(touch.position);
                RaycastHit hit;

                if (Physics.Raycast(ray, out hit, Mathf.Infinity, interactionLayer))
                {
                    ProcessInteraction(hit.collider.gameObject, hit.point);
                }
            }
        }
    }

    void ProcessInteraction(GameObject target, Vector3 worldPosition)
    {
        // Send interaction command to robot via ROS 2
        Debug.Log($"Interaction with {target.name} at {worldPosition}");

        // Example: Send navigation goal to robot
        SendNavigationGoal(worldPosition);
    }

    void SendNavigationGoal(Vector3 goalPosition)
    {
        // Interface with ROS 2 navigation system
        Debug.Log($"Sending navigation goal: {goalPosition}");
    }
}
```

## Connecting Unity with ROS 2

Unity Robotics provides packages for connecting Unity with ROS 2 systems:

### ROS 2 Communication Setup

```csharp
// Example: ROS 2 communication manager
using UnityEngine;
using RosMessageTypes.Std;
using RosMessageTypes.Geometry;
using RosMessageTypes.Nav;
using Unity.Robotics.ROSTCPConnector;

public class ROS2CommunicationManager : MonoBehaviour
{
    private ROSConnection ros;
    private string robotNamespace = "/my_robot";

    void Start()
    {
        // Get the ROS connection static instance
        ros = ROSConnection.GetOrCreateInstance();
        ros.RegisterPublisher<OdometryMsg>(robotNamespace + "/odom");
        ros.RegisterSubscriber<JointStateMsg>(robotNamespace + "/joint_states");
    }

    public void SendVelocityCommand(float linearX, float angularZ)
    {
        // Create Twist message for velocity command
        var twistMsg = new TwistMsg();
        twistMsg.linear = new Vector3Msg(linearX, 0, 0);
        twistMsg.angular = new Vector3Msg(0, 0, angularZ);

        // Publish to ROS 2
        ros.Publish(robotNamespace + "/cmd_vel", twistMsg);
    }

    public void SendNavigationGoal(Vector3 goalPosition)
    {
        // Create navigation goal message
        var goalMsg = new PoseStampedMsg();
        goalMsg.header = new HeaderMsg();
        goalMsg.header.frame_id = "map";
        goalMsg.pose.position = new Vector3Msg(goalPosition.x, goalPosition.y, goalPosition.z);
        goalMsg.pose.orientation = new QuaternionMsg(0, 0, 0, 1); // Default orientation

        // Publish navigation goal
        ros.Publish(robotNamespace + "/goal_pose", goalMsg);
    }

    // Callback for receiving joint states
    void OnJointStateReceived(JointStateMsg jointState)
    {
        // Update robot visualization based on joint positions
        UpdateRobotJoints(jointState.position);
    }

    void UpdateRobotJoints(float[] jointPositions)
    {
        // Update robot model joint angles based on received positions
        Debug.Log($"Received {jointPositions.Length} joint positions");
    }
}
```

## Practical Exercise: Interactive Robot Visualization

Let's create a complete example that combines visualization and interaction:

```csharp
// Complete interactive robot visualization example
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Std;
using RosMessageTypes.Geometry;

public class InteractiveRobotVisualizer : MonoBehaviour
{
    public GameObject robotModel;
    public Light statusLight;
    public LineRenderer pathRenderer;
    public Camera mainCamera;

    private ROSConnection ros;
    private string robotNamespace = "/my_robot";
    private Vector3[] pathPoints = new Vector3[0];

    void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();

        // Setup ROS 2 publishers and subscribers
        ros.RegisterPublisher<TwistMsg>(robotNamespace + "/cmd_vel");
        ros.RegisterSubscriber<OdometryMsg>(robotNamespace + "/odom", OnOdometryReceived);
        ros.RegisterSubscriber<JointStateMsg>(robotNamespace + "/joint_states", OnJointStateReceived);

        // Setup visual elements
        SetupVisualElements();
    }

    void SetupVisualElements()
    {
        if (statusLight != null)
        {
            statusLight.color = Color.blue;
            statusLight.intensity = 0.5f;
        }

        if (pathRenderer != null)
        {
            pathRenderer.material = new Material(Shader.Find("Sprites/Default"));
            pathRenderer.color = Color.green;
            pathRenderer.widthMultiplier = 0.1f;
        }
    }

    void Update()
    {
        HandleUserInput();
    }

    void HandleUserInput()
    {
        // Click to send navigation goal
        if (Input.GetMouseButtonDown(0))
        {
            Ray ray = mainCamera.ScreenPointToRay(Input.mousePosition);
            RaycastHit hit;

            if (Physics.Raycast(ray, out hit, Mathf.Infinity))
            {
                Vector3 goal = new Vector3(hit.point.x, 0.1f, hit.point.z); // Set height to ground level
                SendNavigationGoal(goal);
            }
        }

        // Keyboard controls for direct movement
        float linear = 0f, angular = 0f;
        if (Input.GetKey(KeyCode.W)) linear = 0.5f;
        if (Input.GetKey(KeyCode.S)) linear = -0.5f;
        if (Input.GetKey(KeyCode.A)) angular = 0.5f;
        if (Input.GetKey(KeyCode.D)) angular = -0.5f;

        if (linear != 0 || angular != 0)
        {
            SendVelocityCommand(linear, angular);
        }
    }

    void SendVelocityCommand(float linear, float angular)
    {
        var twistMsg = new TwistMsg();
        twistMsg.linear = new Vector3Msg(linear, 0, 0);
        twistMsg.angular = new Vector3Msg(0, 0, angular);

        ros.Publish(robotNamespace + "/cmd_vel", twistMsg);
    }

    void SendNavigationGoal(Vector3 goal)
    {
        // This would typically send to a navigation stack
        Debug.Log($"Navigation goal sent: {goal}");

        // Visualize the goal
        AddPathPoint(goal);
    }

    void AddPathPoint(Vector3 point)
    {
        Vector3[] newPath = new Vector3[pathPoints.Length + 1];
        for (int i = 0; i < pathPoints.Length; i++)
        {
            newPath[i] = pathPoints[i];
        }
        newPath[newPath.Length - 1] = point;
        pathPoints = newPath;

        if (pathRenderer != null)
        {
            pathRenderer.positionCount = pathPoints.Length;
            pathRenderer.SetPositions(pathPoints);
        }
    }

    void OnOdometryReceived(OdometryMsg odom)
    {
        // Update robot position based on odometry
        Vector3 newPosition = new Vector3(
            (float)odom.pose.pose.position.x,
            (float)odom.pose.pose.position.y,
            (float)odom.pose.pose.position.z
        );

        Quaternion newRotation = new Quaternion(
            (float)odom.pose.pose.orientation.x,
            (float)odom.pose.pose.orientation.y,
            (float)odom.pose.pose.orientation.z,
            (float)odom.pose.pose.orientation.w
        );

        robotModel.transform.position = newPosition;
        robotModel.transform.rotation = newRotation;
    }

    void OnJointStateReceived(JointStateMsg jointState)
    {
        // Update robot joint positions
        Debug.Log($"Received joint state with {jointState.position.Count} joints");
    }
}
```

## Summary

This chapter covered:
- High-fidelity environment creation in Unity with terrain, lighting, and materials
- Human-robot interaction concepts including visual feedback and user interfaces
- Unity-ROS 2 integration for real-time robot data visualization
- Practical examples of interactive robot visualization systems

Unity provides powerful tools for creating realistic visualizations that help humans understand and interact with robots. The combination of high-quality rendering and intuitive interfaces makes Unity an excellent platform for robot teleoperation, monitoring, and human-robot interaction research. The next chapter will explore sensor simulation, which is crucial for creating realistic perception systems in simulated environments.