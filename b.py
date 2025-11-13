import os
import json
import requests
import pdfplumber
import os
import re
import io
import sys

from c import getCodesFromTables

def load_links(json_path: str):
    """Load JSON file and return the list inside 'links' key."""
    with open(json_path, "r") as f:
        data = json.load(f)

    if "links" not in data or not isinstance(data["links"], list):
        raise ValueError("JSON must contain a key 'links' with list of URLs")

    return data["links"]

def extract_tables_from_pdf(pdf_content: bytes, save_path: str):
    """Extract tables from a PDF and save them in a text file."""
    try:
        tables_text = []
        with pdfplumber.open(io.BytesIO(pdf_content)) as pdf:
            for page in pdf.pages:
                try:
                    tables = page.extract_tables()
                    print(f"tables found on page {page.page_number}")
                    if not tables:
                        print(f"No tables found on page {page.page_number}")
                        continue
                    for table in tables:
                        # table_text = "\n----------------\n".join(["\t".join(row) for row in table if row])
                        tables_text.append(table)
                except Exception as e:
                    print(f"Error extracting table from page: {e}")
        
        with open(save_path, "w") as f:
            json.dump(tables_text, f , indent=4)
        return True
    except Exception as e:
        print(f"Error processing tables: {e}")
        return False

def download_pdf(url: str, save_path: str) -> bool:
    """Download PDF file from URL and save locally."""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, timeout=60, headers=headers)

        # Basic PDF check
        # save_path = links + base address

        # 
        flag = False
        if r.status_code == 200 and r.headers.get("content-type", "").lower().startswith("application/pdf"):
            flag = True
        if r.status_code == 200 and r.content[:4] == b"%PDF":
            flag = True
            
        if flag:
            # pages_text = []
            # with pdfplumber.open(io.BytesIO(r.content)) as pdf:
            #     for i, page in enumerate(pdf.pages):
            #         try:
            #             txt = page.extract_text() or ""
            #         except Exception:
            #             txt = ""
            #         pages_text.append(txt)    
            # with open(save_path, "wb") as f:
            #     f.write(pages_text)
            
            # Extract tables and save them
            table_save_path = save_path.replace(".txt", "_tables.json")
            extract_tables_from_pdf(r.content, table_save_path)
            
            return True

        return False

    except Exception as e:
        print(f"Error downloading {save_path}: {e}")
        return False


if __name__ == "__main__":
    pd = load_links("links.json")
    # write in a file
    print(pd)
    # for loop
    # Add multi threading later

    threads = []

    
    n = 0
    mapping = {}
    for links in pd:
        n += 1
        mapping[n] = links
        if download_pdf(links ,f"downloaded_pdf/p_{n}.txt" ) or n > 1:
            print(f"Downloaded: {n}")
        else:
            print(f"Failed to download: {links}")
            break
    
    final = {}
    for file in os.listdir("downloaded_pdf"):
        if file.endswith("_tables.json"):
            input_file = os.path.join("downloaded_pdf", file)
            codes_CPT = getCodesFromTables(input_file , keyword="CPT")
            codes_HCPCS = getCodesFromTables(input_file , keyword="HCPCS")

            codes = {}
            codes["CPT"] = codes_CPT
            codes["HCPCS"] = codes_HCPCS 

            print(f"Codes from {file}: {codes}")
            
            number = int(file.split("_")[1])
            
            final[mapping[number]] = codes
    
    with open(f"codes.json" , "w") as f:
        json.dump(final , f , indent=4)
        # cont =
