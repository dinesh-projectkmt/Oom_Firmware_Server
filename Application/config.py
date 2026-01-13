import os

API_KEY = "6e821903-c6ac-489c-9cbc-2c47d7f3c7a4"  # Replace with your actual key

CSV_FILE = "/home/dinesh/Oom/Application/firmware_history.csv"
COLUMNS = ["serialNumber", "OEM", "Date", "Time", "Query"]

# CSV_FILE = os.path.join(    
#     r"C:\Users\DINESH\OneDrive\Desktop\Oom\Application",
#     "firmware_history.csv"
# )

oom_cardio = os.path.join("Oom-Patch","simple_oomcardio", "Startup", "main.c")
rel_cardio = os.path.join("Oom-Patch","simple_oomcardio", "Release")
oom_binary = os.path.join("Oom-Patch","simple_oomcardio", "Release", "simple_oomcardio_oad.bin")

oem_cardio = os.path.join("Oom-Patch","simple_oomCardio_oad_Application", "Application", "oad_persistent_app.c")
rel_oem = os.path.join("Oom-Patch","simple_oomCardio_oad_Application", "Release")
oem_binary = os.path.join("Oom-Patch","simple_oomCardio_oad_Application", "Release", "simple_oomCardio_oad_Application_oad.bin")

out_path = os.path.join("Application", "images")
out_path_oom = os.path.join("images", "simple_oomcardio_oad.bin")
out_path_oem = os.path.join("images", "simple_oomCardio_oad_Application_oad.bin")