import csv
import os
import json

def update_csv(filename, row):
    if os.path.exists(filename):
        with open(filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)

def add_diseases_batch_1():
    diseases_data = [
        {
            "name": "Common Cold",
            "description": "A viral infection of your nose and throat (upper respiratory tract). It's usually harmless, though it might not feel that way.",
            "symptoms": ["cough", "sneezing", "sore throat", "runny nose", "fatigue"],
            "precautions": ["Rest", "Stay hydrated", "Wash hands frequently", "Avoid close contact with others"],
            "medications": ["Cough suppressants", "Decongestants", "Pain relievers (Paracetamol/Ibuprofen)"],
            "diet": ["Warm fluids (soup, tea)", "Vitamin C rich foods", "Honey for throat", "Avoid cold drinks"],
            "workout": ["Light walking only if energy allows", "Rest is prioritized", "Avoid heavy cardio"]
        },
        {
            "name": "Influenza (Flu)",
            "description": "A common viral infection that can be deadly, especially in high-risk groups. It attacks the lungs, nose, and throat.",
            "symptoms": ["fever", "chills", "muscle ache", "cough", "fatigue", "headache"],
            "precautions": ["Annual flu vaccine", "Hand hygiene", "Cover coughs", "Isolation"],
            "medications": ["Antivirals (Oseltamivir)", "Fever reducers", "Cough medicine"],
            "diet": ["Hydrating fluids", "Broths", "Soft foods", "Elderberry syrup"],
            "workout": ["Complete rest until fever is gone", "No exercise during acute phase"]
        },
        {
            "name": "Food Poisoning",
            "description": "Illness caused by eating contaminated food. Infectious organisms or their toxins are the most common causes.",
            "symptoms": ["nausea", "vomiting", "diarrhea", "stomach cramps", "fever"],
            "precautions": ["Cook food thoroughly", "Wash hands and surfaces", "Avoid cross-contamination", "Refrigerate promptly"],
            "medications": ["ORS (Oral Rehydration Salts)", "Antidiarrheals (use with caution)", "Antibiotics (if bacterial)"],
            "diet": ["BRAT diet (Bananas, Rice, Applesauce, Toast)", "Clear liquids", "Probiotics", "Avoid dairy"],
            "workout": ["No exercise until symptoms resolve", "Hydration is priority"]
        },
        {
            "name": "Diarrhea",
            "description": "Loose, watery, and more frequent bowel movements. It can be caused by viruses, bacteria, or parasites.",
            "symptoms": ["loose stools", "abdominal cramps", "bloating", "nausea", "urgency"],
            "precautions": ["Drink safe water", "Proper sanitation", "Hand washing", "Safe food handling"],
            "medications": ["Loperamide", "Bismuth subsalicylate", "ORS"],
            "diet": ["Plain rice", "Bananas", "Boiled potatoes", "Coconut water", "Avoid fiber and dairy"],
            "workout": ["Rest", "Very light activity only if hydrated", "Avoid strenuous exercise"]
        },
        {
            "name": "Typhoid Fever",
            "description": "A life-threatening infection caused by the bacterium Salmonella Typhi. It is usually spread through contaminated food or water.",
            "symptoms": ["high fever", "headache", "stomach pain", "constipation", "diarrhea", "rash"],
            "precautions": ["Vaccination", "Eat only cooked food", "Drink bottled or boiled water", "Avoid ice"],
            "medications": ["Antibiotics (Azithromycin/Ceftriaxone)", "Fever reducers", "Hydration"],
            "diet": ["High-calorie diet", "Easily digestible foods", "Boiled vegetables", "Fruit juices", "Avoid spicy food"],
            "workout": ["Absolute bed rest", "No physical activity during treatment"]
        },
        {
            "name": "Dengue Fever",
            "description": "A mosquito-borne viral disease occurring in tropical and subtropical areas. It causes severe flu-like symptoms.",
            "symptoms": ["high fever", "severe headache", "pain behind eyes", "joint pain", "muscle pain", "rash"],
            "precautions": ["Prevent mosquito bites", "Use mosquito nets", "Empty stagnant water", "Wear long sleeves"],
            "medications": ["Paracetamol (Avoid Aspirin/Ibuprofen)", "Hydration", "Blood monitoring"],
            "diet": ["Papaya leaf extract (may help platelets)", "Coconut water", "Pomegranate juice", "Light meals"],
            "workout": ["Complete rest", "No exercise until platelet count is stable"]
        },
        {
            "name": "Acidity (GERD)",
            "description": "A condition where stomach acid frequently flows back into the tube connecting your mouth and stomach (esophagus).",
            "symptoms": ["heartburn", "chest pain", "difficulty swallowing", "regurgitation", "lump in throat"],
            "precautions": ["Avoid lying down after meals", "Eat smaller meals", "Lose weight", "Avoid trigger foods"],
            "medications": ["Antacids", "H2 blockers (Famotidine)", "Proton pump inhibitors (Omeprazole)"],
            "diet": ["Alkaline foods (melons, bananas)", "Oatmeal", "Ginger", "Avoid spicy, fatty, and citrus foods"],
            "workout": ["Wait 2-3 hours after eating before exercise", "Avoid deep bending or heavy lifting"]
        },
        {
            "name": "Constipation",
            "description": "A condition in which there is difficulty in emptying the bowels, usually associated with hardened feces.",
            "symptoms": ["fewer than 3 stools per week", "hard or lumpy stools", "straining", "feeling incomplete"],
            "precautions": ["Increase fiber intake", "Stay hydrated", "Regular exercise", "Don't ignore the urge"],
            "medications": ["Fiber supplements", "Stool softeners", "Stimulant laxatives", "Osmotic laxatives"],
            "diet": ["High fiber (fruits, veggies, whole grains)", "Prunes", "Flaxseeds", "Plenty of water"],
            "workout": ["Regular walking or jogging", "Yoga (specifically twists)", "Aerobic exercise"]
        },
        {
            "name": "Migraine",
            "description": "A headache that can cause severe throbbing pain or a pulsing sensation, usually on one side of the head.",
            "symptoms": ["throbbing pain", "nausea", "sensitivity to light", "sensitivity to sound", "aura"],
            "precautions": ["Avoid known triggers", "Maintain sleep schedule", "Manage stress", "Keep a headache diary"],
            "medications": ["Pain relievers", "Triptans", "Anti-nausea drugs", "Preventive medications"],
            "diet": ["Magnesium-rich foods", "Hydration", "Avoid caffeine, alcohol, and aged cheese"],
            "workout": ["Gentle yoga", "Stretching", "Avoid high-intensity exercise during attack"]
        },
        {
            "name": "Asthma",
            "description": "A condition in which your airways narrow and swell and may produce extra mucus, making breathing difficult.",
            "symptoms": ["shortness of breath", "chest tightness", "wheezing", "coughing"],
            "precautions": ["Identify and avoid triggers", "Take medications as prescribed", "Monitor breathing", "Avoid smoke"],
            "medications": ["Inhaled corticosteroids", "Quick-relief inhalers (Albuterol)", "Leukotriene modifiers"],
            "diet": ["Omega-3 fatty acids", "Vitamin D", "Magnesium", "Avoid sulfites and allergens"],
            "workout": ["Swimming", "Yoga", "Walking", "Use inhaler 15-30 mins before exercise"]
        },
        {
            "name": "Stomach Pain (Gastritis)",
            "description": "Inflammation, irritation, or erosion of the lining of the stomach. It can occur suddenly (acute) or gradually (chronic).",
            "symptoms": ["gnawing or burning ache", "nausea", "vomiting", "fullness after eating"],
            "precautions": ["Avoid alcohol", "Stop smoking", "Manage stress", "Avoid NSAIDs"],
            "medications": ["Antacids", "Proton pump inhibitors", "H2 blockers"],
            "diet": ["Bland foods", "Boiled rice", "Applesauce", "Low-fat dairy", "Avoid spicy/acidic foods"],
            "workout": ["Gentle walking", "Avoid intense abdominal exercises"]
        },
        {
            "name": "Body Pain (Myalgia)",
            "description": "Muscle aches and pains are common and can involve more than one muscle. Can also involve ligaments, tendons, and fascia.",
            "symptoms": ["muscle stiffness", "tenderness", "swelling", "reduced range of motion"],
            "precautions": ["Warm up before exercise", "Stay hydrated", "Get enough sleep", "Good posture"],
            "medications": ["Ibuprofen", "Naproxen", "Muscle relaxants", "Topical creams"],
            "diet": ["Anti-inflammatory foods", "Turmeric", "Ginger", "Magnesium-rich foods", "Cherries"],
            "workout": ["Light stretching", "Foam rolling", "Low-impact swimming", "Rest"]
        },
        {
            "name": "Dehydration",
            "description": "A condition caused by the excessive loss of water from the body, which can be life-threatening if severe.",
            "symptoms": ["extreme thirst", "dark-colored urine", "fatigue", "dizziness", "confusion"],
            "precautions": ["Drink plenty of water", "Eat water-rich foods", "Drink more in hot weather/during exercise"],
            "medications": ["ORS", "IV fluids (severe)"],
            "diet": ["Water", "Coconut water", "Watermelon", "Cucumber", "Broths"],
            "workout": ["No exercise until fully rehydrated", "Avoid heat exposure"]
        },
        {
            "name": "Common Cough",
            "description": "A reflex action to clear your airways of mucus and irritants such as dust or smoke. It's rarely a sign of anything serious.",
            "symptoms": ["coughing", "sore throat", "chest discomfort", "phlegm"],
            "precautions": ["Avoid smoke and pollutants", "Use a humidifier", "Gargle with salt water"],
            "medications": ["Expectorants", "Suppressants", "Lozenges"],
            "diet": ["Honey and ginger tea", "Warm soups", "Stay hydrated", "Avoid dairy if mucus is thick"],
            "workout": ["Light walking", "Rest if coughing is severe", "Avoid intense cardio"]
        },
        {
            "name": "Sore Throat",
            "description": "Pain, scratchiness or irritation of the throat that often worsens when you swallow.",
            "symptoms": ["pain when swallowing", "swollen glands", "red tonsils", "hoarse voice"],
            "precautions": ["Rest your voice", "Gargle salt water", "Avoid irritants", "Wash hands"],
            "medications": ["Pain relievers", "Lozenges", "Throat sprays", "Antibiotics (if strep)"],
            "diet": ["Warm liquids", "Soft foods", "Honey", "Avoid spicy or dry/crusty foods"],
            "workout": ["Light activity", "Avoid heavy breathing through mouth in cold air"]
        },
        {
            "name": "Heat Stroke",
            "description": "A condition caused by your body overheating, usually as a result of prolonged exposure to or physical exertion in high temperatures.",
            "symptoms": ["high body temp (104 F+)", "altered mental state", "nausea", "rapid pulse", "headache"],
            "precautions": ["Wear loose clothing", "Stay hydrated", "Avoid sun during peak hours", "Never leave people in cars"],
            "medications": ["None (requires immediate cooling and medical attention)"],
            "diet": ["Water", "Electrolyte drinks", "Light meals", "Avoid alcohol/caffeine"],
            "workout": ["Absolute rest", "No exercise until cleared by a doctor"]
        },
        {
            "name": "Anemia",
            "description": "A condition in which you lack enough healthy red blood cells to carry adequate oxygen to your body's tissues.",
            "symptoms": ["fatigue", "weakness", "pale skin", "shortness of breath", "cold hands/feet"],
            "precautions": ["Eat iron-rich foods", "Vitamin C with iron", "Avoid excessive tea/coffee with meals"],
            "medications": ["Iron supplements", "Vitamin B12 shots", "Folic acid"],
            "diet": ["Red meat", "Spinach", "Lentils", "Fortified cereals", "Citrus fruits"],
            "workout": ["Low to moderate intensity", "Listen to your body", "Avoid exhaustion"]
        },
        {
            "name": "Conjunctivitis (Pink Eye)",
            "description": "An inflammation or infection of the transparent membrane (conjunctiva) that lines your eyelid and covers the white part of your eyeball.",
            "symptoms": ["redness", "itchiness", "gritty feeling", "discharge", "tearing"],
            "precautions": ["Don't touch eyes", "Wash hands frequently", "Change pillowcases", "Don't share towels"],
            "medications": ["Antibiotic drops (bacterial)", "Antihistamine drops (allergic)", "Artificial tears"],
            "diet": ["Vitamin A rich foods", "Leafy greens", "Hydration"],
            "workout": ["Normal activity, but avoid swimming in pools"]
        },
        {
            "name": "Sinusitis",
            "description": "Inflammation or swelling of the tissue lining the sinuses. It can be caused by infection, allergies, or chemical irritation.",
            "symptoms": ["facial pain/pressure", "stuffy nose", "thick nasal discharge", "loss of smell"],
            "precautions": ["Use a humidifier", "Saline nasal rinse", "Stay hydrated", "Avoid smoke"],
            "medications": ["Decongestants", "Nasal steroids", "Pain relievers", "Antibiotics (if bacterial)"],
            "diet": ["Warm liquids", "Spicy foods (to clear sinuses)", "Garlic", "Ginger"],
            "workout": ["Gentle yoga", "Walking", "Avoid swimming or diving"]
        },
        {
            "name": "Tonsillitis",
            "description": "Inflammation of the tonsils, two oval-shaped pads of tissue at the back of the throat.",
            "symptoms": ["swollen tonsils", "sore throat", "difficulty swallowing", "tender lymph nodes"],
            "precautions": ["Avoid close contact", "Hand washing", "Replace toothbrush after recovery"],
            "medications": ["Pain relievers", "Antibiotics (if bacterial)", "Lozenges"],
            "diet": ["Cold foods (ice cream/ice pops)", "Soft foods", "Warm liquids", "Avoid rough foods"],
            "workout": ["Rest until fever and pain subside"]
        }
    ]

    for d in diseases_data:
        # 1) description.csv: Disease, Description
        update_csv('description.csv', [d['name'], d['description']])
        
        # 2) precautions.csv: Disease, Precaution_1, Precaution_2, Precaution_3, Precaution_4
        prec = d['precautions'] + [""] * (4 - len(d['precautions']))
        update_csv('precautions.csv', [d['name']] + prec[:4])
        
        # 3) medications.csv: Disease, Medication
        update_csv('medications.csv', [d['name'], json.dumps(d['medications'])])
        
        # 4) diets.csv: Disease, Diet
        update_csv('diets.csv', [d['name'], json.dumps(d['diet'])])
        
        # 5) workout.csv: Disease, workout
        update_csv('workout.csv', [d['name'], json.dumps(d['workout'])])

    # Add to Diseases_and_Symptoms_dataset.csv
    if os.path.exists('Diseases_and_Symptoms_dataset.csv'):
        with open('Diseases_and_Symptoms_dataset.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)
        
        for d in diseases_data:
            new_row = [0] * len(header)
            new_row[0] = d['name']
            symptoms_low = [s.lower() for s in d['symptoms']]
            for i, col in enumerate(header):
                if col.lower() in symptoms_low:
                    new_row[i] = 1
            update_csv('Diseases_and_Symptoms_dataset.csv', new_row)

if __name__ == "__main__":
    add_diseases_batch_1()
    print("Added first batch of 20 diseases.")
