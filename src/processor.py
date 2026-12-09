import os
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import random

WEBSITE_URL = os.environ.get('WEBSITE_URL')
CHUNK_ID = os.environ.get('CHUNK_ID', '0')

def process_number(driver, number, idx):
    try:
        driver.get(WEBSITE_URL)
        # Random wait taake bot detect na ho (4 se 7 seconds)
        time.sleep(random.uniform(4, 7)) 
        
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
                input_elem = WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                if input_elem.is_displayed():
                    break
            except:
                continue
                
        if not input_elem:
            driver.save_screenshot(f'error_no_input_{CHUNK_ID}_{idx}.png')
            return "ERROR_NO_INPUT"
            
        driver.execute_script("arguments[0].scrollIntoView(true);", input_elem)
        time.sleep(random.uniform(0.5, 1.5))
        input_elem.click()
        time.sleep(0.5)
        input_elem.clear()
        time.sleep(0.5)
        
        # Human ki tarah ek ek character type karein
        for char in str(number):
            input_elem.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))
            
        time.sleep(random.uniform(1, 2))
        
        next_selectors = [
            '//button[contains(text(), "Next")]', '//button[contains(text(), "Continue")]',
            '//button[contains(text(), "Sign In")]', '//input[@type="submit"]', 'button[type="submit"]'
        ]
        
        next_btn = None
        for selector in next_selectors:
            try:
                next_btn = WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.XPATH, selector)))
                if next_btn.is_displayed():
                    break
            except:
                continue
                
        if not next_btn:
            driver.save_screenshot(f'error_no_next_{CHUNK_ID}_{idx}.png')
            return "ERROR_NO_NEXT"
            
        driver.execute_script("arguments[0].scrollIntoView(true);", next_btn)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", next_btn)
        
        # Response ka wait
        time.sleep(random.uniform(5, 8))
        
        # Debugging screenshot after next click
        driver.save_screenshot(f'debug_after_next_{CHUNK_ID}_{idx}.png')
        
        page_source = driver.page_source.lower()
        
        # NO conditions
        if ("couldn't find" in page_source or "account not found" in page_source or "invalid username" in page_source or "let's get you logged in" in page_source or "what type of account" in page_source):
            return "NO"
        # YES conditions
        elif ("welcome" in page_source or "enter your password" in page_source or "verify your identity" in page_source or "log in with" in page_source or "we'll send a code" in page_source):
            return "YES"
        else:
            return "UNKNOWN"
            
    except Exception as e:
        error_msg = str(e)
        print(f"Exception for {number}: {error_msg}")
        try:
            driver.save_screenshot(f'error_exception_{CHUNK_ID}_{idx}.png')
        except:
            pass
        return "ERROR"

def main():
    chunk_file = f'./chunks/chunk_{CHUNK_ID}.xlsx'
    df = pd.read_excel(chunk_file, dtype=str)
    
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    options.add_experimental_option('excludeSwitches', ['enable-automation', 'enable-logging'])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(options=options)
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': 'Object.defineProperty(navigator, "webdriver", {get: () => undefined});'
    })
    
    results = []
    total = len(df)
    result_file = f'result_{CHUNK_ID}.xlsx'
    
    try:
        for idx, row in df.iterrows():
            number = str(row['Number']).strip()
            print(f"Processing {idx+1}/{total}: {number}")
            result = process_number(driver, number, idx)
            results.append({'Number': number, 'Result': result})
            
            # Auto-save har 10 numbers ke baad (Crash hone par data bachane ke liye)
            if (idx + 1) % 10 == 0 or (idx + 1) == total:
                temp_df = pd.DataFrame(results)
                temp_df.to_excel(result_file, index=False)
                print(f"💾 Auto-saved: {idx+1}/{total}")
                
    finally:
        driver.quit()
        final_df = pd.DataFrame(results)
        final_df.to_excel(result_file, index=False)
        print(f"✅ Chunk {CHUNK_ID} completed.")

if __name__ == '__main__':
    main()
