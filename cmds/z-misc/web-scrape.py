import os
import json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

def fetch_clinical_trial_headers(header_name, save_path='logs/clinical_trials_data.json'):
    base_url_conditions = "https://www.mayo.edu/research/clinical-trials/diseases-conditions"
    
    # Setup Chrome WebDriver
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/94.0.4606.61 Safari/537.36")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        # Fetch the page
        driver.get(base_url_conditions)
        
        # Wait for the page to load
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, 'h1')))
        
        # Parse the page source
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Find the specified header
        header = soup.find('h2', string=header_name)
        if header:
            ul = header.find_next('ul', class_='ct-proc-list')
            if ul:
                procedures_dict = {}
                li_items = ul.find_all('li')
                
                for item in li_items:
                    link = item.find('a')
                    if link:
                        procedure_name = link.get_text(strip=True)
                        procedure_link = link['href']
                        
                        # Fetch and store studies for this procedure
                        procedure_data = fetch_studies_for_procedure(driver, procedure_name, procedure_link)
                        procedures_dict[procedure_name] = procedure_data
                        
                # Ensure the directory exists
                os.makedirs(os.path.dirname(save_path), exist_ok=True)

                # Save the results to a JSON file
                with open(save_path, 'w') as json_file:
                    json.dump(procedures_dict, json_file, indent=4)

                print(f"Saved data to '{save_path}'")
                return procedures_dict
            else:
                print("No procedure list found.")
                return {}
        else:
            print(f"Header '{header_name}' not found.")
            return {}

    finally:
        driver.quit()

def fetch_studies_for_procedure(driver, procedure_name, link):
    if link.startswith('/'):
        link = f"https://www.mayo.edu{link}"

    try:
        driver.get(link)

        # Get the HTML content of the page
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, 'h1')))
        soup_linked = BeautifulSoup(driver.page_source, 'html.parser')
        
        studies_dict = {}

        # Get the number of studies
        display_text = soup_linked.find('p', class_='ct-display-text')
        if display_text:
            num_studies_text = display_text.get_text(strip=True)
            print(f"{num_studies_text}")

        # Find the studies list
        study_list = soup_linked.find_all('li', class_='ct-proc_detail-list')

        for study in study_list:
            study_link_tag = study.find('a')
            if study_link_tag:
                study_title = study_link_tag.get_text(strip=True)
                study_link = study_link_tag['href']
                
                # Fetch and store the study details
                study_data = fetch_study_details(driver, study_link)
                studies_dict[study_title] = study_data
        
        return studies_dict

    except Exception as e:
        print(f"An error occurred while fetching studies for {procedure_name}: {e}")
        return {}

def fetch_study_details(driver, link):
    if link.startswith('/'):
        link = f"https://www.mayo.edu{link}"

    try:
        driver.get(link)
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, 'h1')))
        soup_study = BeautifulSoup(driver.page_source, 'html.parser')
        
        study_data = {}

        # Extract "Location"
        location_tag = soup_study.find('span')
        location = location_tag.get_text(strip=True) if location_tag else "Unknown Location"
        study_data['Location'] = location

        # Extract "Summary"
        summary_paragraph = soup_study.find('p')
        summary = summary_paragraph.get_text(strip=True) if summary_paragraph else "No summary available."
        study_data['Summary'] = summary

        return study_data

    except Exception as e:
        print(f"An error occurred while fetching study details: {e}")
        return {}

# Example usage: specify the header name you want to search for
header_name = "Diseases and conditions"
fetch_clinical_trial_headers(header_name)
