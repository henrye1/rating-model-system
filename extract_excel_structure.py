"""
Extract structure and key data from the Excel analysis file
Run this script to export the data needed for dashboard integration
"""

import json
import os
from openpyxl import load_workbook
import csv

EXCEL_PATH = r"C:\Users\APR\OneDrive - Anchor Point Risk (Pty) Ltd\Desktop\LARGE CORPORATE VALIDATION\COLAB BUILD\100. PYTHON OUTPUT FROM DATABASE\1. RESULTS FILES\SP_corporate_results_he_challenger3_vPython_Analysis-Henry-Desktop.xlsx"

OUTPUT_DIR = r"c:\Users\APR\rating-model-system\output\analysis_config"

def sheet_to_list(sheet, max_rows=None):
    """Convert sheet to list of lists"""
    data = []
    for i, row in enumerate(sheet.iter_rows(values_only=True)):
        if max_rows and i >= max_rows:
            break
        data.append(list(row))
    return data

def save_to_csv(data, filepath):
    """Save list of lists to CSV"""
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for row in data:
            writer.writerow(row)

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 60)
    print("LOADING EXCEL FILE...")
    print("=" * 60)

    wb = load_workbook(EXCEL_PATH, read_only=True, data_only=True)

    print(f"\nSheet names: {wb.sheetnames}")

    # 1. Extract Lookups sheet
    print("\n--- LOOKUPS SHEET ---")
    try:
        if 'Lookups' in wb.sheetnames:
            ws = wb['Lookups']
            data = sheet_to_list(ws, max_rows=40)
            print(f"Rows: {len(data)}")
            for row in data[:35]:
                print(row)
            save_to_csv(data, os.path.join(OUTPUT_DIR, 'lookups.csv'))
            print(f"\nSaved to lookups.csv")
    except Exception as e:
        print(f"Error: {e}")

    # 2. Extract RN Scaling sheet
    print("\n--- RN SCALING SHEET ---")
    try:
        if 'RN Scaling' in wb.sheetnames:
            ws = wb['RN Scaling']
            data = sheet_to_list(ws, max_rows=25)
            print(f"Rows: {len(data)}")
            for row in data:
                print(row)
            save_to_csv(data, os.path.join(OUTPUT_DIR, 'rn_scaling.csv'))
            print(f"\nSaved to rn_scaling.csv")
    except Exception as e:
        print(f"Error: {e}")

    # 3. Extract Results_Export columns
    print("\n--- RESULTS_EXPORT SHEET ---")
    try:
        if 'Results_Export' in wb.sheetnames:
            ws = wb['Results_Export']
            # Get header row
            headers = []
            for cell in ws[1]:
                headers.append(cell.value)
            print(f"Columns ({len(headers)}):")
            for i, col in enumerate(headers):
                print(f"  {i}: {col}")

            # Save column mapping
            col_map = {str(i): col for i, col in enumerate(headers) if col}
            with open(os.path.join(OUTPUT_DIR, 'column_mapping.json'), 'w') as f:
                json.dump(col_map, f, indent=2)

            # Save sample rows
            data = sheet_to_list(ws, max_rows=101)
            save_to_csv(data, os.path.join(OUTPUT_DIR, 'results_sample.csv'))
            print(f"\nSaved column mapping and sample")
    except Exception as e:
        print(f"Error: {e}")

    # 4. Extract Rating Histograms
    print("\n--- RATING HISTOGRAMS SHEET ---")
    try:
        if 'Rating Histograms' in wb.sheetnames:
            ws = wb['Rating Histograms']
            data = sheet_to_list(ws, max_rows=30)
            print(f"Rows: {len(data)}")
            for row in data:
                print(row)
            save_to_csv(data, os.path.join(OUTPUT_DIR, 'rating_histograms.csv'))
    except Exception as e:
        print(f"Error: {e}")

    # 5. Extract Rating Comparison Tables
    print("\n--- RATING COMPARISON TABLES SHEET ---")
    try:
        if 'Rating Comparison Tables' in wb.sheetnames:
            ws = wb['Rating Comparison Tables']
            data = sheet_to_list(ws, max_rows=30)
            print(f"Rows: {len(data)}")
            for row in data[:25]:
                print(row)
            save_to_csv(data, os.path.join(OUTPUT_DIR, 'rating_comparison.csv'))
    except Exception as e:
        print(f"Error: {e}")

    # 6. Extract Ratio by Moodys Rating
    print("\n--- RATIO BY MOODYS RATING SHEET ---")
    try:
        for sheet_name in wb.sheetnames:
            if 'Ratio by Moodys' in sheet_name:
                print(f"\nSheet: {sheet_name}")
                ws = wb[sheet_name]
                data = sheet_to_list(ws, max_rows=25)
                for row in data:
                    print(row)
                save_to_csv(data, os.path.join(OUTPUT_DIR, f'{sheet_name.replace(" ", "_")}.csv'))
    except Exception as e:
        print(f"Error: {e}")

    # 7. Look for analysis statistics in main data sheet
    print("\n--- LOOKING FOR ANALYSIS STATISTICS ---")
    try:
        # Check first sheet for analysis section
        ws = wb[wb.sheetnames[0]]
        print(f"First sheet: {wb.sheetnames[0]}")
        print(f"Dimensions: {ws.dimensions}")

        # Get a sample from far right columns (where analysis typically is)
        print("\nSampling columns 80-95, rows 1-20:")
        for row_idx in range(1, 21):
            row_data = []
            for col_idx in range(80, 96):
                cell = ws.cell(row=row_idx, column=col_idx)
                row_data.append(cell.value)
            if any(v is not None for v in row_data):
                print(f"Row {row_idx}: {row_data}")
    except Exception as e:
        print(f"Error: {e}")

    wb.close()

    print("\n" + "=" * 60)
    print("EXTRACTION COMPLETE")
    print("=" * 60)
    print(f"\nFiles saved to: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
