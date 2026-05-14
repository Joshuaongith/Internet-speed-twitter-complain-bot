import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

# Fetch the non-sensitive data from the environment
PROVIDER_HANDLE = os.getenv("PROVIDER_HANDLE", "@MTNNG")
PROMISED_DOWN = os.getenv("PROMISED_DOWN", "50")
PROMISED_UP = os.getenv("PROMISED_UP", "10")

class InternetSpeedTwitterBot:
    def __init__(self):
        # Setup Chrome Profile
        chrome_options = webdriver.ChromeOptions()
        chrome_options.add_experimental_option("detach", True)

        user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
        chrome_options.add_argument(f"--user-data-dir={user_data_dir}")

        self.driver = webdriver.Chrome(options=chrome_options)
        self.down = 0
        self.up = 0

    def get_internet_speed(self):
        self.driver.get("https://www.speedtest.net/")

        # 1. Start the test
        speed_test = WebDriverWait(self.driver, 30).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "div.start-button a"))
        )
        speed_test.click()

        # 2. Wait for the URL to change to the results page
        print("Test running... waiting for completion.")
        WebDriverWait(self.driver, 120).until(
            EC.url_contains("/result/")
        )
        print("Test Complete!")

        # 3. Extract the locked-in data
        self.down = self.driver.find_element(By.CSS_SELECTOR, ".download-speed").text
        self.up = self.driver.find_element(By.CSS_SELECTOR, ".upload-speed").text

        print(f"Download: {self.down}")
        print(f"Upload: {self.up}")

    def tweet_at_provider(self):
        """
        IMPORTANT SETUP INSTRUCTIONS:
        1. Comment out the bot.tweet_at_provider() call at the bottom of the script.
        2. Run the script once. It will open a browser.
        3. Manually go to twitter.com, log in, and check "Remember Me".
        4. Close the browser. Your session is now permanently saved in the 'chrome_profile' folder.
        5. Uncomment the bot call. You never have to log in manually again!

        MAINTENANCE NOTE:
        Web automation is fragile. Social media sites frequently update their UI structure.
        If you encounter TimeoutExceptions, or the bot fails to find the text box/post button,
        the CSS/XPath selectors below have likely changed. Use your browser's 'Inspect' tool
        to find the new element tags and update the code accordingly.
        """

        print("Navigating to X / Twitter...")
        self.driver.get("https://x.com/home")

        print("Waiting for the inline text box to load...")
        try:
            # Target the inline "What's happening?" box directly on the home page
            tweet_input = WebDriverWait(self.driver, 15).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "div[data-testid='tweetTextarea_0']"))
            )
        except TimeoutException:
            print("CRITICAL ERROR: Could not find the Tweet box.")
            print("Did you run the manual login step? Check the setup instructions!")
            self.driver.quit()
            return

        print("Drafting the complaint...")
        complaint_msg = (f"My internet speed is {self.down} down / {self.up} up "
                         f"when I pay for {PROMISED_DOWN} down / {PROMISED_UP} up. "
                         f"Please look into this {PROVIDER_HANDLE}!")

        # Explicitly send keys to the targeted text box
        tweet_input.send_keys(complaint_msg)
        time.sleep(1)  # Pause to let the React frontend register the text

        # Click the 'Post' submit button directly under the text box
        post_submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[data-testid='tweetButtonInline']")
        post_submit_button.click()

        print("Checking for successful post confirmation...")
        try:
            # Wait for the "Your post was sent" toast notification banner
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='toast']"))
            )
            print("✅ SUCCESS: Tweet was successfully posted!")
        except TimeoutException:
            print("⚠️ WARNING: Could not verify if the tweet was posted.")

        time.sleep(3)
        self.driver.quit()


# Execution
bot = InternetSpeedTwitterBot()
bot.get_internet_speed()
bot.tweet_at_provider()