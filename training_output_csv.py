import argparse
import csv
import re
from pathlib import Path

pattern = re.compile(
    r"Iteration\s+(\d+):\s*average reward\s*=\s*(-?\d+(?:\.\d+)?)"
)

parser = argparse.ArgumentParser(description="Convert iteration rewards from TXT to CSV.")
parser.add_argument("file", help="Path to the input .txt file")
args = parser.parse_args()

input_path = Path(args.file)
if input_path.suffix.lower() != ".txt":
    parser.error("Input file must have a .txt extension")

output_path = input_path.with_suffix(".csv")

with input_path.open("r", encoding="utf-8") as source, \
     output_path.open("w", newline="", encoding="utf-8") as target:
    writer = csv.writer(target)
    writer.writerow(["iteration", "reward"])

    for line_number, line in enumerate(source, start=1):
        match = pattern.search(line)
        if match:
            writer.writerow(match.groups())
        elif line.strip():
            print(f"Skipping unrecognized line {line_number}: {line.strip()}")

print(f"Created {output_path}")
