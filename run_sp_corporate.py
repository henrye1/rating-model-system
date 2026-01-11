import pandas as pd
from sp_corporate_score import sp_corporate_score  # Import your model function

# Path to your input CSV file
input_path = "RATING_INPUT.CSV"  # Change to your actual path

# Load data
df = pd.read_csv(input_path, dtype=str)

# Run model on each row
results = []
for _, row in df.iterrows():
    result = sp_corporate_score(row, verbose=False)
    results.append(result)

# Convert results to DataFrame
out_df = pd.DataFrame(results)

# Save results to CSV
output_path = "SP_corporate_results.csv"  # Change as needed
out_df.to_csv(output_path, index=False, encoding="utf-8-sig", float_format="%.10f")

print(f"Results saved to {output_path}")