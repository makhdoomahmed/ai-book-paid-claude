---
id: lab5-overview
title: "Lab 5: Visualization, Simulation & Tools"
sidebar_position: 1
description: "Hands-on practice with ROS 2 visualization and simulation"
keywords: ["lab 5", "RViz2", "TF2", "Gazebo", "debugging"]
---

# Lab 5: Visualization, Simulation & Tools

Bring your ROS 2 knowledge to life with visualization, simulation, and debugging tools.

## Lab Objectives

By completing Lab 5, you will:

- ✅ Visualize robot state in RViz2
- ✅ Create and debug transform trees with TF2
- ✅ Simulate a mobile robot in Gazebo
- ✅ Debug ROS 2 systems using rqt tools
- ✅ Write tests for ROS 2 nodes
- ✅ Record and analyze rosbags

## Lab Structure

### Exercise 1: RViz2 Visualization (30 min)
- Load robot URDF into RViz2
- Visualize sensor data (LiDAR, camera)
- Create custom markers for debugging
- Save and load configurations

### Exercise 2: Transform Management (30 min)
- Broadcast static transforms
- Look up transforms between frames
- Debug transform trees
- Visualize transforms in RViz2

### Exercise 3: Gazebo Simulation (45 min)
- Create a simple robot URDF
- Spawn robot in Gazebo
- Add simulated sensors
- Control robot from ROS 2 nodes

### Exercise 4: Debugging Workflows (30 min)
- Use rqt_graph to visualize node connections
- Monitor topics with rqt_topic
- Call services with rqt_service_caller
- Record and replay rosbags

### Exercise 5: Unit Testing (30 min)
- Write tests for a simple ROS 2 node
- Test subscribers and services
- Run tests with pytest
- Generate coverage reports

## Prerequisites

- ✅ Chapters 1-4 completed
- ✅ All labs 1-4 completed
- ✅ ROS 2 development environment configured
- ✅ Basic Python testing knowledge

## Lab Completion Checklist

- [ ] RViz2 displays robot model with sensor data
- [ ] Transform tree visualized and debugged
- [ ] Robot successfully spawned in Gazebo
- [ ] Gazebo sensors publishing data
- [ ] rqt tools used for system inspection
- [ ] Rosbag recorded and replayed successfully
- [ ] Unit tests written and passing
- [ ] Code coverage report generated

## Tips for Success

```
RViz2 Tips:
├─ Set Fixed Frame to 'map' or 'base_link'
├─ Start with RobotModel display
├─ Add sensor displays one at a time
└─ Save configurations for reuse

Transform Tips:
├─ Always handle lookup exceptions
├─ Use ros2 run tf2_tools view_frames
├─ Check frame names are correct (case-sensitive)
└─ Broadcast at 10-50 Hz for dynamic transforms

Gazebo Tips:
├─ Start with simple geometries
├─ Test URDF with check_urdf tool
├─ Use realistic physics parameters
└─ Record simulations to rosbag

Debugging Tips:
├─ Use rqt_graph to understand architecture
├─ Record rosbags for analysis
├─ Profile with rqt tools
└─ Check logs first with ros2 topic echo
```

## Real-World Application

After Lab 5, you have the tools to:
- Develop and test complete robot systems
- Debug complex multi-node architectures
- Simulate and validate before deployment
- Monitor production systems with confidence

---

## Next Steps

Congratulations on completing the ROS 2 Fundamentals module! You now have:

✅ Chapters 1-5 completed (Fundamentals → Tools)
✅ 5 hands-on labs with practical exercises
✅ Understanding of complete robot development workflow
✅ Tools to build production-quality ROS 2 systems

**Where to go next:**
- Advanced topics: MoveIt, Nav2, sensor drivers
- Production patterns: Launch systems, parameter servers
- Real hardware: Work with actual robots
- Research: Implement novel algorithms

You're ready to build real robots!
