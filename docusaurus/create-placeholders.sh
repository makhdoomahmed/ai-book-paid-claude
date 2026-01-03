#!/bin/bash

# Create placeholder markdown files for all chapters, labs, and reference docs

create_placeholder() {
    local path=$1
    local title=$2
    local id=$3

    mkdir -p "$(dirname "$path")"
    cat > "$path" << EOF
---
id: $id
title: "$title"
sidebar_position: 1
---

# $title

This section is under development and will contain comprehensive documentation for the ROS 2 learning module.

## Content Overview

This page will cover:
- Core concepts and fundamentals
- Practical examples and use cases
- Code snippets and implementations
- Best practices and troubleshooting
- Links to related resources

## Coming Soon

The full content will be available in the next update. Check back soon!

---

**Note**: All documentation is being actively developed. If you have questions or suggestions, please reach out to the development team.
EOF
}

# Create Chapter 1 files
create_placeholder "docs/chapter1/ubuntu-setup.md" "Ubuntu 22.04 Setup" "chapter1-ubuntu-setup"
create_placeholder "docs/chapter1/ros2-install.md" "ROS 2 Humble Installation" "chapter1-ros2-install"
create_placeholder "docs/chapter1/workspace-setup.md" "Workspace Setup" "chapter1-workspace-setup"
create_placeholder "docs/chapter1/verification.md" "Installation Verification" "chapter1-verification"

# Create Chapter 2 files
create_placeholder "docs/chapter2/intro.md" "Chapter 2: ROS 2 Architecture" "chapter2-intro"
create_placeholder "docs/chapter2/nodes-topics-services.md" "Nodes, Topics, Services" "chapter2-nodes-topics-services"
create_placeholder "docs/chapter2/middleware-dds.md" "Middleware & DDS" "chapter2-middleware-dds"
create_placeholder "docs/chapter2/qos-policies.md" "QoS Policies" "chapter2-qos-policies"
create_placeholder "docs/chapter2/executors-threading.md" "Executors & Threading" "chapter2-executors-threading"

# Create Chapter 3 files
create_placeholder "docs/chapter3/intro.md" "Chapter 3: Publisher-Subscriber Pattern" "chapter3-intro"
create_placeholder "docs/chapter3/message-filtering.md" "Message Filtering" "chapter3-message-filtering"
create_placeholder "docs/chapter3/qos-matching.md" "QoS Matching" "chapter3-qos-matching"
create_placeholder "docs/chapter3/latency-optimization.md" "Latency Optimization" "chapter3-latency-optimization"
create_placeholder "docs/chapter3/multi-topic-subscriptions.md" "Multi-Topic Subscriptions" "chapter3-multi-topic-subscriptions"
create_placeholder "docs/chapter3/sensor-messages.md" "Sensor Messages" "chapter3-sensor-messages"

# Create Chapter 4 files
create_placeholder "docs/chapter4/intro.md" "Chapter 4: Services & Actions" "chapter4-intro"
create_placeholder "docs/chapter4/service-definition.md" "Service Definition" "chapter4-service-definition"
create_placeholder "docs/chapter4/client-server.md" "Client-Server Patterns" "chapter4-client-server"
create_placeholder "docs/chapter4/actions-vs-services.md" "Actions vs Services" "chapter4-actions-vs-services"
create_placeholder "docs/chapter4/action-pattern.md" "Action Pattern" "chapter4-action-pattern"
create_placeholder "docs/chapter4/control-messages.md" "Control Messages" "chapter4-control-messages"

# Create Chapter 5 files
create_placeholder "docs/chapter5/intro.md" "Chapter 5: Advanced Topics" "chapter5-intro"
create_placeholder "docs/chapter5/tf2-transforms.md" "TF2 Transforms" "chapter5-tf2-transforms"
create_placeholder "docs/chapter5/gazebo-simulation.md" "Gazebo Simulation" "chapter5-gazebo-simulation"
create_placeholder "docs/chapter5/testing-ros2.md" "Testing ROS 2" "chapter5-testing-ros2"
create_placeholder "docs/chapter5/debugging-tools.md" "Debugging Tools" "chapter5-debugging-tools"
create_placeholder "docs/chapter5/rviz2-basics.md" "RViz2 Basics" "chapter5-rviz2-basics"

# Create Lab files
create_placeholder "docs/labs/lab1/overview.md" "Lab 1: Overview" "lab1-overview"
create_placeholder "docs/labs/lab1/commands.md" "Lab 1: Verification Commands" "lab1-commands"
create_placeholder "docs/labs/lab1/troubleshooting.md" "Lab 1: Troubleshooting" "lab1-troubleshooting"

create_placeholder "docs/labs/lab2/overview.md" "Lab 2: Overview" "lab2-overview"
create_placeholder "docs/labs/lab2/talker-listener.md" "Lab 2: Talker-Listener" "lab2-talker-listener"
create_placeholder "docs/labs/lab2/testing.md" "Lab 2: Testing" "lab2-testing"

create_placeholder "docs/labs/lab3/overview.md" "Lab 3: Overview" "lab3-overview"
create_placeholder "docs/labs/lab3/joint-state-publisher.md" "Lab 3: Joint State Publisher" "lab3-joint-state-publisher"
create_placeholder "docs/labs/lab3/latency-measurement.md" "Lab 3: Latency Measurement" "lab3-latency-measurement"

create_placeholder "docs/labs/lab4/overview.md" "Lab 4: Overview" "lab4-overview"
create_placeholder "docs/labs/lab4/service-server.md" "Lab 4: Service Server" "lab4-service-server"
create_placeholder "docs/labs/lab4/action-implementation.md" "Lab 4: Action Implementation" "lab4-action-implementation"

create_placeholder "docs/labs/lab5/overview.md" "Lab 5: Overview" "lab5-overview"
create_placeholder "docs/labs/lab5/gazebo-launch.md" "Lab 5: Gazebo Launch" "lab5-gazebo-launch"
create_placeholder "docs/labs/lab5/pytest-validation.md" "Lab 5: PyTest Validation" "lab5-pytest-validation"

# Create Reference files
create_placeholder "docs/reference/ros2-commands.md" "ROS 2 Commands Reference" "reference-ros2-commands"
create_placeholder "docs/reference/message-types.md" "Message Types Reference" "reference-message-types"
create_placeholder "docs/reference/qos-reference.md" "QoS Reference" "reference-qos-reference"
create_placeholder "docs/reference/glossary.md" "Glossary" "reference-glossary"

echo "✅ All placeholder files created successfully!"
echo "Created:"
echo "  - 5 chapters with 25 sections total"
echo "  - 5 labs with 15 sections total"
echo "  - 4 reference pages"
echo ""
echo "Total: 44 placeholder documentation files ready for content authoring"
