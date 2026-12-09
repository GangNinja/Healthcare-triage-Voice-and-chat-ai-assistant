import csv

def fix_dataset():
    input_file = 'Diseases_and_Symptoms_dataset.csv'
    output_file = 'Diseases_and_Symptoms_dataset_fixed.csv'
    
    with open(input_file, 'r', encoding='utf-8') as fin, \
         open(output_file, 'w', encoding='utf-8', newline='') as fout:
        
        reader = csv.reader(fin)
        writer = csv.writer(fout)
        
        header = next(reader)
        writer.writerow(header)
        expected_len = len(header)
        
        removed = 0
        for row in reader:
            if len(row) > expected_len:
                removed += 1
                continue
            # Some rows might have 231 fields, but let's check if the first field is '0' and the last is a disease.
            # Actually, the pandas `to_csv` added a row where the last field is the disease name.
            if row[0] == '0' and row[-1] != '0' and not row[-1].isdigit():
                 removed += 1
                 continue
            writer.writerow(row)
            
    print(f"Removed {removed} corrupted rows.")

if __name__ == "__main__":
    fix_dataset()
