import pandas as pd 
import requests 

CMS = "https://data.cms.gov/data-api/v1/dataset/9552739e-3d05-4c1b-8eff-ecabf391e2e5/data"

def fetch_prescriber_data(limit=5000):
    print(f"Fetching {limit} records from CMS API...")

    params = {"size": limit, "offset": 0}
    response = requests.get(CMS, params=params)
    response.raise_for_status()

    data = response.json()
    df = pd.DataFrame(data)

    print(f"Fetched {len(df)} records with {len(df.columns)} columns")
    return df 

if __name__ == "__main__":
    df = fetch_prescriber_data()
   
    
    