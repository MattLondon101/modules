
## Datasets
# List datasets
gcloud healthcare datasets list --location us-east1 --project=decoded-keel-240703

# List data stores
gcloud healthcare dicom-stores list --dataset='data-dicom-1' --location=us-east1 --project=decoded-keel-240703




## Computer Engine
# list snapshots
gcloud compute snapshots list

# start Compute Engine instance
gcloud compute instances start project--decoded-keel-240703--1 --zone=us-east1-c
# connect to instance
gcloud compute ssh project--decoded-keel-240703--1 --zone=us-east1-b
# stop instance
gcloud compute instances stop project--decoded-keel-240703--1 --zone=us-east1-b

jupyter notebook password:
# Set this locally; do not commit plaintext notebook passwords.
