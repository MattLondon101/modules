#!/bin/bash

# Update package list and install necessary dependencies
sudo apt-get update
sudo apt-get install -y wget gnupg2

# Add Google Chrome repository
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list

# Install Google Chrome Stable
sudo apt-get update
sudo apt-get install -y google-chrome-stable
