import os
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
import time

WEBSITE_URL = os.environ.get('WEBSITE_URL')
CHUNK_ID = os.environ.get('CHUNK_ID', '0')

def handle_cookies(driver):
    """Multiple methods se cookies handle karein"""
    time.sleep(2)
    
    # Method 1: Common cookie button selectors
    cookie_selectors = [
        "//button[contains(translate(normalize-space(.), 'ACCEPT', 'accept'), 'accept')]",
        "//button[contains(translate(normalize-space(.), 'ALLOW', 'allow'), 'allow')]",
        "//button[contains(translate(normalize-space(.), 'AGREE', 'agree'), 'agree')]",
        "//button[contains(translate(normalize-space(.), 'ALLOW ALL', 'allow all'), 'allow all')]",
        "//button[contains(translate(normalize-space(.), 'ACCEPT ALL', 'accept all'), 'accept all')]",
        "//button[contains(translate(normalize-space(.), 'GOT IT', 'got it'), 'got it')]",
        "//button[contains(translate(normalize-space(.), 'OK', 'ok'), 'ok')]",
        "//button[contains(translate(normalize-space(.), 'COOKIES', 'cookies'), 'cookies')]",
        "//a[contains(translate(normalize-space(.), 'ACCEPT', 'accept'), 'accept')]",
        "//div[@role='button' and contains(translate(normalize-space(.), 'ACCEPT', 'accept'), 'accept')]",
        "//div[@role='button' and contains(translate(normalize-space(.), 'ALLOW', 'allow'), 'allow')]",
        "//div[@aria-label='Allow essential and optional cookies']",
        "//button[@aria-label='Allow essential and optional cookies']",
        "//button[@aria-label='Allow all cookies']",
        "//button[contains(text(), 'Allow')]",
        "//button[contains(text(), 'Accept')]"
    ]
    
    for selector in cookie_selectors:
        try:
            cookie_btn = WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((By.XPATH, selector))
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", cookie_btn)
            time.sleep(0.5)
            driver.execute_script("arguments[0].click();", cookie_btn)
            print(f"Cookie accepted using selector: {selector[:50]}")
            time.sleep(2)
            return True
        except:
            continue
    
    # Method 2: JavaScript se popup close karein
    try:
        driver.execute_script("""
            var closeButtons = document.querySelectorAll('[aria-label*="Close"], [aria-label*="close"], .close, [class*="close"]');
            closeButtons.forEach(function(btn) {
                if (btn.offsetParent !== null) {
                    btn.click();
                }
            });
        """)
        time.sleep(1)
        print("Tried closing popups via JavaScript")
    except:
        pass
    
    # Method 3: Esc key press karein
    try:
        from selenium.webdriver.common.keys import Keys
        body = driver.find_element(By.TAG_NAME, "body")
        body.send_keys(Keys.ESCAPE)
        time.sleep(1)
        print("Pressed ESC key")
    except:
        pass
    
    # Method 4: Agar phir bhi popup hai to page reload karein
    try:
        driver.refresh()
        time.sleep(3)
        print("Page reloaded")
    except:
        pass
    
    return False

def process_number(driver, number):
    try:
        driver.get(WEBSITE_URL)
        time.sleep(4)
        
        # Cookies handle karein
        handle_cookies(driver)
        
        # Find input field (phone/email)
        input_selectors = [
            'input[type="text"]',
            'input[type="email"]',
            'input[type="tel"]',
            'input[placeholder*="phone" i]',
            'input[placeholder*="email" i]',
            'input[placeholder*="number" i]',
            'input[name*="email" i]',
            'input[name*="phone" i]',
            'input[id*="email" i]',
            'input[id*="phone" i]',
            'input[aria-label*="phone" i]',
            'input[aria-label*="email" i]'
        ]
        
        input_elem = None
        for selector in input_selectors:
            try:
                input_elem = WebDriverWait(driver, 3).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
                if input_elem.is_displayed():
                    break
            except:
                continue
        
        if not input_elem:
            raise Exception("Input field not found")
        
        # Click and type number
        driver.execute_script("arguments[0].scrollIntoView(true);", input_elem)
        time.sleep(0.5)
        input_elem.click()
        time.sleep(1)
        input_elem.clear()
        time.sleep(0.5)
        input_elem.send_keys(number)
        time.sleep(1)
        
        # Click Next/Search button
        next_selectors = [
            "//button[contains(translate(normalize-space(.), 'NEXT', 'next'), 'next')]",
            "//button[contains(translate(normalize-space(.), 'SEARCH', 'search'), 'search')]",
            "//button[contains(translate(normalize-space(.), 'FIND', 'find'), 'find')]",
            "//button[contains(translate(normalize-space(.), 'CONTINUE', 'continue'), 'continue')]",
            "//button[contains(translate(normalize-space(.), 'SUBMIT', 'submit'), 'submit')]",
            "//input[@type='submit']",
            "//button[@type='submit']",
            "//*[@role='button' and contains(translate(normalize-space(.), 'NEXT', 'next'), 'next')]",
            "//*[@role='button' and contains(translate(normalize-space(.), 'SEARCH', 'search'), 'search')]"
        ]
        
        next_btn = None
        for selector in next_selectors:
            try:
                next_btn = WebDriverWait(driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                if next_btn.is_displayed():
                    break
            except:
                continue
        
        if not next_btn:
            raise Exception("Next button not found")
        
        driver.execute_script("arguments[0].scrollIntoView(true);", next_btn)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", next_btn)
        
        time.sleep(5)
        
        # Check result based on page content
        page_source = driver.page_source.lower()
        
        # NO conditions (account does not exist)
        if ("let's get you logged in" in page_source or 
            "what type of account" in page_source or 
            "couldn't find your account" in page_source or 
            "account not found" in page_source or
            "no search results" in page_source or
            "no results found" in page_source):
            return "NO"
        
        # YES conditions (account exists)
        elif ("welcome" in page_source or 
              "log in with password" in page_source or 
              "log in with face" in page_source or 
              "enter your password" in page_source or 
              "we'll send a code" in page_source or
              "send a code" in page_source or
              "choose how you want" in page_source):
            return "YES"
        
        # If none of the above, mark as UNKNOWN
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
    options.add_argument('--disable-notifications')
    options.add_argument('--disable-popup-blocking')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # Selenium 4.6+ automatically manages the driver
    driver = webdriver.Chrome(options=options)
    
    results = []
    total = len(df)
    
    try:
        for idx, row in df.iterrows():
            number = str(row['Number']).strip()
            print(f"Processing {idx+1}/{total}: {number}")
            
            result = process_number(driver, number)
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
