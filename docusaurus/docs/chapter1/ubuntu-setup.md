---
id: chapter1-ubuntu-setup
title: "Ubuntu 22.04 Setup"
sidebar_position: 1
description: "Install and configure Ubuntu 22.04 as the foundation for ROS 2 Humble development"
keywords: ["Ubuntu", "Linux", "installation", "setup", "Jammy"]
---

# Ubuntu 22.04 Setup

Ubuntu 22.04 LTS (Jammy Jellyfish) is the recommended operating system for ROS 2 Humble. This section guides you through installing and configuring Ubuntu 22.04, whether on physical hardware or a virtual machine.

## System Requirements

### Minimum Requirements
- **CPU**: Intel or AMD processor (2 cores minimum)
- **RAM**: 4 GB (8 GB recommended)
- **Disk Space**: 20 GB (50 GB recommended for development)
- **Network**: Internet connection for package downloads

### Supported Installation Methods
1. **Physical Machine**: Direct installation on laptop/desktop
2. **Virtual Machine**: VirtualBox, VMware, Hyper-V, or KVM
3. **Cloud**: AWS, Azure, GCP, DigitalOcean (Ubuntu 22.04 images available)
4. **WSL 2**: Windows Subsystem for Linux (limited support)

## Option 1: Physical Machine Installation

### Step 1: Download Ubuntu 22.04

Visit [ubuntu.com/download/desktop](https://ubuntu.com/download/desktop) and download:
- **File**: `ubuntu-22.04.x-desktop-amd64.iso`
- **Size**: ~3.5 GB
- **Checksum**: Verify on download page

### Step 2: Create Installation Media

**On Linux/macOS**:
```bash
# Verify ISO
sha256sum ubuntu-22.04.x-desktop-amd64.iso

# Write to USB (replace sdX with your device)
sudo dd if=ubuntu-22.04.x-desktop-amd64.iso of=/dev/sdX bs=4M status=progress
sudo sync
```

**On Windows**:
- Use [Rufus](https://rufus.ie/) or [Etcher](https://www.balena.io/etcher/)
- Select ISO file and USB drive
- Click "Write"

### Step 3: Boot and Install

1. Insert USB drive and reboot
2. Press `F12`, `F2`, or `DEL` (varies by manufacturer) to enter BIOS
3. Set boot order: USB first
4. Follow Ubuntu installer:
   - Select language
   - Connect to WiFi (optional at this stage)
   - Choose "Normal Installation"
   - Select installation disk (⚠️ **WARNING**: This will erase the disk)
   - Create user account
   - Wait for installation (10-20 minutes)

## Option 2: Virtual Machine Installation

### VirtualBox Setup (Recommended)

**Install VirtualBox**:
- Download from [virtualbox.org](https://www.virtualbox.org/)
- Install on your host OS (Windows, macOS, Linux)

**Create Virtual Machine**:
```
1. Click "New"
2. Name: "ROS2-Dev"
3. Machine Folder: (default)
4. Type: Linux
5. Version: Ubuntu (64-bit)
6. Memory: 4096 MB minimum (8192 recommended)
7. Hard Disk: 50 GB dynamically allocated
```

**Configure VM**:
```
1. Settings → System → Processor: 4 CPUs if available
2. Settings → Display → Video Memory: 128 MB
3. Settings → Network → Attached to: Bridged Adapter (for host access)
```

**Install Ubuntu**:
1. Insert ISO: Settings → Storage → Controller IDE → Mount ubuntu ISO
2. Start VM and follow installation steps above

## Initial Configuration

### Update System

After installation, open Terminal (`Ctrl+Alt+T`) and update packages:

```bash
# Update package lists
sudo apt update

# Upgrade packages
sudo apt upgrade -y

# Install essential development tools
sudo apt install -y build-essential git curl wget python3-pip
```

### Configure Package Manager

```bash
# Add universe repository (optional packages)
sudo add-apt-repository universe

# Update lists
sudo apt update

# Verify repositories
apt policy | head -20
```

### Enable SSH (Optional)

If you want remote access:

```bash
# Install SSH server
sudo apt install openssh-server openssh-client -y

# Enable SSH
sudo systemctl enable ssh
sudo systemctl start ssh

# Check SSH is running
sudo systemctl status ssh
```

## User Configuration

### User Groups and Permissions

```bash
# Add your user to sudo group (if not already)
sudo usermod -aG sudo $USER

# Verify sudo access
groups $USER

# No password sudo for development (optional, less secure)
# sudo visudo
# Add line: username ALL=(ALL) NOPASSWD:ALL
```

### Configure Shell

**Recommended: Bash or Zsh**

```bash
# Install Zsh (optional, for enhanced terminal)
sudo apt install zsh -y
chsh -s /bin/zsh

# Or stick with Bash (default)
```

**Create ~/.bashrc alias for ROS 2** (we'll complete this later):

```bash
# Edit bashrc
nano ~/.bashrc

# Add at end:
# source /opt/ros/humble/setup.bash
# export ROS_DOMAIN_ID=0
```

## Network Configuration

### Set Static Hostname

```bash
# View current hostname
hostname

# Set new hostname (optional)
sudo hostnamectl set-hostname ros2-dev
```

### DNS Configuration

```bash
# Check current DNS
cat /etc/resolv.conf

# If needed, configure netplan (Ubuntu 20.04+)
sudo nano /etc/netplan/00-installer-config.yaml
```

Example netplan config:
```yaml
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: true
      nameservers:
        addresses: [8.8.8.8, 8.8.4.4]
```

Apply changes:
```bash
sudo netplan apply
```

## Essential Development Tools

### Install Python 3.11 (Already in Ubuntu 22.04)

```bash
# Verify Python 3 installation
python3 --version
# Output: Python 3.10.x or 3.11.x

# Install pip if needed
sudo apt install python3-pip -y

# Upgrade pip
python3 -m pip install --upgrade pip
```

### Install Text Editors

```bash
# VS Code (Recommended for ROS 2)
sudo snap install code --classic

# Alternative: nano (already installed), vim, gedit
sudo apt install gedit vim -y
```

### Install Build Tools

```bash
# Build essentials (compilers, make)
sudo apt install build-essential -y

# CMake (for ROS 2)
sudo apt install cmake -y

# Git (version control)
git --version
```

## Verify Installation

### Check System Information

```bash
# Display system info
uname -a

# Output should include:
# Linux [hostname] 5.15.0-x-generic #x-Ubuntu SMP [date]

# Check Ubuntu version
lsb_release -a

# Output should show:
# Release: 22.04
```

### Verify Disk Space

```bash
# Check available disk space
df -h

# Output should show /dev/sda1 or similar with available space
```

### Verify Internet Connection

```bash
# Ping external server
ping -c 3 8.8.8.8

# Check DNS
nslookup google.com
```

## Troubleshooting

### Screen Resolution Issues

```bash
# Check available resolutions
xrandr

# Set resolution (example)
xrandr -s 1920x1080
```

### Virtual Machine Graphics Performance

If using VirtualBox:
```bash
# Enable 3D acceleration (if supported)
# In VirtualBox: Settings → Display → Enable 3D Acceleration ✓

# Install guest additions
sudo apt install virtualbox-guest-additions-iso -y
sudo reboot
```

### Network Not Working in VM

```bash
# Check network interface
ip link show

# Restart network
sudo systemctl restart networking

# Test connection
ping 8.8.8.8
```

## Next Steps

Once Ubuntu 22.04 is installed and configured:

1. ✅ **Complete**: Ubuntu 22.04 ready
2. **Next**: Proceed to [ROS 2 Installation](./ros2-install.md)
3. **Then**: [Workspace Setup](./workspace-setup.md)

## References

- [Ubuntu 22.04 Official Documentation](https://ubuntu.com/server/docs)
- [Ubuntu Desktop Guide](https://help.ubuntu.com/stable/ubuntu-help/index.html)
- [VirtualBox Documentation](https://www.virtualbox.org/wiki/Documentation)
- [ROS 2 Installation Requirements](https://docs.ros.org/en/humble/Installation.html)
