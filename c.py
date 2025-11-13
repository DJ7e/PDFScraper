import json
import re
from pathlib import Path

input_file = "downloaded_pdf/p_1_tables.json"
with open(input_file, "r") as f:
    data = json.load(f)

pflag = False
# function

    # keyword = "CPT"q



# -------- CONFIG -------- #
# pattern = r"\b\d{5}\b"          # match 5-digit numbers
# pattern = r"(?=.{5}$)(?=(?:.*\d){2})[A-Z0-9]+"
# pattern = r"(?=(?:.*\d){2,})^[A-Z0-9]{5}"
# pattern = r"\b(?=[A-Z0-9]{5}\b)(?:.*\d.*){2}[A-Z0-9]{5}\b"
# pattern = r"\b(?=.*\d)[A-Za-z0-9]{5}\b"
pattern = r"(?=.*[0-9].*[0-9])[A-Z0-9]{5}"

# --------p_1_tables.json----------------- #

def getCodesFromTables(input_file: str , keyword) -> list:

    with open(input_file, "r") as f:
        data = json.load(f)

    collected_codes = []
    capture = False

    for row_group in data:             

        for row in row_group:          
            cell0 = str(row[0]) if row and row[0] is not None else ""
            # print(capture)
            # If CPT appears in 0th column, start capturing
            if keyword in cell0:
                capture = True
                # Extract any 5-digit numbers in this row
                se = " ".join(map(str, row))
                if(pflag): 
                    print(f"search in {se}")
                codes = re.findall(pattern, se)
                collected_codes.extend(codes)
                continue

            # If we already started capturing and now a *different* non-empty word appears → STOP
            if capture and cell0.strip() != "":
                # Stop completely, exit loops
                capture = False
                break

            # If we are capturing, extract numbers until a stop condition
            if capture:
                codes = re.findall(pattern, " ".join(map(str, row)))
                collected_codes.extend(codes)
        # if capture is False:  
        #     break

    # Save output file

    return collected_codes

if __name__ == "__main__":

    pflag = True
    collected_codes = {}
    CPT_codes = getCodesFromTables(input_file, "CPT")
    HCPCS_codes = getCodesFromTables(input_file, "HCPCS")

    collected_codes ["CPT"] = list(set(CPT_codes))
    collected_codes ["HCPCS"] = list(set(HCPCS_codes))

    output_file = Path(input_file).stem + "_Codes.json"
    with open(output_file, "w") as f:
        json.dump(collected_codes, f, indent=4)
    print("Extracted CPT codes saved to:", output_file)
    print("Codes:", collected_codes)
