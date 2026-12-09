import csv
import os
import json

def update_csv(filename, row):
    if os.path.exists(filename):
        with open(filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)

def add_diseases_batch_2():
    diseases_data = [
        {
            "name": "Insomnia",
            "description": "A common sleep disorder that can make it hard to fall asleep, hard to stay asleep, or cause you to wake up too early and not be able to get back to sleep.",
            "symptoms": ["difficulty falling asleep", "waking up during the night", "feeling tired after sleep", "daytime sleepiness"],
            "precautions": ["Maintain sleep schedule", "Avoid caffeine late", "Limit screen time before bed", "Keep room cool/dark"],
            "medications": ["Melatonin", "Over-the-counter sleep aids", "Prescription sedatives (consult doctor)"],
            "diet": ["Warm milk", "Magnesium-rich foods", "Cherries", "Avoid heavy meals before bed"],
            "workout": ["Regular exercise (but not within 3 hours of bed)", "Yoga", "Mindfulness/Meditation"]
        },
        {
            "name": "Anxiety Disorder",
            "description": "Mental health disorders characterized by feelings of worry, anxiety, or fear that are strong enough to interfere with one's daily activities.",
            "symptoms": ["excessive worry", "restlessness", "fatigue", "difficulty concentrating", "irritability", "muscle tension"],
            "precautions": ["Practice deep breathing", "Limit caffeine/alcohol", "Maintain regular sleep", "Seek therapy"],
            "medications": ["SSRIs", "Benzodiazepines (short term)", "Beta-blockers"],
            "diet": ["Complex carbs", "Omega-3 foods", "Probiotics", "Chamomile tea", "Avoid sugar spikes"],
            "workout": ["Aerobic exercise", "Yoga", "Tai Chi", "Regular physical activity to reduce cortisol"]
        },
        {
            "name": "Hypertension (High BP)",
            "description": "A condition in which the force of the blood against the artery walls is too high. Usually defined as blood pressure above 140/90.",
            "symptoms": ["often asymptomatic", "headaches", "shortness of breath", "nosebleeds"],
            "precautions": ["Reduce salt intake", "Maintain healthy weight", "Monitor BP regularly", "Limit alcohol"],
            "medications": ["ACE inhibitors", "Beta-blockers", "Diuretics", "Calcium channel blockers"],
            "diet": ["DASH diet (fruits, veggies, whole grains)", "Low sodium", "Potassium-rich foods", "Lean protein"],
            "workout": ["Regular brisk walking", "Cycling", "Swimming", "Avoid heavy weightlifting without guidance"]
        },
        {
            "name": "Type 2 Diabetes",
            "description": "A chronic condition that affects the way the body processes blood sugar (glucose).",
            "symptoms": ["increased thirst", "frequent urination", "hunger", "fatigue", "blurred vision"],
            "precautions": ["Monitor blood sugar", "Regular checkups", "Foot care", "Manage stress"],
            "medications": ["Metformin", "Insulin", "Sulfonylureas", "GLP-1 agonists"],
            "diet": ["Low glycemic index foods", "High fiber", "Portion control", "Avoid sugary drinks"],
            "workout": ["Moderate aerobic activity (150 min/week)", "Strength training 2x/week", "Consistency is key"]
        },
        {
            "name": "High Cholesterol",
            "description": "High levels of cholesterol in the blood can limit blood flow and increase the risk of heart attack or stroke.",
            "symptoms": ["often asymptomatic", "fatigue", "chest pain (if severe)"],
            "precautions": ["Healthy diet", "Regular exercise", "Stop smoking", "Maintain healthy weight"],
            "medications": ["Statins", "Bile acid sequestrants", "Ezetimibe"],
            "diet": ["Oats", "Nuts", "Fatty fish", "Olive oil", "Avoid trans fats and saturated fats"],
            "workout": ["Aerobic exercise (running, brisk walking)", "Resistance training", "Active lifestyle"]
        },
        {
            "name": "Vitamin D Deficiency",
            "description": "A common condition that occurs when you do not have enough vitamin D in your body.",
            "symptoms": ["bone pain", "muscle weakness", "fatigue", "mood changes"],
            "precautions": ["Sun exposure", "Eat vitamin D rich foods", "Supplementation if necessary"],
            "medications": ["Vitamin D3 supplements"],
            "diet": ["Fatty fish", "Egg yolks", "Fortified milk/cereals", "Mushrooms"],
            "workout": ["Outdoor activity to get sun", "Weight-bearing exercises for bone health"]
        },
        {
            "name": "Acne",
            "description": "A skin condition that occurs when hair follicles become plugged with oil and dead skin cells.",
            "symptoms": ["pimples", "blackheads", "whiteheads", "red bumps", "cysts"],
            "precautions": ["Wash face 2x daily", "Don't pick or squeeze", "Use non-comedogenic products", "Manage stress"],
            "medications": ["Benzoyl peroxide", "Salicylic acid", "Retinoids", "Antibiotics (topical/oral)"],
            "diet": ["Low glycemic diet", "Probiotics", "Stay hydrated", "Avoid excessive dairy/sugar"],
            "workout": ["Shower after exercise", "Wipe sweat gently", "Keep hair off face"]
        },
        {
            "name": "Eczema",
            "description": "A condition that makes your skin red and itchy. It's common in children but can occur at any age.",
            "symptoms": ["dry skin", "itching", "red to brownish-gray patches", "small bumps"],
            "precautions": ["Moisturize 2x daily", "Identify triggers", "Short, warm baths", "Soft fabrics"],
            "medications": ["Corticosteroid creams", "Antihistamines", "Calceneurin inhibitors"],
            "diet": ["Anti-inflammatory foods", "Probiotics", "Avoid personal food triggers (e.g., dairy, nuts)"],
            "workout": ["Wear loose cotton clothing", "Moisturize before/after", "Keep sweat off skin"]
        },
        {
            "name": "Psoriasis",
            "description": "A skin disease that causes a rash with itchy, scaly patches, most commonly on the knees, elbows, trunk and scalp.",
            "symptoms": ["red patches with silver scales", "dry cracked skin", "itching/burning", "thickened nails"],
            "precautions": ["Use moisturizers", "Brief sun exposure", "Avoid skin injuries", "Manage stress"],
            "medications": ["Topical steroids", "Vitamin D analogues", "Retinoids", "Biologics"],
            "diet": ["Anti-inflammatory diet", "Omega-3s", "Avoid alcohol", "Maintain healthy weight"],
            "workout": ["Swimming", "Yoga", "Moderate exercise", "Be gentle with joints"]
        },
        {
            "name": "Hives (Urticaria)",
            "description": "Red, itchy welts that result from a skin reaction. They can be triggered by many situations and substances.",
            "symptoms": ["batches of red/skin-colored welts", "itching", "swelling (angioedema)"],
            "precautions": ["Avoid known triggers", "Wear loose clothing", "Apply cool compresses", "Avoid hot showers"],
            "medications": ["Antihistamines (Loratadine/Cetirizine)", "Corticosteroids", "Epinephrine (for emergencies)"],
            "diet": ["Low histamine diet", "Identify food triggers", "Stay hydrated"],
            "workout": ["Avoid intense exercise during flare-ups", "Stay cool", "Wear loose gear"]
        },
        {
            "name": "Gout",
            "description": "A complex form of arthritis characterized by sudden, severe attacks of pain, swelling, redness and tenderness in the joints.",
            "symptoms": ["intense joint pain", "lingering discomfort", "inflammation/redness", "limited range of motion"],
            "precautions": ["Limit alcohol (especially beer)", "Drink plenty of water", "Maintain healthy weight", "Avoid high-purine foods"],
            "medications": ["NSAIDs", "Colchicine", "Corticosteroids", "Allopurinol"],
            "diet": ["Low purine foods", "Berries/Cherries", "Low-fat dairy", "Avoid red meat/shellfish"],
            "workout": ["Low-impact (swimming, cycling) during remission", "Avoid exercise during acute flares"]
        },
        {
            "name": "Sciatica",
            "description": "Pain that radiates along the path of the sciatic nerve, which branches from your lower back through your hips and buttocks and down each leg.",
            "symptoms": ["pain from lower back to leg", "numbness", "tingling", "weakness"],
            "precautions": ["Maintain good posture", "Use ergonomic chairs", "Proper lifting techniques", "Regular stretching"],
            "medications": ["Pain relievers", "Anti-inflammatories", "Muscle relaxants", "Gabapentin"],
            "diet": ["Anti-inflammatory foods", "Magnesium", "Vitamin B12", "Hydration"],
            "workout": ["Core strengthening", "Hamstring stretches", "Walking", "Yoga for sciatica"]
        },
        {
            "name": "Muscle Strain",
            "description": "An injury to a muscle or a tendon — the fibrous tissue that connects muscles to bones. Minor injuries involve overstretching.",
            "symptoms": ["pain/tenderness", "redness/bruising", "limited motion", "muscle spasms", "swelling"],
            "precautions": ["Warm up before activity", "Proper equipment", "Don't overtrain", "Cool down"],
            "medications": ["Ibuprofen", "Acetaminophen", "Topical analgesics"],
            "diet": ["High protein for repair", "Vitamin C", "Zinc", "Magnesium", "Hydration"],
            "workout": ["RICE protocol (Rest, Ice, Compression, Elevation)", "Gentle range of motion after 48h"]
        },
        {
            "name": "Hypothyroidism",
            "description": "A condition in which your thyroid gland doesn't produce enough of certain crucial hormones.",
            "symptoms": ["fatigue", "weight gain", "cold sensitivity", "dry skin", "constipation"],
            "precautions": ["Take meds on empty stomach", "Regular blood tests", "Maintain sleep schedule"],
            "medications": ["Levothyroxine (Synthroid)"],
            "diet": ["Iodized salt", "Selenium-rich foods (Brazil nuts)", "Zinc", "Avoid goitrogens if raw/excessive"],
            "workout": ["Aerobic exercise", "Strength training", "Walking", "Listen to energy levels"]
        },
        {
            "name": "Vitamin B12 Deficiency",
            "description": "A condition where the body does not have enough healthy red blood cells due to lack of vitamin B12.",
            "symptoms": ["fatigue", "breathlessness", "numbness in hands/feet", "poor balance", "memory issues"],
            "precautions": ["Check levels regularly", "Dietary sources (for non-vegans)", "Supplements for vegans"],
            "medications": ["B12 injections", "Oral B12 supplements"],
            "diet": ["Meat, fish, eggs, dairy", "Fortified yeast/cereals", "Avoid excessive alcohol"],
            "workout": ["Gentle activity", "Focus on balance exercises", "Avoid overexertion until levels normalize"]
        },
        {
            "name": "Acidity (Heartburn)",
            "description": "A burning feeling in the chest caused by stomach acid travelling up towards the throat.",
            "symptoms": ["burning chest pain", "bitter taste", "difficulty swallowing", "coughing"],
            "precautions": ["Eat small meals", "Don't eat before bed", "Lose weight if needed", "Elevate head of bed"],
            "medications": ["Antacids", "Gaviscon", "Rantidine"],
            "diet": ["Banana", "Melon", "Cold milk", "Avoid chocolate, caffeine, spicy food"],
            "workout": ["Wait after meals", "Walking", "Avoid intense core work"]
        },
        {
            "name": "Chikungunya",
            "description": "A viral disease transmitted to humans by infected mosquitoes. It causes fever and severe joint pain.",
            "symptoms": ["fever", "joint pain", "muscle pain", "headache", "nausea", "fatigue", "rash"],
            "precautions": ["Mosquito protection", "Nets/Repellents", "Wear long sleeves", "Drain standing water"],
            "medications": ["Paracetamol", "Hydration", "Avoid Aspirin/NSAIDS initially"],
            "diet": ["Liquid diet", "Fresh juices", "Probiotics", "Warm water"],
            "workout": ["Absolute rest", "Gentle stretching only after joint pain subsides"]
        },
        {
            "name": "Fungal Infection",
            "description": "Common skin infections like athlete's foot, jock itch, and ringworm caused by fungi.",
            "symptoms": ["redness", "itching", "scaling", "blisters"],
            "precautions": ["Keep skin dry", "Wash hands", "Don't share towels", "Wear breathable fabrics"],
            "medications": ["Antifungal creams (Clotrimazole)", "Oral antifungals (Fluconazole)"],
            "diet": ["Low sugar", "Garlic", "Coconut oil", "Probiotics"],
            "workout": ["Dry off immediately after sweating", "Wear moisture-wicking gear"]
        },
        {
            "name": "Anxiety",
            "description": "Feeling of unease, such as worry or fear, that can be mild or severe.",
            "symptoms": ["nervousness", "impending doom", "increased heart rate", "sweating", "trembling"],
            "precautions": ["Breathe slowly", "Limit triggers", "Talk to someone", "Routine"],
            "medications": ["Anxiolytics", "Antidepressants"],
            "diet": ["Magnesium", "Green tea", "Complex carbs", "Avoid caffeine"],
            "workout": ["Running", "Yoga", "Deep breathing exercises"]
        },
        {
            "name": "Morning Sickness",
            "description": "Nausea and vomiting that occurs during pregnancy, usually in the first trimester.",
            "symptoms": ["nausea", "vomiting", "aversion to certain smells", "fatigue"],
            "precautions": ["Eat small frequent meals", "Drink fluids between meals", "Get plenty of rest"],
            "medications": ["Pyridoxine (Vitamin B6)", "Doxylamine", "Anti-nausea meds (if severe)"],
            "diet": ["Ginger", "Dry crackers", "Plain toast", "Avoid greasy/spicy foods"],
            "workout": ["Gentle walking", "Prenatal yoga", "Avoid strenuous activity if feeling weak"]
        }
    ]

    for d in diseases_data:
        update_csv('description.csv', [d['name'], d['description']])
        prec = d['precautions'] + [""] * (4 - len(d['precautions']))
        update_csv('precautions.csv', [d['name']] + prec[:4])
        update_csv('medications.csv', [d['name'], json.dumps(d['medications'])])
        update_csv('diets.csv', [d['name'], json.dumps(d['diet'])])
        update_csv('workout.csv', [d['name'], json.dumps(d['workout'])])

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
    add_diseases_batch_2()
    print("Added second batch of 20 diseases.")
