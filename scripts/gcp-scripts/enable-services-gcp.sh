#!/bin/bash

# Set variables. Override these from the environment when running the script.
SERVICE_ACCOUNT_EMAIL="${SERVICE_ACCOUNT_EMAIL:-service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com}"
KEY_FILE="${GOOGLE_APPLICATION_CREDENTIALS:-}"
PROJECT_ID="${PROJECT_ID:-decoded-keel-240703}"
APIS=(
    'healthcare.googleapis.com'
    'aiplatform.googleapis.com'
    'generativeai.googleapis.com'
    'enterprisesearch.googleapis.com'
    'cloudidentity.googleapis.com'
    'iam.googleapis.com'
    'bigquery.googleapis.com'
    'datastudio.googleapis.com'
    'dialogflow.googleapis.com'
) # List of APIs to enable
ENABLED_APIS=() # Array to store enabled APIs

# Roles to add
declare -A ROLES
ROLES=(
    ["service-15692119090@gcp-sa-aiplatform.iam.gserviceaccount.com"]="roles/aiplatform.serviceAgent"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/bigquery.dataViewer"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/bigquery.jobUser"
    ["service-15692119090@compute-system.iam.gserviceaccount.com"]="roles/compute.serviceAgent"
    ["service-15692119090@dataflow-service-producer-prod.iam.gserviceaccount.com"]="roles/dataflow.serviceAgent"
    ["service-15692119090@gcp-sa-discoveryengine.iam.gserviceaccount.com"]="roles/discoveryengine.serviceAgent"
    ["15692119090-compute@developer.gserviceaccount.com"]="roles/editor"
    ["15692119090@cloudservices.gserviceaccount.com"]="roles/editor"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/editor"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/healthcare.datasetAdmin"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/healthcare.dicomStoreAdmin"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/healthcare.fhirStoreAdmin"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/healthcare.hl7V2StoreAdmin"
    ["service-15692119090@gcp-sa-healthcare.iam.gserviceaccount.com"]="roles/healthcare.serviceAgent"
    ["service-15692119090@gcp-sa-notebooks.iam.gserviceaccount.com"]="roles/notebooks.serviceAgent"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/owner"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/serviceusage.serviceUsageAdmin"
    ["service-account-gcp-1@decoded-keel-240703.iam.gserviceaccount.com"]="roles/serviceusage.serviceUsageConsumer"
)

if [ -z "$KEY_FILE" ]; then
    echo "Set GOOGLE_APPLICATION_CREDENTIALS to the service-account key file path before running."
    exit 1
fi

# Activate the service account
gcloud auth activate-service-account "$SERVICE_ACCOUNT_EMAIL" --key-file="$KEY_FILE"

# Set the account and project
gcloud config set account "$SERVICE_ACCOUNT_EMAIL"
gcloud config set project "$PROJECT_ID"

# Function to check if an API is enabled
is_api_enabled() {
    local api=$1
    gcloud services list --enabled --project="$PROJECT_ID" | grep -q "$api"
}

# Function to check if a role is assigned to a member
is_role_assigned() {
    local member=$1
    local role=$2
    gcloud projects get-iam-policy "$PROJECT_ID" --flatten="bindings[]" --format="table(bindings.role)" --filter="bindings.members:$member" | grep -q "$role"
}

# Function to enable an API with error handling
enable_api() {
    local api=$1
    if ! is_api_enabled "$api"; then
        echo "Enabling API: $api"
        if gcloud services enable "$api" --project="$PROJECT_ID"; then
            echo "Successfully enabled API: $api"
            ENABLED_APIS+=("$api") # Add enabled API to the list
        else
            echo "Failed to enable API: $api"
        fi
    else
        echo "API already enabled: $api"
    fi
}

# Function to assign roles to the service account
assign_role() {
    local member=$1
    local role=$2
    if is_role_assigned "$member" "$role"; then
        echo "Role $role already assigned to member $member"
    else
        echo "Adding role: $role for member: $member"
        if gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$member" --role="$role"; then
            echo "Successfully added role: $role for member: $member"
        else
            echo "Failed to add role: $role for member: $member"
        fi
    fi
}

# Ensure necessary roles are assigned to the service account
for role in "roles/serviceusage.serviceUsageAdmin" "roles/owner"; do
    assign_role "$SERVICE_ACCOUNT_EMAIL" "$role"
done

# Enable APIs
for api in "${APIS[@]}"; do
    enable_api "$api"
done

# Add roles if not already assigned
for member in "${!ROLES[@]}"; do
    role="${ROLES[$member]}"
    assign_role "$member" "$role"
done

# Print all enabled APIs
echo "All specified APIs processed:"
for api in "${ENABLED_APIS[@]}"; do
    echo "$api"
done
