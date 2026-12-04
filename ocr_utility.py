import requests
import json
import time

class OCRAnalysisError(Exception):
    """Custom exception for OCR analysis failures."""
    pass

class AzureDocIntelParser:
    """
    A specialized parser for the 'Prix de Gros' dashboard using Azure AI Document Intelligence.
    """
    def __init__(self, endpoint, api_key):
        self.endpoint = endpoint
        self.api_key = api_key

    def parse_market_image(self, image_url_or_binary):
        """
        Calls the 'prebuilt-layout' model to extract table data.
        """
        url = f"{self.endpoint}/formrecognizer/documentModels/prebuilt-layout:analyze?api-version=2023-07-31"
        headers = {
            "Content-Type": "application/octet-stream", # Or application/json if URI
            "Ocp-Apim-Subscription-Key": self.api_key
        }

        # Step 1: Submit Analysis
        response = requests.post(url, headers=headers, data=image_url_or_binary)
        if response.status_code != 202:
            raise OCRAnalysisError(f"Analysis submission failed: {response.text}")

        get_url = response.headers["Operation-Location"]
        
        # Step 2: Poll for results
        while True:
            result_response = requests.get(get_url, headers={"Ocp-Apim-Subscription-Key": self.api_key})
            result_json = result_response.json()
            
            if result_json["status"] == "succeeded":
                return self._extract_table_data(result_json)
            elif result_json["status"] == "failed":
                raise OCRAnalysisError("OCR Analysis processing failed.")
            
            time.sleep(2)

    def _extract_table_data(self, result):
        """
        Extracts structured rows from the JSON response.
        """
        tables = result.get("analyzeResult", {}).get("tables", [])
        extracted_data = []

        for table in tables:
            rows = {}
            for cell in table.get("cells", []):
                r_idx = cell["rowIndex"]
                c_idx = cell["columnIndex"]
                content = cell["content"]
                
                if r_idx not in rows:
                    rows[r_idx] = {}
                rows[r_idx][c_idx] = content
            
            # Convert rows to a list of dicts (assuming header is Row 0)
            headers = [rows[0].get(i, f"col_{i}") for i in range(table["columnCount"])]
            for i in range(1, table["rowCount"]):
                row_dict = {headers[j]: rows[i].get(j, "") for j in range(table["columnCount"])}
                extracted_data.append(row_dict)
                
        return extracted_data

# Databricks Usage Example:
# parser = AzureDocIntelParser(endpoint=my_endpoint, api_key=my_key)
# results = parser.parse_market_image(binary_data)
# df = spark.createDataFrame(results)
