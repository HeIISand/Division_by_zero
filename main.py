import argparse
from logic import analyze_file

parser = argparse.ArgumentParser(description='Detect simple division-by-zero cases in a Python file')
parser.add_argument('file', type=str, help='Python file to analyze (or path)')
args = parser.parse_args()

errors = analyze_file(args.file)
if not errors:
    print('No division-by-zero errors found.')
else:
    for i in range(len(errors)):
        print(f"{i + 1}) line {errors[i]['lineno']}, col {errors[i]['col']}: {errors[i]['message']}")

