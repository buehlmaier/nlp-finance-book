# This script shows how to navigate and download a website
# (i.e. Google in the code below) that potentially includes a lot of
# JavaScript. We use Selenium WebDriver for web browser
# automation. This code is only intended for academic purposes.
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import os

driver = \
    webdriver.Chrome(
        service=Service(ChromeDriverManager().install()))

# Go to the Google website.
driver.get('https://www.google.com') 

# Enter a search string. In case the following command does not work,
# you need to check the XPath of the Google search box and update it
# in the code below. Google might sometimes change its website
# slightly, which can result in a different XPath that needs to be
# updated in your code.
e = \
    driver.find_element(
        By.XPATH,
        '/html/body/div[2]/div[4]/form/div[1]/div[1]/div[1]/div[1]/div[3]/textarea')
e.send_keys('NLP trends')       # Enter search string into Google.
e.send_keys(Keys.ENTER)         # Hit the "Enter" key (in browser).

# Go back to Google homepage by clicking on "Google" logo. Note that
# you need to make the browser window wide enough for the logo to
# appear in the browser before running this command. When looking for
# the XPath, make sure to use the XPath of the `<a ...>` tag for the
# link.
driver.find_element(
    By.XPATH,
    '/html/body/span[1]/div/div/div/form/div[1]/div[1]/div[1]/div/a').\
    click()

# Download the HTML of the webpage for further analysis. Keep in mind
# that this only downloads the HTML of the website, not any CSS or
# JavaScript. After you have downloaded the HTML, you can extract data
# from it, e.g. using Beautiful Soup (shown elsewhere in this book).
with open('data-google-page.html', 'w', encoding='utf-8') as f:
    f.write(driver.page_source)
    
