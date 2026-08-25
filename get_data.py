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

# cities = ["philadelphia", "miami", "san-francisco", "chicago"]
cities = ["philadelphia", "miami"]

try:
    for city in cities:
        
        driver.get(f"https://www.timeanddate.com/weather/usa/{city}/climate")
                
        # find a current city name
        menu_element = driver.find_element(By.ID, "bct")
        links = menu_element.find_elements(By.CSS_SELECTOR, "a")
        current_city = links[3].text

        # find a section with nedeed data
        # climate = driver.find_element(By.ID, "climateTable")
        # climate_monthes = climate.find_elements(By.CSS_SELECTOR, "h3.mgt0")
        
        months = driver.find_elements(By.CSS_SELECTOR, "#climateTable .climate-month")
        
        # find data by each month for current city
        for month in months:
            title = month.find_element(By.CSS_SELECTOR, "h3").get_attribute("textContent").strip()
            # create dictionary for each city month by month
            # {City: Chicago, Month: April, Max_Temp: 123, Min_Temp: 123, ....}
            dict = {}
            dict["City"] = current_city

            # print(month.get_attribute("textContent").strip())
            month_name = month.get_attribute("textContent").strip()
            
            if "All Year" in month_name:
                continue
            else:
                time_period = month_name.split()[0]
            
            dict["Month"] = time_period
            
            paragraphs = month.find_elements(By.CSS_SELECTOR,".four.columns p")
            for p in paragraphs:
                label = p.find_element(By.TAG_NAME, "span")

                label_text = label.get_attribute("textContent").strip()
                full_text = p.get_attribute("textContent").strip()

                value = full_text.replace(label_text, "").strip()

                label_text = label_text.rstrip(":")

                dict[label_text] = value
            
            print("\n\ndict ====", dict)
            results.append(dict)
            
    # print("\n\n\n RESULTS:\n", results)
    
    df = pd.DataFrame(results)
    # save raw data as a CSV
    df.to_csv("row_weather_data.csv", sep=";", index=False)
    
    # check missing values
    print(df.isna().sum())

    # check duplicates
    print("Duplicates:", df.duplicated().sum())

    # remove duplicates if there are any
    if df.duplicated().sum() != 0:
        df = df.drop_duplicates().reset_index(drop=True)
    
    # clean the measurement columns
    temp_columns = ["High Temp", "Low Temp", "Mean Temp", "Dew Point"]
    for col in temp_columns:
        df[col] = (df[col].str.replace("°F", "", regex=False).str.strip().astype(float))
    
    df["Humidity"] = (df["Humidity"].str.replace("%", "", regex=False).str.strip().astype(float))
    df["Wind"] = (df["Wind"].str.replace("mph", "", regex=False).str.strip().astype(float))
    df["Pressure"] = (df["Pressure"].str.replace('"Hg', "", regex=False).str.strip().astype(float))
    df["Visibility"] = (df["Visibility"].str.replace("mi", "", regex=False).str.strip().astype(float))
    df["Precipitation"] = (df["Precipitation"].str.replace('"', "", regex=False).str.strip().astype(float))
    print("dataframe====\n", df)
    
    df.to_csv("cleaned_weather_data.csv", sep=";", index=False)
    
    # create a column with range temp
    df["Temp Range"] = df["High Temp"] - df["Low Temp"]

    # grouping
    city_summary = df.groupby("City")[[
        "Humidity",
        "Precipitation",
        "Dew Point",
        "Wind"
    ]].mean()
    print("\nMean wind, humidity, dew point, precipitation by cities:\n", city_summary)

    # filtering
    warm_months = df[df["Mean Temp"] > 70]
    print("\nWarm months:", warm_months)
            
except Exception as e:
    print("couldn't get the web page")
    print(f"Exception: {type(e).__name__} {e}")
finally:
    driver.quit()