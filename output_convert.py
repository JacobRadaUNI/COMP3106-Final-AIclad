import re
import csv

input_file = "output_log-1.txt"
output_file = "output-1.csv"

pattern = re.compile(
    r"Iteration\s+(\d+):\s*average reward\s*=\s*([-+]?(?:\d*\.)?\d+)"
)

with open(input_file, "r", encoding="utf-8") as txt, \
     open(output_file, "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)

    for line in txt:
        match = pattern.search(line)
        if match:
            writer.writerow(match.groups())
