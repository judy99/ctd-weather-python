from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import pandas as pd
# import csv
# import json

options = webdriver.ChromeOptions()
options.add_argument('--headless')  # Enable headless mode
driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))

results = []

cities = ["philadelphia", "miami", "san-francisco", "chicago"]
try:
    for city in cities:
        
        driver.get(f"https://www.timeanddate.com/weather/usa/{city}/climate")
                
        # find a current city name
        menu_element = driver.find_element(By.ID, "bct")
        links = menu_element.find_elements(By.CSS_SELECTOR, "a")
        current_city = links[3].text

        # find a section with nedeed data
        climate = driver.find_element(By.ID, "climateTable")
        climate_monthes = climate.find_elements(By.CSS_SELECTOR, "h3.mgt0")
        
        # find data by each month for current city
        for climate_month in climate_monthes:
            # create dictionary for each city month by month
            # {City: Chicago, Month: April, Max_Temp: 123, Min_Temp: 123, ....}
            dict = {}
            dict["City"] = current_city

            print(climate_month.get_attribute("textContent").strip())
            climate_month_title = climate_month.get_attribute("textContent").strip()
            
            if "All Year" in climate_month_title:
                month = "All Year"
            else:
                month = climate_month_title.split(" ")[0]
            
            print(" ***** month: ", month)
            dict["Month"] = month
            print("dict: ", dict)
            # TODO: get specific data
            
        # results.append(dict)
            
except Exception as e:
    print("couldn't get the web page")
    print(f"Exception: {type(e).__name__} {e}")
finally:
    driver.quit()