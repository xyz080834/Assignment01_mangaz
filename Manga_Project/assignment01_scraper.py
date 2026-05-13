import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException





# --- 函式 1：負責環境設定 ---
def init_driver():
    options = Options()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
    options.add_argument(f'user-agent={ua}')
    options.add_argument('--disable-blink-features=AutomationControlled')
    
    driver = webdriver.Chrome(options=options)
    return driver





# --- 函式 2：負責建立資料夾 ---
def create_folder(folder_name):
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"資料夾 '{folder_name}' 已建立")
    return folder_name





# --- 函式 3：核心爬蟲邏輯 ---
def start_scraping(driver, url, save_path):
    try:
        driver.get(url)
        print("Page Title:", driver.title)

        button = driver.find_element(By.CSS_SELECTOR, 'button.open-viewer.book-begin.ga')
        button.click()
        
        all_windows = driver.window_handles
        driver.switch_to.window(all_windows[-1])
        
        read_now = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, 'すぐに読む'))
        )
        read_now.click()

        wait_element = WebDriverWait(driver, 10)
        total_image_count = 0

        while True:
            image_elements = driver.find_elements(By.CSS_SELECTOR, 'div.page_image img.image')
            for img_element in image_elements:
                if img_element.is_displayed():
                    file_name = f"manga_page_{total_image_count:03d}.png"
                    full_path = os.path.join(save_path, file_name)
                    
                    img_element.screenshot(full_path)
                    print(f"成功儲存: {full_path}")
                    total_image_count += 1

            # 翻頁
            try:
                next_page = wait_element.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, 'div.flip.flip-left'))
                )
                next_page.click()
                time.sleep(2)
            except TimeoutException:
                print("【系統提示】已達最後一頁，結束爬取。")
                break
    except Exception as e:
        print(f"執行中發生錯誤: {e}")





if __name__ == "__main__":
    TARGET_URL = "https://www.mangaz.com/book/detail/157901"
    SAVE_FOLDER = "downloaded_manga"
    
    create_folder(SAVE_FOLDER)    # 1. 建資料夾
    browser = init_driver()       # 2. 啟動瀏覽器
    
    try:
        start_scraping(browser, TARGET_URL, SAVE_FOLDER) # 3. 開始爬取
    finally:
        print("關閉瀏覽器...")
        browser.quit()