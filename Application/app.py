from flask import Flask, request, jsonify, send_file, abort
import os
import shutil
import re
import json
import subprocess
import time
import pandas as pd
from datetime import datetime
from config import API_KEY, oom_cardio, rel_cardio, oem_cardio, rel_oem, out_path, oom_binary, oem_binary, out_path_oom, out_path_oem, CSV_FILE, COLUMNS

def append_to_csv(serialNumber, OEM, version,csv_file=CSV_FILE):
    """
    Appends a new row to CSV. Creates CSV with headers if it doesn't exist.
    """
    now = datetime.now()  # current local date and time
    Date = now.strftime("%Y-%m-%d")  # e.g., 2025-11-04
    Time = now.strftime("%H:%M:%S")  # e.g., 16:55:30                

    new_data = {
        "serialNumber": serialNumber,
        "OEM": OEM,
        "Date": Date,
        "Time": Time,
        "Query": 1,
        "Firmware Version" : version
    }

    # Create CSV with headers if it doesn't exist
    if not os.path.exists(csv_file):
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(csv_file, index=False)
        print(f" Created new CSV: {csv_file}")

    # Append new row
    df = pd.DataFrame([new_data])
    df.to_csv(csv_file, mode='a', header=False, index=False)
    print(f"✅ Appended row to {csv_file}")

def verify_api_key():
    api_key = request.headers.get('x-api-key')
    if api_key != API_KEY:
        abort(401, description="Unauthorized: Invalid API Key")     

def remove_old_firmware():
    if(os.path.exists(out_path_oom)):
        os.remove(out_path_oom)

    if(os.path.exists(out_path_oem)):
        os.remove(out_path_oem)

def update_product_path(data): 
    oom_version = int(data["serial_number"][2])
    oom_day = int(data["serial_number"][3:5])
    oom_month = int(data["serial_number"][5:7])
    oom_year = int(data["serial_number"][7:9])
    oom_serial = int(data["serial_number"][9:14])

    path = ""
    match oom_version: 
        case 1:            
            if (oom_month == 11 and oom_year == 23):
                # print("Oom Lead 2")
                path = "Lead_2"
                version = "1.8.1.0"
            else:
                # print("Oom Lead 2N")
                path = "Lead_2N"            
                version = "1.8.1.0"
        case 2:
            # print("Oom Lead 7")
            path = "Lead_7"
            version = "6.4.3.2"
        case 3:
            if(oom_month == 11 and oom_year == 25):
                # print("Oom Lead 12")     
                path = "Lead_12"
            else:
                # print("Oom Lead 12N")     
                path = "Lead_12N"
        case _:
            raise ValueError(f"Unsupported OOM version: {oom_version}")
    return os.path.join(path,version), version

def update_oom_lines_auto(
    lines,
    oom_version,
    oom_date,
    oom_month,
    oom_year,
    oom_serial
):
    values = {
        "oom_version": oom_version,
        "oom_date":    oom_date,
        "oom_month":  oom_month,
        "oom_year":   oom_year,
        "oom_serial": oom_serial,
    }

    pattern = re.compile(
        r'^(const\s+)?(uint\d+_t)\s+'
        r'(oom_\w+)\s*=\s*.*;'
    )

    updated_lines = []

    for line in lines:
        stripped = line.strip()
        match = pattern.match(stripped)

        if match:
            const_part = match.group(1) or ""   # keeps const if present
            ctype = match.group(2)
            name = match.group(3)

            if name in values:
                updated_lines.append(
                    f"{const_part}{ctype} {name} = {values[name]};\n"
                )
                continue

        updated_lines.append(line)

    return updated_lines

def update_serial_number(data, device_type, product_path, release_path, output_path):
    oom_version = int(data["serial_number"][2])
    oom_date = int(data["serial_number"][3:5])
    oom_month = int(data["serial_number"][5:7])
    oom_year = int(data["serial_number"][7:9])
    oom_serial = int(data["serial_number"][9:14])

    if(os.path.exists(product_path)):
        with open(product_path, "r") as file:
            original_lines  = file.readlines()

        updated_lines = update_oom_lines_auto(
            original_lines,
            oom_version,
            oom_date,
            oom_month,
            oom_year,
            oom_serial
        )

        with open(product_path, "w") as file:
            file.writelines(updated_lines)

        with open(product_path, "r") as f:
            verify_lines = f.readlines()

        if verify_lines == updated_lines:
            print("✅ Verified: file written successfully")
        else:
            print("❌ Write verification failed")            

def build_binary_file(get_gcc_path):
    # GMAKE = r'C:/ti/ccs1281/ccs/utils/bin/gmake'
    # GMAKE = "home/dinesh/ti/ccs1281/ccs/utils/bin/gmake"
    GMAKE = os.path.join("/home", "dinesh", "ti", "ccs1281", "ccs", "utils", "bin", "gmake")

    # Clean
    result = subprocess.run(
        [GMAKE, '-k', '-j', '6', 'clean', '-O'],
        cwd=get_gcc_path,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(f"Clean failed:\n{result.stderr}")

    # Build
    result = subprocess.run(
        [GMAKE, '-k', '-j', '6', 'all', '-O'],
        cwd=get_gcc_path,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(f"Build failed:\n{result.stderr}")

    return True

def select_firmware_type(data, product):
    device_type = data["Device_type"]
    match device_type:
        case 1:
            #  Update Serial Number from Main File
            print("Main Firmware Selected")
            product_path = os.path.join(product, oom_cardio)
            release_path = os.path.join(product, rel_cardio)
            binary_path = os.path.join(product, oom_binary)
            update_serial_number(data,device_type, product_path, release_path, out_path)   
        case "OEM":
            #  Update Serial Number from OAD File
            print("OEM Firmware Selected")
            product_path = os.path.join(product, oem_cardio)
            release_path = os.path.join(product, rel_oem)
            binary_path = os.path.join(product, oem_binary)
            update_serial_number(data,device_type, product_path, release_path, out_path)
        case _:
            raise ValueError(f"Invalid Product Selected : {data['Device_type']}")
        
    return {"status": "success","device_type": device_type,"product_path": product_path,"release_path": release_path, "release_bin" : binary_path}  

app = Flask(__name__)
def build_firmware_server():
    @app.route('/build_firmware', methods=['POST'])

    def receive_data():
        verify_api_key()
        try:
            remove_old_firmware()
            data = json.loads(request.data.decode('utf-8'))  # Parse JSON string to Python dictionary
            product, version = update_product_path(data)
            get_gcc_path = select_firmware_type(data, product)
            responce = build_binary_file(get_gcc_path["release_path"])
            if responce == True:                
                shutil.copy2(get_gcc_path["release_bin"], out_path)                
            
            if(data["Device_type"] == "OEM"):
                return_file = out_path_oem
            else:   
                return_file = out_path_oom
                
            append_to_csv(data["serial_number"], data["Device_type"], version ,csv_file=CSV_FILE)

            if(os.path.exists(return_file)):
                return send_file(return_file, as_attachment=True)

            return_response = {"message": "Data received successfully"}
            return jsonify(return_response), 200
        
        except json.JSONDecodeError as e:
            error_message = "Invalid JSON format in request data"
            print(error_message)
            return jsonify({"error": error_message}), 400

if __name__ == '__main__':
    build_firmware_server()
    app.run(host='0.0.0.0',port=4055, debug=True)