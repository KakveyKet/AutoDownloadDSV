from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
import time

URL = "https://mydsv.com/new/frontpage"

USER = "tacexport5@traxapparel.com"
PASS = "1NewP@sword!"


def accept_cookies(page):
    for sel in ["button:has-text('OK')", "text=OK"]:
        try:
            btn = page.locator(sel).first
            if btn.is_visible(timeout=3000):
                btn.click(force=True)
                page.wait_for_timeout(600)
                print("✅ Cookies accepted")
                return True
        except Exception:
            pass
    return False


def close_welcome_popup(page, retries=8):
    """
    Close the 'Welcome to myDSV' popup.
    Tries: Cancel -> X icon -> ESC -> corner click.
    """
    for attempt in range(1, retries + 1):
        try:
            title = page.locator("text=Welcome to myDSV").first
            title.wait_for(state="visible", timeout=8000)

            # 1) Click Cancel (best)
            try:
                cancel_btn = page.locator("button:has-text('Cancel')").first
                if cancel_btn.is_visible(timeout=2000):
                    cancel_btn.click(force=True)
                    page.wait_for_timeout(800)
                    if page.locator("text=Welcome to myDSV").count() == 0:
                        print("✅ Popup closed (Cancel)")
                        return True
            except Exception:
                pass

            # 2) Click X icon (SVG button)
            try:
                popup = title.locator("xpath=ancestor::div[1]")
                popup2 = title.locator("xpath=ancestor::div[2]")

                for container in [popup, popup2]:
                    x_btn = container.locator("xpath=.//button[.//*[name()='svg']]").last
                    if x_btn.count() > 0 and x_btn.is_visible(timeout=2000):
                        x_btn.click(force=True)
                        page.wait_for_timeout(800)
                        if page.locator("text=Welcome to myDSV").count() == 0:
                            print("✅ Popup closed (X icon)")
                            return True
            except Exception:
                pass

            # 3) ESC
            try:
                page.keyboard.press("Escape")
                page.wait_for_timeout(800)
                if page.locator("text=Welcome to myDSV").count() == 0:
                    print("✅ Popup closed (ESC)")
                    return True
            except Exception:
                pass

            # 4) Corner click fallback
            try:
                open_btn = page.locator("button:has-text('Open')").first
                if open_btn.is_visible(timeout=2000):
                    popup_box = open_btn.locator("xpath=ancestor::div[3]").first.bounding_box()
                    if popup_box:
                        page.mouse.click(popup_box["x"] + popup_box["width"] - 12, popup_box["y"] + 12)
                        page.wait_for_timeout(800)
                        if page.locator("text=Welcome to myDSV").count() == 0:
                            print("✅ Popup closed (corner click)")
                            return True
            except Exception:
                pass

            print(f"⚠️ Popup still open, retry {attempt}/{retries}")
            page.wait_for_timeout(900)

        except PWTimeout:
            print("✅ Popup not shown / already closed")
            return True

    print("❌ Could not close popup after retries.")
    return False


def click_shipments(page):
    """
    Click the 'Shipments' item in the left sidebar.
    """
    try:
        # Ensure dashboard/sidebar is visible
        page.wait_for_selector("text=Dashboard", timeout=30000)

        shipments = page.get_by_text("Shipments", exact=True)
        shipments.wait_for(state="visible", timeout=15000)
        shipments.click(force=True)

        print("✅ Clicked Shipments")

        # Wait a bit for page transition
        try:
            page.wait_for_load_state("networkidle", timeout=20000)
        except PWTimeout:
            pass

        page.wait_for_timeout(1500)

    except Exception as e:
        print("❌ Failed to click Shipments:", e)

def search_shipment(page, shipment_id):
    """
    Type shipment ID into the Shipments search box and search.
    """
    try:
        # Wait for the search input on Shipments page
        search_input = page.locator(
            "input[placeholder*='Search for multiple shipments']"
        ).first

        search_input.wait_for(state="visible", timeout=20000)

        # Click and clear old text
        search_input.click()
        search_input.fill("")

        # Type shipment number
        page.keyboard.type(shipment_id, delay=60)

        # Press Enter to search
        page.keyboard.press("Enter")

        print(f"✅ Searched for shipment: {shipment_id}")

        # Wait for results to reload
        try:
            page.wait_for_load_state("networkidle", timeout=20000)
        except:
            pass

        page.wait_for_timeout(2000)

    except Exception as e:
        print("❌ Failed to search shipment:", e)


def main():
    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False, args=["--start-maximized"])

        context = browser.new_context(viewport=None)
        page = context.new_page()
        page.set_viewport_size({"width": 1920, "height": 1080})
        # (Optional) True fullscreen like pressing F11
        # page.keyboard.press("F11")

        # 1) Open site
        page.goto(URL, wait_until="domcontentloaded")
        page.wait_for_timeout(1000)

        # 2) Accept cookies
        accept_cookies(page)

        # 3) Click Login
        page.get_by_text("Login", exact=True).click()

        # 4) Wait for redirect (SSO)
        print("Waiting for SSO login page...")
        page.wait_for_selector("input", timeout=30000)

        # 5) Type email
        page.locator("input").first.click()
        page.keyboard.type(USER, delay=60)
        page.keyboard.press("Enter")

        # 6) Wait password input + type password
        page.wait_for_selector("input[type='password']", timeout=30000)
        page.locator("input[type='password']").first.click()
        page.keyboard.type(PASS, delay=60)
        page.keyboard.press("Enter")

        print("Login submitted, waiting to return to myDSV...")

        # 7) Wait until back to mydsv domain
        try:
            page.wait_for_url("**mydsv.com/**", timeout=60000)
        except PWTimeout:
            pass

        # Wait until sidebar/dashboard is visible
        try:
            page.wait_for_selector("text=Dashboard", timeout=60000)
        except PWTimeout:
            pass

        # Let dashboard finish loading
        try:
            page.wait_for_load_state("networkidle", timeout=30000)
        except PWTimeout:
            pass

        page.wait_for_timeout(1500)
        print("After login URL:", page.url)

        # 8) Close welcome popup (if any)
        close_welcome_popup(page, retries=10)

        # 9) Click Shipments
        click_shipments(page)

        # 10) Search for a shipment
        search_shipment(page, "SEDC1566598")

        page.wait_for_timeout(10000)

        # Close browser
        browser.close() 


if __name__ == "__main__":
    main()
