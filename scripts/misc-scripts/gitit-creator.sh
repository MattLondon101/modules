#!/bin/bash

# Variables
REPO_NAME="modules"
GITHUB_USER="MattLondon101"
REPO_URL="git@github.com:${GITHUB_USER}/${REPO_NAME}.git"
LOCAL_REPO_PATH="."  # Change this to your desired local path

# Check if the remote repository exists
if gh repo view "${GITHUB_USER}/${REPO_NAME}" &> /dev/null; then
    echo "Repository ${REPO_NAME} already exists."
else
    echo "Creating private repository ${REPO_NAME}..."
    gh repo create "${REPO_NAME}" --private --description "Private repository for ${REPO_NAME}"
fi

# Create the local repository directory if it doesn't exist
if [ ! -d "$LOCAL_REPO_PATH" ]; then
    mkdir -p "$LOCAL_REPO_PATH"
    echo "Created local repository directory at ${LOCAL_REPO_PATH}."
fi

# Change to the local repository directory
cd "$LOCAL_REPO_PATH"

# Initialize Git repository
if [ ! -d ".git" ]; then
    git init
    echo "Initialized a new Git repository."
else
    echo "Git repository already initialized."
fi

# Add, commit, and push
git add .
git commit -m "update"
git branch -M main
git remote add origin "${REPO_URL}"
git push -u origin main

echo "Successfully pushed to ${REPO_URL}"
