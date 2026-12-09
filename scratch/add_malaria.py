import csv
import os

def add_malaria():
    files_data = {
        'description.csv': ['Malaria', 'Malaria is a life-threatening disease caused by parasites transmitted through mosquito bites. Symptoms include fever, chills, and headache.'],
        'precautions.csv': ['Malaria', 'Use mosquito nets', 'Wear protective clothing', 'Use insect repellent', 'Consult a doctor immediately'],
        'medications.csv': ['Malaria', '["Antimalarial drugs (e.g., Chloroquine, Artemether-lumefantrine)", "Fever reducers (e.g., Paracetamol)", "Hydration therapy"]'],
        "symptoms": ["High fever", "chills", "weating", "headache", "muscle aches", "fatigue", "nausea", "vomiting", "abdominal pain"],
        'diets.csv': ['Malaria', '["Hydration (water, coconut water)", "Vitamin C-rich foods", "Light, easy-to-digest meals", "Protein for recovery", "Avoid oily foods"]'],
        'workout.csv': ['Malaria', '["Complete rest: Essential during active fever", "Gentle stretching: Once fever subsides", "Short walks: Only after energy returns", "Hydration focus: Vital during any activity"]']
    }
    
    for filename, row in files_data.items():
        if os.path.exists(filename):
            with open(filename, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
            print(f"Added Malaria to {filename}")

    # Add a row to Diseases_and_Symptoms_dataset.csv
    # This file has many columns. I'll just add a row with 'fever', 'chills', 'headache' set to 1.
    if os.path.exists('Diseases_and_Symptoms_dataset.csv'):
        with open('Diseases_and_Symptoms_dataset.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)
        
        new_row = [0] * len(header)
        new_row[0] = 'Malaria'
        
        # Set symptoms to 1
        symptoms_to_set = ['fever', 'chills', 'headache', 'vomiting', 'nausea', 'muscle pain', 'fatigue']
        for i, col in enumerate(header):
            if col.lower() in symptoms_to_set:
                new_row[i] = 1
        
        with open('Diseases_and_Symptoms_dataset.csv', 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(new_row)
        print("Added Malaria to Diseases_and_Symptoms_dataset.csv")

if __name__ == "__main__":
    add_malaria()
