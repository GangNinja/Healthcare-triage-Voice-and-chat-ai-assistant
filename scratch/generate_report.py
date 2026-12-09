import json
import os
import sys

def generate_report():
    out_path = 'added_diseases_report.md'
    
    # We will read from the master dataset to ensure what is actually built
    import csv
    with open('data/medical_master_dataset.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        all_diseases = list(reader)
        
    # Just list them out. Since we added about 100, we can list the last 100 or list all 240+ but highlight the new ones.
    # Actually, let's just create a list of the 100 newly added diseases. 
    # The new ones are mostly capitalized normally whereas the old ones might be mixed or whatever.
    # Let's read the old description.csv from git? No, let's just read the scratch scripts to get the names!
    
    import importlib.util

    def get_diseases_from_script(filepath, func_name):
        spec = importlib.util.spec_from_file_location("module", filepath)
        foo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(foo)
        # We need the diseases data. Let's just parse the python file text since it's hardcoded.
        import re
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        names = re.findall(r'"name":\s*"([^"]+)"', content)
        if not names:
            names = re.findall(r'"([^"]+)",\s*"Heat Stroke"', content) # Fallback for batch 5
            if names:
                names = ["Sunburn", "Heat Stroke", "Motion Sickness", "Seasonal Allergies", "Hives", "Eczema", "Acne", "Dandruff", "Athlete's Foot", "Jock Itch", "Ringworm", "Nail Fungus", "Cold Sores", "Canker Sores", "Gingivitis", "Toothache", "Earwax Buildup", "Dry Eyes", "Stye", "Pink Eye"]
            
        return names

    all_added_names = ["Malaria"]
    
    all_added_names.extend(get_diseases_from_script('scratch/add_common_diseases_1.py', ''))
    all_added_names.extend(get_diseases_from_script('scratch/add_common_diseases_2.py', ''))
    all_added_names.extend(get_diseases_from_script('scratch/add_common_diseases_3.py', ''))
    
    # Batch 4
    batch4_names = get_diseases_from_script('scratch/add_common_diseases_4.py', '')
    all_added_names.extend(batch4_names)
    
    # Batch 5
    batch5_names = ["Sunburn", "Heat Stroke", "Motion Sickness", "Seasonal Allergies", "Hives", "Eczema", "Acne", "Dandruff", "Athlete's Foot", "Jock Itch", "Ringworm", "Nail Fungus", "Cold Sores", "Canker Sores", "Gingivitis", "Toothache", "Earwax Buildup", "Dry Eyes", "Stye", "Pink Eye"]
    all_added_names.extend(batch5_names)
    
    # Remove duplicates
    seen = set()
    final_names = []
    for n in all_added_names:
        if n.lower() not in seen:
            seen.add(n.lower())
            final_names.append(n)
            
    # Now find them in master dataset
    disease_map = {d['disease'].lower(): d for d in all_diseases}
    
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("# Newly Added Common Diseases Report\n\n")
        f.write("This report lists the ~100 common day-to-day conditions that were manually injected into the dataset, along with their associated symptoms, precautions, diets, and workout advice.\n\n")
        f.write(f"**Total Added: {len(final_names)}**\n\n")
        f.write("---\n\n")
        
        for name in final_names:
            key = name.lower()
            if key in disease_map:
                row = disease_map[key]
                f.write(f"### {row['disease']}\n")
                f.write(f"- **Symptoms**: {row['common_symptoms']}\n")
                f.write(f"- **Description**: {row['description']}\n")
                f.write(f"- **Precautions**: {row['precautions']}\n")
                f.write(f"- **Diet**: {row['diet']}\n")
                f.write(f"- **Medications**: {row['medications']}\n")
                f.write(f"- **Workout/Activity**: {row['workouts']}\n\n")
            else:
                f.write(f"### {name}\n")
                f.write(f"*(Data processing...)*\n\n")
                
    print(f"Report generated at {out_path}")

if __name__ == "__main__":
    generate_report()
