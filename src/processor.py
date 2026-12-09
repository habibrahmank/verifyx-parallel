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
        driver.get(WEBSITE_URL)
        time.sleep(5) # Cloudflare/Load wait
        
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
                input_elem = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                if input_elem.is_displayed():
                    break
            except:
                continue
        
        if not input_elem:
            return "ERROR"
        
        driver.execute_script("arguments[0].scrollIntoView(true);", input_elem)
        time.sleep(1)
        input_elem.click()
        time.sleep(0.5)
        input_elem.clear()
        time.sleep(0.5)
        
        for char in str(number):
            input_elem.send_keys(char)
            time.sleep(0.1)
        time.sleep(1)
        
        next_selectors = [
            '//button[contains(text(), "Next")]', '//button[contains(text(), "Continue")]',
            '//button[contains(text(), "Sign In")]', '//input[@type="submit"]', 'button[type="submit"]'
        ]
        
        next_btn = None
        for selector in next_selectors:
            try:
                next_btn = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, selector)))
                if next_btn.is_displayed():
                    break
            except:
                continue
        
        if not next_btn:
            return "ERROR"
        
        driver.execute_script("arguments[0].scrollIntoView(true);", next_btn)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", next_btn)
        time.sleep(5)
        
        page_source = driver.page_source.lower()
        
        if ("couldn't find" in page_source or "account not found" in page_source or "invalid username" in page_source):
            return "NO"
        elif ("welcome" in page_source or "enter your password" in page_source or "verify your identity" in page_source):
            return "YES"
        else:
            return "UNKNOWN"
            
    except Exception as e:
        return "ERROR"

def main():
    chunk_file = f'./chunks/chunk_{CHUNK_ID}.xlsx'
    df = pd.read_excel(chunk_file, dtype=str)
    
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-s')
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
            
            # 🔥 AUTO-SAVE FEATURE: Har 20 numbers ke baad file save karega
            # Taake agar crash ho, toh ab tak ka data lost na ho
            if (idx + 1) % 20 == 0 or (idx + 1) == total:
                temp_df = pd.DataFrame(results)
                temp_df.to_excel(result_file, index=False)
                print(f"💾 Auto-saved progress: {idx+1}/{total}")
                
    finally:
        driver.quit()
    
    # Final save (just to be sure)
    final_df = pd.DataFrame(results)
    final_df.to_excel(result_file, index=False)
    print(f"✅ Chunk {CHUNK_ID} completed: {len(results)} numbers processed")

if __name__ == '__main__':
    main()
