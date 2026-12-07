import os
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

WEBSITE_URL = os.environ.get('WEBSITE_URL')
CHUNK_ID = os.environ.get('CHUNK_ID', '0')

def process_number(driver, number):
    try:
        driver.get(WEBSITE_URL)
        time.sleep(3)
        
        # Close cookie popups if any
        try:
            cookie_btn = WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(translate(normalize-space(.), 'ACCEPT', 'accept'), 'accept')]"))
            )
            cookie_btn.click()
            time.sleep(2)
        except:
            pass
        
        # Find input field
        input_locator = (By.CSS_SELECTOR, 'input[type="text"], input[type="email"], input[type="tel"], input[placeholder*="phone" i], input[placeholder*="email" i], input[name*="email" i], input[name*="phone" i]')
        input_elem = WebDriverWait(driver, 8).until(EC.element_to_be_clickable(input_locator))
        
        input_elem.click()
        time.sleep(1)
        input_elem.clear()
        time.sleep(1)
        input_elem.send_keys(number)
        time.sleep(1)
        
        # Click Next button
        next_locator = (By.XPATH, "//button[contains(translate(normalize-space(.), 'NEXT', 'next'), 'next')] | //input[@type='submit' and contains(translate(@value, 'NEXT', 'next'), 'next')] | //*[@role='button' and contains(translate(normalize-space(.), 'NEXT', 'next'), 'next')]")
        next_btn = WebDriverWait(driver, 8).until(EC.element_to_be_clickable(next_locator))
        next_btn.click()
        
        time.sleep(3)
        
        # Check result (YAHAN APNI WEBSITE KE MUTABIQ TEXT CHANGE KAREIN)
        page_source = driver.page_source.lower()
        if "not found" in page_source or "invalid" in page_source or "does not exist" in page_source:
            return "NO"
        elif "welcome" in page_source or "success" in page_source or "logged in" in page_source:
            return "YES"
        else:
            return "UNKNOWN"
            
    except Exception as e:
        print(f"Error processing {number}: {str(e)}")
        return "ERROR"

def main():
    chunk_file = f'./chunks/chunk_{CHUNK_ID}.xlsx'
    df = pd.read_excel(chunk_file, dtype=str)
    
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    results = []
    total = len(df)
    
    try:
        for idx, row in df.iterrows():
            number = str(row['Number']).strip()
            print(f"Processing {idx+1}/{total}: {number}")
            
            result = process_number(driver, number)
            results.append({'Number': number, 'Result': result})
            
            if (idx + 1) % 10 == 0:
                print(f"Progress: {idx+1}/{total} completed")
    finally:
        driver.quit()
    
    result_df = pd.DataFrame(results)
    result_df.to_excel(f'result_{CHUNK_ID}.xlsx', index=False)
    print(f"Chunk {CHUNK_ID} completed: {len(results)} numbers processed")

if __name__ == '__main__':
    main()
