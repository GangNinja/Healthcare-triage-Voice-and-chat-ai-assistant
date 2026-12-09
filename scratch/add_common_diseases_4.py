import csv
import os
import json

def update_csv(filename, row):
    if os.path.exists(filename):
        with open(filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)

def add_diseases_batch_4():
    diseases_data = [
        {
            "name": "Vertigo",
            "description": "A sensation of feeling off balance. You might feel like you or the world around you is spinning.",
            "symptoms": ["spinning sensation", "loss of balance", "nausea", "vomiting", "headache"],
            "precautions": ["Move slowly", "Sit down immediately", "Avoid bright lights", "Stay hydrated"],
            "medications": ["Meclizine", "Diazepam", "Anti-nausea meds"],
            "diet": ["Low salt", "Avoid caffeine and alcohol", "Stay hydrated", "Ginger"],
            "workout": ["Vestibular rehabilitation exercises (Epley maneuver)", "Gentle balance training"]
        },
        {
            "name": "Motion Sickness",
            "description": "A conflict between what your eyes see and what your inner ears feel, often during travel.",
            "symptoms": ["nausea", "dizziness", "vomiting", "sweating", "pale skin"],
            "precautions": ["Look at the horizon", "Don't read while moving", "Get fresh air", "Choose seat with least motion"],
            "medications": ["Dimenhydrinate (Dramamine)", "Scopolamine patches", "Promethazine"],
            "diet": ["Ginger", "Dry crackers", "Peppermint", "Avoid heavy meals before travel"],
            "workout": ["N/A - Rest during symptoms"]
        },
        {
            "name": "Heat Rash",
            "description": "Also known as prickly heat, it develops when sweat ducts become clogged and sweat is trapped under the skin.",
            "symptoms": ["small red bumps", "itchy/prickly sensation", "mild swelling"],
            "precautions": ["Stay cool", "Wear loose cotton clothing", "Bathe in cool water", "Avoid thick lotions"],
            "medications": ["Calamine lotion", "Hydrocortisone cream (mild)", "Anhydrous lanolin"],
            "diet": ["Cooling foods (cucumber, watermelon)", "Hydration"],
            "workout": ["Avoid exercise in heat", "Stay in air conditioning until rash clears"]
        },
        {
            "name": "Heat Exhaustion",
            "description": "Body's response to an excessive loss of water and salt, usually through excessive sweating.",
            "symptoms": ["heavy sweating", "rapid pulse", "dizziness", "fatigue", "nausea", "muscle cramps"],
            "precautions": ["Get out of the heat", "Drink fluids", "Apply cool wet cloths", "Loosen clothing"],
            "medications": ["ORS", "Electrolyte replacement"],
            "diet": ["Water", "Coconut water", "Light snacks", "Avoid caffeine"],
            "workout": ["Stop all activity", "Rest in cool environment for at least 24-48 hours"]
        },
        {
            "name": "Sleep Apnea",
            "description": "A potentially serious sleep disorder in which breathing repeatedly stops and starts.",
            "symptoms": ["loud snoring", "episodes of stopped breathing", "gasping for air", "morning headache", "daytime sleepiness"],
            "precautions": ["Sleep on your side", "Avoid alcohol before bed", "Lose weight if needed", "Use CPAP machine if prescribed"],
            "medications": ["N/A - Primarily device/lifestyle managed"],
            "diet": ["Healthy weight management diet", "Avoid large meals late"],
            "workout": ["Regular aerobic exercise", "Weight loss exercises"]
        },
        {
            "name": "Snoring",
            "description": "The hoarse or harsh sound that occurs when air flows past relaxed tissues in your throat, causing the tissues to vibrate.",
            "symptoms": ["noisy breathing during sleep", "daytime sleepiness", "sore throat in morning"],
            "precautions": ["Sleep on side", "Raise head of bed", "Avoid alcohol", "Nasal strips"],
            "medications": ["Nasal sprays (if caused by congestion)"],
            "diet": ["Avoid dairy before bed (may increase mucus)", "Weight management"],
            "workout": ["Throat and tongue exercises", "Regular cardio"]
        },
        {
            "name": "Restless Legs Syndrome",
            "description": "A condition that causes an uncontrollable urge to move your legs, usually because of an uncomfortable sensation.",
            "symptoms": ["urge to move legs", "sensations worsen during rest", "nighttime leg twitching"],
            "precautions": ["Maintain regular sleep", "Leg massages", "Warm baths", "Check iron levels"],
            "medications": ["Dopamine agonists", "Gabapentin", "Iron supplements"],
            "diet": ["Iron-rich foods", "Magnesium", "Avoid caffeine and nicotine"],
            "workout": ["Moderate regular exercise", "Leg stretches", "Yoga"]
        },
        {
            "name": "Chronic Fatigue Syndrome",
            "description": "A complicated disorder characterized by extreme fatigue that lasts for at least six months and can't be fully explained by an underlying medical condition.",
            "symptoms": ["extreme fatigue", "problems with memory/focus", "sore throat", "headache", "unrefreshing sleep"],
            "precautions": ["Pace yourself", "Maintain sleep hygiene", "Manage stress", "Avoid overexertion"],
            "medications": ["Antidepressants", "Pain relievers", "Meds for sleep"],
            "diet": ["Balanced, anti-inflammatory diet", "Frequent small meals", "Hydration"],
            "workout": ["Graded Exercise Therapy (GET) - start very slowly", "Gentle stretching"]
        },
        {
            "name": "Fibromyalgia",
            "description": "A disorder characterized by widespread musculoskeletal pain accompanied by fatigue, sleep, memory and mood issues.",
            "symptoms": ["widespread pain", "fatigue", "cognitive difficulties (fibro fog)", "tender points"],
            "precautions": ["Get regular sleep", "Manage stress", "Exercise regularly (low impact)", "Limit caffeine"],
            "medications": ["Pain relievers", "Antidepressants (Duloxetine)", "Anti-seizure drugs (Pregabalin)"],
            "diet": ["Whole foods diet", "Omega-3s", "Avoid processed foods", "Vitamin D"],
            "workout": ["Swimming", "Yoga", "Tai Chi", "Walking"]
        },
        {
            "name": "Gallstones",
            "description": "Hardened deposits of digestive fluid that can form in your gallbladder.",
            "symptoms": ["sudden pain in upper right abdomen", "back pain between shoulder blades", "nausea", "vomiting"],
            "precautions": ["Maintain healthy weight", "Don't skip meals", "Lose weight slowly", "Eat more fiber"],
            "medications": ["Meds to dissolve stones (rarely effective)", "Surgery (Cholesystectomy)"],
            "diet": ["Low-fat diet", "High fiber", "Fruits and veggies", "Avoid fried/greasy foods"],
            "workout": ["Regular activity to maintain weight", "Avoid intense core work during attacks"]
        },
        {
            "name": "Appendicitis",
            "description": "Inflammation of the appendix, a finger-shaped pouch that projects from your colon on the lower right side of your abdomen.",
            "symptoms": ["sudden pain in lower right abdomen", "pain that worsens with coughing/walking", "nausea", "fever", "loss of appetite"],
            "precautions": ["Seek immediate medical help", "Don't take laxatives or antacids", "Don't eat or drink if symptoms severe"],
            "medications": ["Antibiotics (pre-surgery)", "Surgery (Appendectomy)"],
            "diet": ["NPO (Nothing by mouth) during acute phase", "Liquid diet after surgery"],
            "workout": ["Absolute rest", "No physical activity until cleared post-surgery"]
        },
        {
            "name": "Diverticulitis",
            "description": "Infection or inflammation of pouches that can form in your intestines (diverticula).",
            "symptoms": ["severe abdominal pain (usually left side)", "fever", "nausea", "change in bowel habits"],
            "precautions": ["Eat high-fiber diet (when not in flare)", "Drink fluids", "Regular exercise"],
            "medications": ["Antibiotics", "Pain relievers (Acetaminophen)"],
            "diet": ["Clear liquid diet during flare", "Low fiber then gradually high fiber", "Avoid nuts/seeds (controversial)"],
            "workout": ["Rest during flare-ups", "Regular walking for bowel health"]
        },
        {
            "name": "Hernia",
            "description": "A condition in which part of an organ or tissue protrudes through an abnormal opening in the containing wall.",
            "symptoms": ["bulge in affected area", "pain or discomfort", "heaviness in abdomen", "pain when lifting"],
            "precautions": ["Avoid heavy lifting", "Maintain healthy weight", "Prevent constipation", "Use proper form"],
            "medications": ["N/A - Usually requires surgical repair"],
            "diet": ["High fiber (to prevent straining)", "Hydration"],
            "workout": ["Light walking", "Avoid abdominal strain", "Post-op physical therapy"]
        },
        {
            "name": "Varicose Veins",
            "description": "Gnarled, enlarged veins, most commonly appearing in the legs and feet.",
            "symptoms": ["veins that are dark purple/blue", "veins that appear twisted/bulging", "achy/heavy feeling in legs", "swelling"],
            "precautions": ["Exercise", "Elevate legs", "Wear compression stockings", "Avoid long periods of sitting/standing"],
            "medications": ["N/A - Sclerotherapy or laser surgery if severe"],
            "diet": ["High fiber", "Flavonoid-rich foods (berries, grapes)", "Low salt"],
            "workout": ["Walking", "Cycling", "Leg lifts", "Avoid high-impact running"]
        },
        {
            "name": "Menstrual Cramps",
            "description": "Throbbing or cramping pains in the lower abdomen that many women have just before and during their menstrual periods.",
            "symptoms": ["throbbing pain in lower abdomen", "dull ache", "pain radiating to back/thighs", "nausea"],
            "precautions": ["Apply heat", "Get enough sleep", "Manage stress", "Avoid caffeine during period"],
            "medications": ["Ibuprofen", "Naproxen", "Antispasmodics"],
            "diet": ["Magnesium", "Ginger", "Omega-3s", "Hydration", "Avoid salty foods"],
            "workout": ["Gentle yoga", "Walking", "Light cardio can help reduce pain"]
        },
        {
            "name": "Endometriosis",
            "description": "A disorder in which tissue that normally lines the inside of your uterus grows outside your uterus.",
            "symptoms": ["painful periods", "pain with intercourse", "pain with bowel movements", "excessive bleeding", "infertility"],
            "precautions": ["Regular pelvic exams", "Apply heat", "Maintain healthy lifestyle"],
            "medications": ["Hormone therapy", "Pain relievers", "Surgery"],
            "diet": ["Anti-inflammatory diet", "High fiber", "Omega-3s", "Avoid processed foods"],
            "workout": ["Yoga", "Pelvic floor exercises", "Regular moderate exercise"]
        },
        {
            "name": "Alopecia (Hair Loss)",
            "description": "A condition that causes hair to fall out in small patches, which can be unnoticeable.",
            "symptoms": ["patchy hair loss", "thinning on scalp", "full-body hair loss (rare)"],
            "precautions": ["Be gentle with hair", "Avoid tight hairstyles", "Protect from sun", "Manage stress"],
            "medications": ["Minoxidil", "Finasteride", "Corticosteroids"],
            "diet": ["Protein", "Biotin", "Iron", "Zinc", "Vitamin D"],
            "workout": ["Normal activity", "Stress management exercises"]
        },
        {
            "name": "Dandruff",
            "description": "A common condition that causes the skin on the scalp to flake.",
            "symptoms": ["skin flakes on scalp/hair/shoulders", "itchy scalp", "scaly/crusty scalp"],
            "precautions": ["Regular shampooing", "Identify triggers", "Avoid oily hair products", "Manage stress"],
            "medications": ["Antifungal shampoos (Ketoconazole)", "Coal tar shampoos", "Salicylic acid"],
            "diet": ["Zinc", "B vitamins", "Omega-3s", "Limit sugar"],
            "workout": ["Wash hair after sweating"]
        },
        {
            "name": "Excessive Sweating (Hyperhidrosis)",
            "description": "Abnormally excessive sweating that's not necessarily related to heat or exercise.",
            "symptoms": ["frequent sweating in specific areas (palms, soles, underarms)", "sweating that interferes with daily life"],
            "precautions": ["Use clinical antiperspirants", "Wear breathable fabrics", "Change socks/shoes frequently"],
            "medications": ["Anticholinergics", "Botox injections", "Iontophoresis"],
            "diet": ["Avoid spicy foods", "Avoid caffeine", "Sage tea (may help)"],
            "workout": ["Moisture-wicking gear", "Hydration", "Shower immediately after"]
        },
        {
            "name": "Dry Eyes",
            "description": "A condition in which your eyes don't produce enough tears to lubricate the eye.",
            "symptoms": ["stinging/burning", "scratchy sensation", "redness", "sensitivity to light", "blurred vision"],
            "precautions": ["Use artificial tears", "Take breaks from screens", "Avoid smoke", "Use a humidifier"],
            "medications": ["Cyclosporine drops", "Steroid drops (short term)", "Punctal plugs"],
            "diet": ["Omega-3 fatty acids (Fish oil)", "Stay hydrated", "Vitamin A"],
            "workout": ["Wear wrap-around sunglasses during outdoor activities"]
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
    add_diseases_batch_4()
    print("Added fourth batch of 20 diseases.")
