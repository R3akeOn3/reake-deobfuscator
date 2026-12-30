

def detect_version(file):
   version = file.get("depends").get("minecraft")
   print(version)
   return version.lstrip("~^>=")  