#!/bin/bash

# Function to check if a command is installed
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Prompt for sudo password
sudo -v

# Update the system
if ! command_exists apt; then
    echo "Error: This script is intended for Ubuntu systems."
    exit 1
fi

echo "Updating system..."
sudo apt update && sudo apt upgrade -y

# Install Docker if it's not installed
if ! command_exists docker; then
    echo "Installing Docker..."
    sudo apt install apt-transport-https ca-certificates curl software-properties-common -y
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -
    sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable"
    sudo apt update
    sudo apt install docker-ce -y
    sudo systemctl start docker
    sudo systemctl enable docker
else
    echo "Docker is already installed."
fi

# Install Ollama
if ! command_exists ollama; then
    echo "Installing Ollama..."
    curl -sSL https://ollama.com/download.sh | sh
else
    echo "Ollama is already installed."
fi

# Add user to the Docker group
if ! groups $USER | grep -q "\bdocker\b"; then
    echo "Adding user to the Docker group..."
    sudo usermod -aG docker $USER
    echo "You need to log out and log back in for the changes to take effect."
else
    echo "User is already in the Docker group."
fi

echo "Installation completed."
