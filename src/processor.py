import os
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time

WEBSITE_URL = os.environ.get('WEBSITE_URL')
CHUNK_ID = os.environ.get('CHUNK_ID', '0')

def process_number(driver, number, idx):
    try:
        print(f"\n--- Processing {number} ---")
        driver.get(WEBSITE_URL)
        
        # Cloudflare ya initial load ke liye wait karein
        time.sleep(6)
        
        # T-Mobile specific aur general input selectors
        input_selectors = [
            '#username', '#email', '#phone', '#loginID',
            'input[name="username"]', 'input[name="email"]', 'input[name="phone"]',
            'input[placeholder*="Username" i]', 'input[placeholder*="Account" i]',
            'input[placeholder*="Phone" i]', 'input[placeholder*="Email" i]',
            'input[type="text"]', 'input[type="email"]', 'input[type="tel"]'
        ]
        
        input_elem = None
        for selector in input_selectors:
            try:
                input_elem = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
                if input_elem.is_displayed():
                    print(f"Found input field with selector: {selector}")
                    break
            except:
                continue
        
        if not input_elem:
            print("Input field not found. Saving screenshot for debugging.")
            driver.save_screenshot(f'screenshot_{CHUNK_ID}_{idx}_no_input.png')
            return "ERROR"
        
        # Human ki tarah type karein (ek ek character)
        driver.execute_script("arguments[0].scrollIntoView(true);", input_elem)
        time.sleep(1)
        input_elem.click()
        time.sleep(0.5)
        input_elem.clear()
        time.sleep(0.5)
        
        for char in str(number):
            input_elem.send_keys(char)
            time.sleep(0.1)  # Realistic typing delay
        time.sleep(1)
        
        # Next/Continue button selectors
        next_selectors = [
            '//button[contains(text(), "Next")]',
            '//button[contains(text(), "Continue")]',
            '//button[contains(text(), "Sign In")]',
            '//input[@type="submit" and contains(@value, "Next")]',
            '//input[@type="submit" and contains(@value, "Continue")]',
            'button[type="submit"]'
        ]
        
        next_btn = None
        for selector in next_selectors:
            try:
                next_btn = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                if next_btn.is_displayed():
                    print(f"Found next button with selector: {selector}")
                    break
            except:
                continue
        
        if not next_btn:
            print("Next button not found. Saving screenshot.")
            driver.save_screenshot(f'screenshot_{CHUNK_ID}_{idx}_no_next.png')
            return "ERROR"
        
        driver.execute_script("arguments[0].scrollIntoView(true);", next_btn)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", next_btn)
        
        # T-Mobile response ke liye wait karein
        time.sleep(6)
        
        # Screenshot after clicking next (Debugging ke liye)
        driver.save_screenshot(f'screenshot_{CHUNK_ID}_{idx}_after_next.png')
        
        page_source = driver.page_source.lower()
        current_url = driver.current_url.lower()
        
        # NO conditions (Account does not exist)
        if ("couldn't find" in page_source or 
            "account not found" in page_source or 
            "invalid username" in page_source or 
            "we couldn't find an account" in page_source or
            "no search results" in page_source):
            return "NO"
        
        # YES conditions (Account exists)
        elif ("welcome" in page_source or 
              "enter your password" in page_source or 
              "verify your identity" in page_source or
              "we've sent a code" in page_source or
              "success" in current_url):
            return "YES"
        
        else:
            return "UNKNOWN"
            
    except Exception as e:
        error_msg = str(e)
        print(f"Error processing {number}: {error_msg}")
        try:
            driver.save_screenshot(f'screenshot_{CHUNK_ID}_{idx}_error.png')
        except:
            pass
        return "ERROR"

def main():
    chunk_file = f'./chunks/chunk_{CHUNK_ID}.xlsx'
    df = pd.read_excel(chunk_file, dtype=str)
    
    options = Options()
    options.add_argument('--headless=new')  # New headless mode is less detectable
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-notifications')
    options.add_argument('--disable-popup-blocking')
    options.add_argument('--disable-infobars')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # Automation flags hide karein
    options.add_experimental_option('excludeSwitches', ['enable-automation', 'enable-logging'])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(options=options)
    
    # Webdriver property ko JavaScript se hide karein (Cloudflare bypass)
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        '''
    })
    
    results = []
    total = len(df)
    
    try:
        for idx, row in df.iterrows():
            number = str(row['Number']).strip()
            print(f"Processing {idx+1}/{total}: {number}")
            
            result = process_number(driver, number, idx)
            results.append({'Number': number, 'Result': result})
            
            if (idx + 1) % 5 == 0:
                print(f"Progress: {idx+1}/{total} completed")
    finally:
        driver.quit()
    
    result_df = pd.DataFrame(results)
    result_df.to_excel(f'result_{CHUNK_ID}.xlsx', index=False)
    print(f"Chunk {CHUNK_ID} completed: {len(results)} numbers processed")

if __name__ == '__main__':
    main()
