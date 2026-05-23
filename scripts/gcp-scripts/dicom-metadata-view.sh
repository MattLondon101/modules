#!/bin/bash

# Set your project variables
PROJECT_ID="decoded-keel-240703"
LOCATION="us-east1"
DATASET_ID="data-dicom-1"
DICOM_STORE_ID="dicom-store-1"
GCS_URI="gs://gcs-public-data--healthcare-nih-chest-xray/dicom/00000001_000.dcm"  # Replace with your GCS URI

# Log file directory and name
LOG_DIR="./logs"  # Replace with your desired log directory
LOG_FILE="$LOG_DIR/dicom_metadata_view.log"

# Create the log directory if it doesn't exist
mkdir -p "$LOG_DIR"

# Enable the Healthcare API
enable_api() {
    API_NAME="healthcare.googleapis.com"
    if ! gcloud services list --enabled --project="$PROJECT_ID" | grep -q "$API_NAME"; then
        echo "Enabling $API_NAME API..." | tee -a "$LOG_FILE"
        gcloud services enable "$API_NAME" --project="$PROJECT_ID" | tee -a "$LOG_FILE"
        echo "$API_NAME API enabled." | tee -a "$LOG_FILE"
    else
        echo "$API_NAME API already enabled." | tee -a "$LOG_FILE"
    fi
}

# Create a dataset
create_dataset() {
    if gcloud healthcare datasets describe "$DATASET_ID" --location="$LOCATION" --project="$PROJECT_ID" > /dev/null 2>&1; then
        echo "Dataset $DATASET_ID already exists." | tee -a "$LOG_FILE"
    else
        echo "Creating dataset: $DATASET_ID..." | tee -a "$LOG_FILE"
        gcloud healthcare datasets create "$DATASET_ID" --location="$LOCATION" --project="$PROJECT_ID" | tee -a "$LOG_FILE"
        echo "Dataset $DATASET_ID created." | tee -a "$LOG_FILE"
    fi
}

# Create a DICOM store
create_dicom_store() {
    if gcloud healthcare dicom-stores describe "$DICOM_STORE_ID" --dataset="$DATASET_ID" --location="$LOCATION" --project="$PROJECT_ID" > /dev/null 2>&1; then
        echo "DICOM store $DICOM_STORE_ID already exists." | tee -a "$LOG_FILE"
    else
        echo "Creating DICOM store: $DICOM_STORE_ID..." | tee -a "$LOG_FILE"
        gcloud healthcare dicom-stores create "$DICOM_STORE_ID" --dataset="$DATASET_ID" --location="$LOCATION" --project="$PROJECT_ID" | tee -a "$LOG_FILE"
        echo "DICOM store $DICOM_STORE_ID created." | tee -a "$LOG_FILE"
    fi
}

# Import DICOM instance from GCS
import_dicom_instance() {
    echo "Importing DICOM instance from GCS..." | tee -a "$LOG_FILE"
    if gcloud healthcare dicom-stores import gcs "$DICOM_STORE_ID" \
        --project="$PROJECT_ID" \
        --dataset="$DATASET_ID" \
        --location="$LOCATION" \
        --gcs-uri="$GCS_URI"; then
        echo "DICOM instance imported successfully." | tee -a "$LOG_FILE"
    else
        echo "Failed to import DICOM instance." | tee -a "$LOG_FILE"
    fi
}

# Search DICOM instances using DICOMweb and retrieve metadata
search_dicom_instances() {
    echo "Searching for DICOM instances..." | tee -a "$LOG_FILE"
    SEARCH_URL="https://healthcare.googleapis.com/v1/projects/$PROJECT_ID/locations/$LOCATION/datasets/$DATASET_ID/dicomStores/$DICOM_STORE_ID/dicomWeb/instances"

    RESPONSE=$(curl -s -X GET "$SEARCH_URL" \
        -H "Authorization: Bearer $(gcloud auth print-access-token)" \
        -H "Accept: application/dicom+json")

    if [ $? -eq 0 ]; then
        echo "DICOM Instances found:" | tee -a "$LOG_FILE"
        echo "$RESPONSE" | jq | tee -a "$LOG_FILE"  # Pretty-print JSON to log file if available
    else
        echo "Failed to search for DICOM instances." | tee -a "$LOG_FILE"
    fi
}

# Retrieve and print metadata for all DICOM instances
view_all_dicom_metadata() {
    echo "Retrieving metadata for all DICOM instances..." | tee -a "$LOG_FILE"
    SEARCH_URL="https://healthcare.googleapis.com/v1/projects/$PROJECT_ID/locations/$LOCATION/datasets/$DATASET_ID/dicomStores/$DICOM_STORE_ID/dicomWeb/instances"

    INSTANCES=$(curl -s -X GET "$SEARCH_URL" \
        -H "Authorization: Bearer $(gcloud auth print-access-token)" \
        -H "Accept: application/dicom+json")

    INSTANCE_IDS=$(echo "$INSTANCES" | jq -r '.[] | .["00080018"].Value[0]')  # SOP Instance UID

    for DICOM_INSTANCE_ID in $INSTANCE_IDS; do
        METADATA_URL="https://healthcare.googleapis.com/v1/projects/$PROJECT_ID/locations/$LOCATION/datasets/$DATASET_ID/dicomStores/$DICOM_STORE_ID/dicomWeb/instances/$DICOM_INSTANCE_ID/metadata"

        METADATA=$(curl -s -X GET "$METADATA_URL" \
            -H "Authorization: Bearer $(gcloud auth print-access-token)" \
            -H "Accept: application/dicom+json")

        if [ $? -eq 0 ]; then
            echo "Metadata for DICOM Instance ID $DICOM_INSTANCE_ID:" | tee -a "$LOG_FILE"
            echo "$METADATA" | jq | tee -a "$LOG_FILE"  # Pretty-print metadata using jq to log file
        else
            echo "Failed to retrieve metadata for DICOM Instance ID $DICOM_INSTANCE_ID." | tee -a "$LOG_FILE"
        fi
    done
}

# Main script execution
enable_api
create_dataset
create_dicom_store
import_dicom_instance
search_dicom_instances
view_all_dicom_metadata
