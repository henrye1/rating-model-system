import pandas as pd
import os
from sp_corporate_score import sp_corporate_score  # Import your model function
import config

# Paths from environment configuration
input_path = config.DEFAULT_INPUT_CSV
output_path = config.DEFAULT_OUTPUT_CSV

# If input_path is relative, look in the output directory
if not os.path.isabs(input_path):
    input_path = os.path.join(config.OUTPUT_DIR, input_path)

# If output_path is relative, save in the output directory
if not os.path.isabs(output_path):
    output_path = os.path.join(config.OUTPUT_DIR, output_path)

# Load data
print(f"Loading data from: {input_path}")
df = pd.read_csv(input_path, dtype=str)

# Run model on each row
results = []
for _, row in df.iterrows():
    result = sp_corporate_score(row, verbose=False)
    results.append(result)

# Convert results to DataFrame
out_df = pd.DataFrame(results)

# Save results to CSV
out_df.to_csv(output_path, index=False, encoding="utf-8-sig", float_format="%.10f")

print(f"Results saved to {output_path}")