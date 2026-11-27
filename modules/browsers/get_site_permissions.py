import json
import os
import csv

# --- CONFIG: Path to Chrome Preferences file ---
PREFERENCES_FILE = os.path.expanduser("~/.config/google-chrome/Default/Preferences")

# --- Read Preferences JSON ---
with open(PREFERENCES_FILE, "r", encoding="utf-8") as f:
    prefs = json.load(f)

# --- Extract site names ---
permissions = prefs.get("profile", {}).get("content_settings", {}).get("exceptions", {})
site_names = set()

for sites in permissions.values():
    for site in sites.keys():
        site_names.add(site)

# --- Write site names to CSV ---
output_file = os.path.join('/home/mtx/repos/a-modules/modules/browsers', "chrome_site_permissions.csv")
with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["Site"])  # Header
    for site in sorted(site_names):
        writer.writerow([site])

print(f"Extracted {len(site_names)} sites to {output_file}")