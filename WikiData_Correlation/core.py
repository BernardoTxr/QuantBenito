import requests
import json
import csv
import numpy as np

# Function to extract the last part of the URL
def extract_id(url):
    return url.split('/')[-1]

def get_wikidata_article(itemId):
    url = f"https://www.wikidata.org/w/rest.php/wikibase/v0/entities/items/{itemId}/statements"
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJhdWQiOiJkM2Q5N2VhNmQ5MzQzOGYyMGY2NDhjMjMzOTg3M2I1MSIsImp0aSI6IjIzMGFhYTE3Y2FmYzNhNzEwZmMzZmE3ZWI4MTlhNWU2Nzk3NDM1MGI2YWI3YmE5YzIyYWFhYTRmNTY2MmNlY2E0YmY1MjMzZWIwYjk5NmNkIiwiaWF0IjoxNzI2Njg0NTMwLjE5NDcyNSwibmJmIjoxNzI2Njg0NTMwLjE5NDczMSwiZXhwIjozMzI4MzU5MzMzMC4xODk5OCwic3ViIjoiNzY1MjgyNjIiLCJpc3MiOiJodHRwczovL21ldGEud2lraW1lZGlhLm9yZyIsInJhdGVsaW1pdCI6eyJyZXF1ZXN0c19wZXJfdW5pdCI6NTAwMCwidW5pdCI6IkhPVVIifSwic2NvcGVzIjpbImJhc2ljIiwiaGlnaHZvbHVtZSJdfQ.WMXe2Yj_55GYmaJQCpB8b_f6VeQ45L81o87oneilIb95PTMoNidUZwTMtqMy6Jhz8Llww3W9SZnl2_Xn4jHLYAobQ6cBMDU4f0zVN1YEynvq-C4wG3bJh4uq22MiRW6NWHSK9uG_auvo5xDx2GcSY697kv7v8PUvBMrhiQiVDJvnL6rH036BKFBWVkSPI7ZMl-RvounFTlRsI_GSJPnWBGdWxnGOtPN2MLwdH0k0jIg22yRRe-2W2o5lzOr5Wn-iYYnHsxOvv1bgonc1Gx2jANs22Tsk53Akpk0Sani8blReOngCRCMWMmTYLWo0rlAPoMb3mtecbxRMWVby9J0B4ZECQJWFMLc7VTQitHWtZPU-BAO0WbKMipZRyEUSzlEBXiEvSfWPLidTwo_25X5UwrR743MK21rueBFYgAVnu61O7nV8T7DYsCjxltsRhaXQ_rZMJH5u1IwBuIbw9XjMXkeD1kRu86EDFUuVWkoAWfJLZmnxfGO4SCsi3TMlJwqaDtL2EhE5D_Z2p0cWmx9waY0rkHpzScEChJriHRgsQc-0XlKXPsP8AfD1bOKxYwzqYKn7tkAMQEIpnnPDYQYkt2TdhEGO2hCsvVtXqEJHbYau8YPGq5nz8E5Gcb3K9SKgsnfPF9VWdPJWv9z8WzMH5Yc7qIKzWhjXjk8_0NHuzPk"
    }
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    else:
        return response.text

### build_properties_dict(item_keylist of parameters, wikidata query)
#      
#       parameters is a tuple of three items:
#         param[0] is the parameter key
#         param[1] is a list of secondary parameters that use the parameter key as request input (optional)
#       
###

def build_correlation_dict(item_key, params: list[tuple[str, list]], data):
    correlation: dict = {}
    correlation[item_key] = {}
    
    for param in params:
        if param[0] in data:
            if param[0] not in correlation[item_key]:
                correlation[item_key][param[0]] = []
            
            for d in data[param[0]]:
                correlation[item_key][param[0]].append(d["value"]["content"])

            if param[1] is not None:
                for d in correlation[item_key][param[0]]:
                    tuple_list = []
                    for p in param[1]:
                        tuple_list.append((p, []))
                    sec_data = get_wikidata_article(d)
                    # Recursively get the correlation dict
                    nested_correlation = build_correlation_dict(item_key, tuple_list, sec_data)
                    
                    # Merge inner dictionaries
                    for key in nested_correlation[item_key]:
                        if key in correlation[item_key]:
                            correlation[item_key][key].extend(nested_correlation[item_key][key])
                        else:
                            correlation[item_key][key] = nested_correlation[item_key][key]
                       
    return correlation

def build_correlation_array(correlation_dict):
    relations:dict = {}
    key_list:list = []
    key_list = list(correlation_dict.keys())
    n = len(key_list)

    array = []

    for key, sub_dict in correlation_dict.items():
        for sub_key, relation_list in sub_dict.items():
            if sub_key not in relations:
                relations[sub_key] = {}
            for relation in relation_list:
                if relation not in relations[sub_key]:
                    relations[sub_key][relation] = []
                relations[sub_key][relation].append(key)


    for _, sub_dict in relations.items():
        arr = np.identity(n)
        for sub_key, corr_list in sub_dict.items():
            for i, item in enumerate(corr_list):
                for j, jtem in enumerate(corr_list):
                    arr[key_list.index(item)][key_list.index(jtem)] = 1
        array.append(arr)          
    return array

def ticker_selector(id_list:list):
    ticker_dict:dict = {}
    
    for i, id in enumerate(id_list):
        data = get_wikidata_article(id)
        if "P414" in data: 
            for stock_exchange in data["P414"]:
                if "qualifiers" in stock_exchange: 
                    for ticker in stock_exchange["qualifiers"]:
                        if ticker["property"]["id"] == "P249":
                            ticker_dict[ticker["value"]["content"]] = id
        print(f"Item {i + 1} ticker added")
    return ticker_dict
