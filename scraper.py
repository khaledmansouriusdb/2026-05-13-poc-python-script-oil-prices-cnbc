from playwright.sync_api import sync_playwright

def scrape_price_and_chart():
    with sync_playwright() as p:
        # Keep headless=False for now to verify the banner clears correctly
        browser = p.chromium.launch(headless=False) 
        page = browser.new_page()
        
        url = "https://www.cnbc.com/quotes/@CL.1"
        print(f"Navigating to {url}...")
        
        try:
            # 1. Load the page
            page.goto(url, wait_until="domcontentloaded")
            
            # --- NEW: Handle OneTrust Cookie Banner ---
            print("Checking for OneTrust cookie popup...")
            try:
                # Target the exact ID you found
                cookie_button = page.locator("#onetrust-accept-btn-handler")
                
                # Wait up to 5000ms (5 seconds) for it to appear and click it
                cookie_button.click(timeout=5000)
                print("SUCCESS: Cookie banner accepted.")
                
                # Wait 1 second for the fade-out animation to remove the overlay from the DOM
                page.wait_for_timeout(1000)
            except Exception:
                # If 5 seconds pass and no banner appears, just move on
                print("No cookie banner appeared within 5 seconds. Proceeding...")
            # ------------------------------------------
            
            # 2. Extract the Price
            price_selector = ".QuoteStrip-lastPrice"
            page.wait_for_selector(price_selector, timeout=10000)
            price_text = page.locator(price_selector).inner_text()
            print(f"SUCCESS: Price extracted -> {price_text}")

            # 3. Click the "1 Year" Button
            print("Locating the '1Y' timeline button...")
            one_year_button = page.locator(".range-1year")
            one_year_button.click()

            # 4. Wait for the chart to render
            print("Waiting for the chart to update...")
            page.wait_for_timeout(2000) 

            # 5. Locate the Chart Container
            chart_container_selector = ".stx-holder.stx-panel-chart" 
            chart_element = page.locator(chart_container_selector).first

            # 6a. Take Screenshot and save to PC
            file_path = "wti_1y_chart.png"
            chart_element.screenshot(path=file_path)
            print(f"SUCCESS: Chart screenshot saved locally to {file_path}")

            # 6b. Take Screenshot as raw bytes
            image_bytes = chart_element.screenshot()
            print(f"SUCCESS: Chart captured as binary payload ({len(image_bytes)} bytes)")
            
            print("--------------------------------------------------")
            print("Job Complete.")
            print("--------------------------------------------------")

        except Exception as e:
            print(f"An error occurred: {e}")
            
        finally:
            browser.close()

if __name__ == "__main__":
    scrape_price_and_chart()