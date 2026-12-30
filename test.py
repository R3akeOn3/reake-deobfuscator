import requests

response = requests.get("https://meta.fabricmc.net/v2/versions/yarn/1.21.1")
builds = response.json()
print(builds[0]["version"])