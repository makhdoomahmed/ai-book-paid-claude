---
id: lab1-overview
title: "Lab 1: Installation Verification Hands-On"
sidebar_position: 1
description: "Hands-on exercises to verify ROS 2 Humble installation and learn basic commands"
keywords: ["lab", "hands-on", "exercises", "verification", "commands"]
---

# Lab 1: Installation Verification Hands-On

Lab 1 provides practical hands-on exercises to verify your ROS 2 Humble installation is working correctly. Through these exercises, you'll learn essential ROS 2 commands and concepts.

## Lab Objectives

By completing Lab 1, you will:

- ✅ Verify ROS 2 is correctly installed
- ✅ Understand basic ROS 2 command-line tools
- ✅ Run and interact with ROS 2 nodes
- ✅ Use publishers and subscribers
- ✅ Inspect running systems with diagnostic tools
- ✅ Troubleshoot common installation issues

## Estimated Duration

- **Total Time**: 1-2 hours
- **Setup**: 10 minutes
- **Exercise 1**: 15 minutes
- **Exercise 2**: 20 minutes
- **Exercise 3**: 20 minutes
- **Exercise 4**: 15 minutes
- **Troubleshooting** (if needed): 10-30 minutes

## Prerequisites

Before starting Lab 1, ensure:

1. ✅ Ubuntu 22.04 LTS installed
2. ✅ ROS 2 Humble installed (`ros2 --version` works)
3. ✅ Terminal/command-line access
4. ✅ Text editor (nano, vim, VS Code)
5. ✅ Multiple terminal windows (at least 3-4)

## Lab Structure

Lab 1 consists of four main sections:

### Section 1: Verification Commands
**File**: [Lab 1: Verification Commands](./commands.md)

Learn and practice essential ROS 2 commands for:
- Checking installation versions
- Listing packages and topics
- Inspecting nodes
- Discovering services and actions

**Time**: 15-20 minutes
**Difficulty**: Beginner

### Section 2: Running Demo Applications
**File**: [Lab 1: Verification Commands](./commands.md#demo-applications)

Execute talker-listener demos to verify:
- Node communication
- Publisher-subscriber functionality
- Message passing
- Network connectivity

**Time**: 20-30 minutes
**Difficulty**: Beginner

### Section 3: System Inspection Tools
**File**: [Lab 1: Verification Commands](./commands.md#system-inspection)

Use diagnostic tools to:
- Monitor running nodes
- Inspect topics and their messages
- Check node parameters
- Analyze system health

**Time**: 15-20 minutes
**Difficulty**: Beginner-Intermediate

### Section 4: Troubleshooting
**File**: [Lab 1: Troubleshooting](./troubleshooting.md)

Solve common problems:
- "ros2 command not found"
- Network connectivity issues
- Missing packages
- Environment setup problems

**Time**: As needed
**Difficulty**: Intermediate

## Learning Outcomes

### Knowledge
By completing this lab, you'll understand:
- How to verify ROS 2 installation
- Basic ROS 2 command-line usage
- Node communication concepts
- System inspection and debugging

### Skills
You'll be able to:
- Run ROS 2 commands from terminal
- Launch demo applications
- Monitor and inspect running nodes
- Interpret error messages
- Fix basic installation problems

### Confidence
You'll feel comfortable:
- Using ROS 2 terminal tools
- Diagnosing ROS 2 problems
- Explaining ROS 2 basics to others
- Proceeding to Chapter 2

## Getting Started

### Option 1: Quick Start (For Experienced Users)

If you have terminal experience, jump directly to:
1. [Verification Commands](./commands.md) - Run all commands
2. [Troubleshooting](./troubleshooting.md) - Check for any issues

**Estimated time**: 45 minutes

### Option 2: Guided Path (Recommended)

Follow this step-by-step path:
1. **Read** this overview (5 min)
2. **Follow** [Verification Commands](./commands.md) with explanations (30 min)
3. **Try** all exercises hands-on (45 min)
4. **Reference** [Troubleshooting](./troubleshooting.md) if needed (10-30 min)

**Estimated time**: 1-2 hours

### Option 3: Advanced Path

For experienced ROS 1 users:
1. Run [Verification Commands](./commands.md) - skim for anything unfamiliar
2. Focus on [Troubleshooting](./troubleshooting.md) - common migration issues
3. Consult [Advanced Diagnostics](./commands.md#advanced-diagnostics) section

**Estimated time**: 30-45 minutes

## Success Criteria

You've successfully completed Lab 1 when:

| Criterion | How to Verify |
|-----------|---------------|
| Installation verified | `ros2 --version` outputs `ROS 2 humble` |
| Package discovery works | `ros2 pkg list \| wc -l` shows 400+ packages |
| Talker runs | `ros2 run demo_nodes_cpp talker` publishes messages |
| Listener receives | `ros2 run demo_nodes_cpp listener` receives messages |
| Node inspection works | `ros2 node list` shows active nodes |
| Topic echo works | `ros2 topic echo /chatter` displays published data |
| Workspace builds | `colcon build` in ~/ros2_ws succeeds |

## Tips for Success

### General Tips
- ✅ **Take notes** of command outputs for reference
- ✅ **Open multiple terminals** (minimum 3-4) for demos
- ✅ **Source setup files** in each new terminal
- ✅ **Read error messages** carefully - they usually describe the problem
- ✅ **Search for errors** in the [Troubleshooting](./troubleshooting.md) section

### Common Mistakes to Avoid
- ❌ Forgetting to `source` setup files in new terminals
- ❌ Running talker and listener in same terminal
- ❌ Using different ROS_DOMAIN_ID values on different terminals
- ❌ Not installing demo packages before running them
- ❌ Mixing different ROS 2 distros (iron vs humble)

### Performance Optimization
- 💡 **Open terminals beforehand** to save time
- 💡 **Copy-paste long commands** to avoid typing errors
- 💡 **Keep troubleshooting guide open** while working
- 💡 **Take screenshots** of successful runs for reference

## What's Next?

After completing Lab 1:

1. ✅ **Current**: Lab 1 complete
2. **Next**: Proceed to [Chapter 2: ROS 2 Architecture](../../chapter2/intro.md)
3. **Then**: Learn about nodes, topics, services in Chapter 2

## Q&A Section

### Q: How long should Lab 1 take?
**A**: 1-2 hours for thorough completion, 45 minutes for experienced users.

### Q: Can I skip Lab 1?
**A**: Not recommended. Lab 1 verifies your installation works before proceeding to development.

### Q: What if I get stuck?
**A**: Check the [Troubleshooting](./troubleshooting.md) section. If not listed there, reread relevant Chapter 1 sections.

### Q: Do I need admin access?
**A**: No, but your user needs sudo access (should already be configured if installed properly).

### Q: Can I run Lab 1 on different distributions?
**A**: These exercises are specifically for Ubuntu 22.04 + ROS 2 Humble. Other versions may vary.

## Files in This Lab

| File | Purpose | Time |
|------|---------|------|
| `overview.md` | This file - Lab overview | - |
| `commands.md` | Verification commands with explanations | 45 min |
| `troubleshooting.md` | Common issues and solutions | 10-30 min |

## How to Use These Lab Files

1. **Read** the current page (overview)
2. **Follow** commands.md section by section
3. **Execute** each command and understand the output
4. **Try** variations (e.g., with different flags)
5. **Reference** troubleshooting.md if you hit errors
6. **Review** what you learned before proceeding

## Feedback

If you find:
- **Errors** in lab instructions
- **Confusing** explanations
- **Missing** troubleshooting scenarios
- **Outdated** commands

Please note the issue and section for feedback.

## Next Steps

Ready to start? Go to [Lab 1: Verification Commands](./commands.md) →
