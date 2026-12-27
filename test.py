import requests

response = requests.get("https://meta.fabricmc.net/v2/versions/yarn/1.21.1")
builds = response.json()   # turns the text into Python lists and dicts
print(builds[0].version)