#!/bin/bash

# Step 1: Download and add Microsoft signing key
echo "Adding Microsoft signing key..."
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > microsoft.gpg
sudo install -o root -g root -m 644 microsoft.gpg /etc/apt/trusted.gpg.d/

# Step 2: Add the Microsoft Edge repository
echo "Adding Microsoft Edge repository..."
sudo sh -c 'echo "deb [arch=amd64] https://packages.microsoft.com/repos/edge stable main" > /etc/apt/sources.list.d/microsoft-edge-dev.list'

# Step 3: Update the package list
echo "Updating package list..."
sudo apt update

# Step 4: Install Microsoft Edge
echo "Installing Microsoft Edge..."
sudo apt install -y microsoft-edge-stable

# Cleanup the gpg key file
rm microsoft.gpg

# Completion message
echo "Microsoft Edge has been installed successfully."
