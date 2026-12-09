import csv
import os
import json

def update_csv(filename, row):
    if os.path.exists(filename):
        with open(filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)

def add_diseases_batch_3():
    diseases_data = [
        {
            "name": "Bronchitis",
            "description": "Inflammation of the lining of your bronchial tubes, which carry air to and from your lungs.",
            "symptoms": ["cough", "mucus (phlegm)", "fatigue", "shortness of breath", "chest discomfort"],
            "precautions": ["Avoid smoke and lung irritants", "Use a humidifier", "Wash hands", "Get plenty of rest"],
            "medications": ["Cough suppressants", "Expectorants", "Inhalers/Bronchodilators", "Antibiotics (rarely)"],
            "diet": ["Warm liquids", "Honey and lemon", "Garlic", "Ginger", "Plenty of water"],
            "workout": ["Gentle walking only", "Rest is crucial during flare-ups", "Avoid cold air"]
        },
        {
            "name": "Pneumonia",
            "description": "An infection that inflames the air sacs in one or both lungs, which may fill with fluid or pus.",
            "symptoms": ["chest pain when breathing/coughing", "cough with phlegm", "fever/chills", "shortness of breath"],
            "precautions": ["Get vaccinated", "Hand hygiene", "Don't smoke", "Rest and isolate"],
            "medications": ["Antibiotics (if bacterial)", "Antivirals (if viral)", "Fever reducers", "Cough medicine"],
            "diet": ["High protein", "Hydrating fluids", "Vitamin C rich fruits", "Warm soups"],
            "workout": ["Absolute rest until cleared by a doctor", "No exercise during recovery"]
        },
        {
            "name": "Strep Throat",
            "description": "A bacterial infection that can make your throat feel sore and scratchy.",
            "symptoms": ["throat pain", "pain when swallowing", "red/swollen tonsils", "fever", "headache"],
            "precautions": ["Wash hands", "Don't share utensils", "Replace toothbrush", "Stay home until 24h on antibiotics"],
            "medications": ["Antibiotics (Penicillin/Amoxicillin)", "Pain relievers", "Throat lozenges"],
            "diet": ["Soft foods (mashed potatoes, yogurt)", "Cool liquids", "Broths", "Avoid acidic foods"],
            "workout": ["Rest until fever is gone and you've been on antibiotics for 24 hours"]
        },
        {
            "name": "Laryngitis",
            "description": "Inflammation of your voice box (larynx) from overuse, irritation or infection.",
            "symptoms": ["hoarseness", "weak voice or loss of voice", "tickling sensation in throat", "dry throat"],
            "precautions": ["Rest your voice", "Drink plenty of fluids", "Moisturize your throat", "Don't whisper"],
            "medications": ["Corticosteroids (in some cases)", "Pain relievers", "Decongestants"],
            "diet": ["Warm herbal tea", "Honey", "Gargle salt water", "Avoid caffeine and alcohol"],
            "workout": ["Normal activity is fine, but avoid heavy breathing in dry air"]
        },
        {
            "name": "Chickenpox",
            "description": "A highly contagious viral infection causing an itchy, blister-like rash on the skin.",
            "symptoms": ["itchy rash", "fluid-filled blisters", "fever", "fatigue", "loss of appetite"],
            "precautions": ["Vaccination", "Isolation", "Trim fingernails (to prevent scratching)", "Wash hands"],
            "medications": ["Antihistamines for itching", "Calamine lotion", "Acetaminophen (Avoid Aspirin)"],
            "diet": ["Soft, bland diet", "Plenty of fluids", "Cold foods for mouth sores"],
            "workout": ["Complete rest", "Isolate until all blisters have scabbed over"]
        },
        {
            "name": "Measles",
            "description": "A highly contagious viral infection that is serious for small children but is easily preventable by a vaccine.",
            "symptoms": ["fever", "dry cough", "runny nose", "sore throat", "inflamed eyes", "skin rash"],
            "precautions": ["MMR Vaccination", "Isolation", "Hand washing", "Monitor for complications"],
            "medications": ["Fever reducers", "Vitamin A supplements", "Antibiotics (for secondary infections)"],
            "diet": ["Vitamin A rich foods", "Hydrating fluids", "Soups", "Soft foods"],
            "workout": ["Complete rest", "No physical activity during illness"]
        },
        {
            "name": "Back Pain",
            "description": "One of the most common reasons people go to the doctor or miss work, and a leading cause of disability worldwide.",
            "symptoms": ["muscle ache", "shooting/stabbing pain", "pain radiating down leg", "limited flexibility"],
            "precautions": ["Proper lifting", "Good posture", "Maintain healthy weight", "Regular exercise"],
            "medications": ["NSAIDs", "Muscle relaxants", "Topical pain relievers", "Injections (if severe)"],
            "diet": ["Anti-inflammatory foods", "Calcium and Vitamin D", "Magnesium", "Hydration"],
            "workout": ["Walking", "Gentle yoga", "Core strengthening exercises", "Stretching"]
        },
        {
            "name": "Neck Pain",
            "description": "Pain in the neck that can result from many causes, including muscle strain, ligament sprains, or nerve compression.",
            "symptoms": ["pain that worsens with head holding", "muscle tightness/spasms", "decreased ability to move head"],
            "precautions": ["Ergonomic workspace", "Proper pillow", "Frequent breaks from screens", "Avoid tucking phone"],
            "medications": ["Pain relievers", "Ice/Heat therapy", "Muscle relaxants"],
            "diet": ["Magnesium-rich foods", "Anti-inflammatory spices", "Hydration"],
            "workout": ["Neck stretches", "Shoulder rolls", "Range of motion exercises", "Avoid heavy lifting"]
        },
        {
            "name": "Ankle Sprain",
            "description": "An injury that occurs when you roll, twist or turn your ankle in an awkward way.",
            "symptoms": ["pain (especially when bearing weight)", "swelling", "bruising", "limited range of motion"],
            "precautions": ["Wear supportive shoes", "Warm up", "Balance training", "Avoid uneven surfaces"],
            "medications": ["Ibuprofen", "Acetaminophen", "Topical gels"],
            "diet": ["Protein for tissue repair", "Vitamin C", "Zinc", "Omega-3s"],
            "workout": ["RICE (Rest, Ice, Compression, Elevation)", "Ankle circles once pain subsides"]
        },
        {
            "name": "Kidney Stones",
            "description": "Hard deposits made of minerals and salts that form inside your kidneys.",
            "symptoms": ["severe pain in side/back", "pain radiating to lower abdomen", "pain during urination", "nausea"],
            "precautions": ["Drink plenty of water", "Eat fewer oxalate-rich foods", "Reduce salt and animal protein"],
            "medications": ["Pain relievers", "Alpha blockers (to help pass stone)", "Tamsulosin"],
            "diet": ["Hydration (2-3 liters/day)", "Lemon water", "Calcium-rich foods", "Avoid sodas"],
            "workout": ["Walking to help pass the stone", "Rest during severe pain episodes"]
        },
        {
            "name": "Hemorrhoids",
            "description": "Swollen veins in your anus and lower rectum, similar to varicose veins.",
            "symptoms": ["painless bleeding during bowel movements", "itching/irritation", "pain or discomfort", "swelling"],
            "precautions": ["Eat high-fiber foods", "Drink plenty of fluids", "Don't strain", "Go as soon as you feel the urge"],
            "medications": ["Topical creams (Preparation H)", "Hydrocortisone", "Witch hazel"],
            "diet": ["Whole grains", "Fruits and vegetables", "Psyllium husk", "Plenty of water"],
            "workout": ["Regular walking", "Avoid heavy weightlifting (can increase pressure)"]
        },
        {
            "name": "Mouth Ulcer",
            "description": "Small, painful sores that develop in your mouth or at the base of your gums.",
            "symptoms": ["painful sore", "swelling around sore", "problems chewing or brushing"],
            "precautions": ["Avoid spicy/acidic foods", "Use soft toothbrush", "Manage stress", "Good oral hygiene"],
            "medications": ["Topical gels (Benzocaine)", "Antimicrobial mouthwash", "Corticosteroid ointments"],
            "diet": ["Bland, soft foods", "Yogurt", "Cold liquids", "Avoid citrus and crusty bread"],
            "workout": ["Normal activity is fine"]
        },
        {
            "name": "Gingivitis",
            "description": "A common and mild form of gum disease (periodontal disease) that causes irritation, redness and swelling.",
            "symptoms": ["swollen/puffy gums", "dusky red gums", "gums that bleed easily", "bad breath"],
            "precautions": ["Brush 2x daily", "Floss daily", "Regular dental cleanings", "Stop smoking"],
            "medications": ["Antiseptic mouthwash (Chlorhexidine)", "Antibiotic gels", "Scaling and root planing"],
            "diet": ["Crunchy fruits/veggies (apples, carrots)", "Dairy products", "Leafy greens", "Avoid sugary snacks"],
            "workout": ["Normal activity is fine"]
        },
        {
            "name": "Sunburn",
            "description": "Red, painful, itchy skin that's hot to the touch. It usually appears within a few hours after too much exposure to UV light.",
            "symptoms": ["redness", "skin feels hot", "pain/tenderness", "swelling", "blisters (if severe)"],
            "precautions": ["Use sunscreen", "Seek shade", "Wear protective clothing", "Avoid tanning beds"],
            "medications": ["Aloe vera gel", "Ibuprofen", "Hydrocortisone cream"],
            "diet": ["Hydration (extra water)", "Antioxidant-rich foods", "Vitamin E foods"],
            "workout": ["Avoid exercise that causes friction on burned areas", "Keep burned skin covered"]
        },
        {
            "name": "Mumps",
            "description": "A viral infection that primarily affects the parotid glands — one of three pairs of saliva-producing (salivary) glands.",
            "symptoms": ["swollen salivary glands", "fever", "headache", "muscle aches", "fatigue", "loss of appetite"],
            "precautions": ["MMR Vaccination", "Isolation", "Hand washing", "Don't share utensils"],
            "medications": ["Fever reducers", "Pain relievers"],
            "diet": ["Soft foods", "Avoid acidic drinks (stimulate saliva)", "Plenty of fluids"],
            "workout": ["Absolute rest during acute phase"]
        },
        {
            "name": "Rubella (German Measles)",
            "description": "A contagious viral infection best known by its distinctive red rash.",
            "symptoms": ["mild fever", "headache", "stuffy nose", "red eyes", "enlarged lymph nodes", "pink rash"],
            "precautions": ["Vaccination", "Isolation (especially from pregnant women)", "Hand hygiene"],
            "medications": ["Fever reducers", "Isolation is primary management"],
            "diet": ["Healthy, hydrating diet", "Light meals", "Vitamin rich fruits"],
            "workout": ["Rest until fever and rash subside"]
        },
        {
            "name": "Tennis Elbow",
            "description": "Inflammation of the tendons that join the forearm muscles on the outside of the elbow.",
            "symptoms": ["pain on outside of elbow", "weak grip strength", "pain when lifting or gripping"],
            "precautions": ["Use proper form", "Take breaks", "Strengthening exercises", "Use a brace"],
            "medications": ["Ibuprofen", "Topical NSAIDs", "Ice therapy", "Steroid injections (last resort)"],
            "diet": ["Anti-inflammatory foods", "Omega-3s", "Vitamin C", "Collagen-rich foods"],
            "workout": ["Eccentric forearm exercises", "Stretching", "Avoid activities that cause pain"]
        },
        {
            "name": "Frozen Shoulder",
            "description": "A condition characterized by stiffness and pain in your shoulder joint.",
            "symptoms": ["pain (dull or aching)", "limited range of motion", "stiffness"],
            "precautions": ["Gentle movement", "Don't ignore initial pain", "Maintain shoulder flexibility"],
            "medications": ["NSAIDs", "Corticosteroid injections", "Shoulder manipulation"],
            "diet": ["Anti-inflammatory foods", "Hydration", "Vitamin D"],
            "workout": ["Pendulum exercises", "Towel stretches", "Cross-body stretches", "Heat before exercise"]
        },
        {
            "name": "Cystitis",
            "description": "Inflammation of the bladder, usually caused by a urinary tract infection (UTI).",
            "symptoms": ["strong urge to urinate", "burning sensation", "frequent small amounts of urine", "pelvic pressure"],
            "precautions": ["Drink plenty of water", "Wipe front to back", "Empty bladder after intercourse", "Avoid irritants"],
            "medications": ["Antibiotics (Nitrofurantoin/Trimethoprim)", "Pain relievers (Phenazopyridine)"],
            "diet": ["Water", "Cranberry juice (unsweetened)", "Avoid caffeine and spicy food"],
            "workout": ["Gentle activity, avoid high-impact or activities that irritate the pelvic area"]
        },
        {
            "name": "Halitosis (Bad Breath)",
            "description": "Persistent unpleasant breath, usually caused by bacteria in the mouth.",
            "symptoms": ["unpleasant odor", "bad taste", "dry mouth", "white coating on tongue"],
            "precautions": ["Brush/floss daily", "Clean your tongue", "Stay hydrated", "Regular dental checkups"],
            "medications": ["Antimicrobial mouthwashes", "Antibacterial toothpastes"],
            "diet": ["Water", "Crunchy veggies", "Yogurt", "Avoid garlic, onions, and sugary foods"],
            "workout": ["Normal activity, but stay hydrated to avoid dry mouth"]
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
    add_diseases_batch_3()
    print("Added third batch of 20 diseases.")
