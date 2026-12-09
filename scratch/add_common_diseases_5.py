import csv
import os
import json

def update_csv(filename, row):
    if os.path.exists(filename):
        with open(filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)

def add_batch_5():
    diseases = [
        "Sunburn", "Heat Stroke", "Motion Sickness", "Seasonal Allergies", "Hives",
        "Eczema", "Acne", "Dandruff", "Athlete's Foot", "Jock Itch",
        "Ringworm", "Nail Fungus", "Cold Sores", "Canker Sores", "Gingivitis",
        "Toothache", "Earwax Buildup", "Dry Eyes", "Stye", "Pink Eye"
    ]
    
    descriptions = [
        "Red, painful, itchy skin that feels hot to the touch, caused by overexposure to ultraviolet (UV) radiation from the sun.",
        "A life-threatening condition caused by your body overheating, usually as a result of prolonged exposure to or physical exertion in high temperatures.",
        "A common condition caused by repeated motion from a vehicle or any other movement that disturbs the inner ear.",
        "An allergic reaction to pollen, dust mites, or other substances that occur at certain times of the year.",
        "Red, itchy welts that result from a skin reaction to allergens, heat, or stress.",
        "A condition that makes your skin red and itchy, common in children but can occur at any age.",
        "A skin condition that occurs when hair follicles become plugged with oil and dead skin cells.",
        "A common condition that causes the skin on the scalp to flake.",
        "A fungal infection that usually begins between the toes, common in people whose feet have become very sweaty while confined within tightfitting shoes.",
        "A fungal infection that causes a red and itchy rash in warm and moist areas of the body, often the groin and inner thighs.",
        "A highly contagious fungal infection of the skin or scalp.",
        "A condition that begins as a white or yellow spot under the tip of your fingernail or toenail.",
        "Small, fluid-filled blisters on or around the lips, caused by the herpes simplex virus.",
        "Small, shallow lesions that develop on the soft tissues in your mouth or at the base of your gums.",
        "A common and mild form of gum disease (periodontal disease) that causes irritation, redness, and swelling (inflammation) of your gingiva.",
        "Pain in or around a tooth, which may be caused by tooth decay, infection, or gum disease.",
        "A buildup of earwax that can block the ear canal and cause hearing loss or discomfort.",
        "A common condition that occurs when your tears aren't able to provide adequate lubrication for your eyes.",
        "A red, painful lump near the edge of your eyelid that may look like a boil or a pimple.",
        "An inflammation or infection of the transparent membrane (conjunctiva) that lines your eyelid and covers the white part of your eyeball."
    ]
    
    precautions = [
        ["Apply cool compresses", "Use aloe vera gel", "Stay hydrated", "Avoid further sun exposure"],
        ["Move to a cool place", "Drink cool water", "Apply cool cloths", "Seek emergency medical help"],
        ["Look at the horizon", "Sit in the front seat", "Avoid heavy meals before travel", "Use over-the-counter medication"],
        ["Keep windows closed", "Wash hands after being outdoors", "Use air purifiers", "Avoid known triggers"],
        ["Avoid scratching", "Use cool compresses", "Wear loose clothing", "Identify and avoid triggers"],
        ["Moisturize skin twice a day", "Identify and avoid triggers", "Take shorter baths", "Use gentle soaps"],
        ["Wash face twice a day", "Avoid touching the face", "Use non-comedogenic products", "Don't pop pimples"],
        ["Use anti-dandruff shampoo", "Wash hair regularly", "Manage stress", "Avoid harsh hair products"],
        ["Keep feet dry", "Change socks regularly", "Wear breathable shoes", "Don't go barefoot in public areas"],
        ["Keep the area clean and dry", "Change underwear daily", "Avoid tight clothing", "Don't share personal items"],
        ["Keep skin clean and dry", "Avoid sharing clothes or towels", "Wash hands frequently", "Avoid scratching"],
        ["Keep nails short and clean", "Use antifungal creams", "Wear breathable footwear", "Avoid sharing nail clippers"],
        ["Avoid touching the sores", "Don't share utensils or lip balm", "Wash hands frequently", "Apply antiviral creams"],
        ["Rinse mouth with salt water", "Avoid spicy or acidic foods", "Use soft toothbrush", "Apply topical pastes"],
        ["Brush twice a day", "Floss daily", "Use antiseptic mouthwash", "Regular dental checkups"],
        ["Rinse with warm salt water", "Apply cold compress to cheek", "Use over-the-counter pain relievers", "See a dentist"],
        ["Use ear drops to soften wax", "Don't use cotton swabs", "See a doctor for removal", "Avoid inserting objects in ear"],
        ["Use artificial tears", "Blink more often", "Avoid smoke and wind", "Take breaks from screens"],
        ["Apply warm compress", "Don't squeeze the stye", "Avoid wearing eye makeup", "Keep eyelids clean"],
        ["Don't touch your eyes", "Wash hands frequently", "Use clean towels", "Avoid wearing contact lenses"]
    ]
    
    medications = [
        ["Ibuprofen", "Acetaminophen", "Hydrocortisone cream", "Aloe Vera"],
        ["Intravenous fluids", "Electrolyte solutions", "Fever reducers (if directed)"],
        ["Dramamine", "Bonine", "Scopolamine patch", "Promethazine"],
        ["Loratadine", "Cetirizine", "Fluticasone spray", "Diphenhydramine"],
        ["Diphenhydramine", "Cetirizine", "Hydrocortisone cream", "Prednisone (severe)"],
        ["Corticosteroid creams", "Tacrolimus ointment", "Antihistamines", "Antibiotics (if infected)"],
        ["Benzoyl peroxide", "Salicylic acid", "Adapalene", "Clindamycin"],
        ["Zinc pyrithione shampoo", "Ketoconazole shampoo", "Selenium sulfide", "Coal tar"],
        ["Clotrimazole", "Terbinafine", "Miconazole", "Tolnaftate"],
        ["Clotrimazole", "Miconazole", "Terbinafine", "Ketoconazole"],
        ["Clotrimazole", "Terbinafine", "Miconazole", "Oral antifungals (severe)"],
        ["Terbinafine", "Itraconazole", "Ciclopirox nail lacquer", "Amorolfine"],
        ["Acyclovir", "Valacyclovir", "Docosanol", "Penciclovir"],
        ["Benzocaine", "Fluocinonide", "Hydrogen peroxide rinses", "Dexamethasone elixir"],
        ["Chlorhexidine mouthwash", "Fluoride toothpaste", "Antibiotics (if severe)"],
        ["Ibuprofen", "Acetaminophen", "Benzocaine gel", "Amoxicillin (if infected)"],
        ["Carbamide peroxide", "Mineral oil", "Baby oil", "Glycerin"],
        ["Artificial tears", "Cyclosporine drops", "Lifitegrast", "Omega-3 supplements"],
        ["Erythromycin ointment", "Diclofenac drops", "Warm compresses"],
        ["Ciprofloxacin drops", "Ofloxacin drops", "Polymyxin B/Trimethoprim", "Artificial tears"]
    ]
    
    diets = [
        ["Water", "Coconut water", "Watermelon", "Cucumber"],
        ["Water", "Sports drinks", "Broth", "Fruit juices"],
        ["Ginger tea", "Crackers", "Plain toast", "Peppermint tea"],
        ["Honey", "Vitamin C rich foods", "Turmeric", "Fatty fish"],
        ["Quercetin-rich foods (apples, onions)", "Omega-3 fats", "Probiotics"],
        ["Anti-inflammatory foods", "Fatty fish", "Probiotics", "Avoid dairy/sugar"],
        ["Low-glycemic foods", "Zinc-rich foods", "Vitamin A", "Avoid high-sugar foods"],
        ["Zinc-rich foods", "Omega-3 fatty acids", "Vitamin B6", "Probiotics"],
        ["Garlic", "Probiotics", "Yogurt", "Low-sugar foods"],
        ["Probiotics", "Garlic", "Yogurt", "Anti-fungal foods"],
        ["Probiotics", "Garlic", "Coconut oil", "Vitamin E"],
        ["Probiotics", "Iron-rich foods", "Biotin-rich foods", "Calcium"],
        ["L-lysine rich foods", "Vitamin C", "Zinc", "Avoid arginine-rich foods"],
        ["Yogurt", "Milk", "Soft fruits", "Avoid spicy/acidic foods"],
        ["Crunchy vegetables", "Dairy products", "Green tea", "Avoid sugary snacks"],
        ["Soft foods", "Yogurt", "Mashed potatoes", "Avoid hard/crunchy foods"],
        ["Healthy fats", "Omega-3 fatty acids", "Vitamin C", "Magnesium"],
        ["Omega-3 fatty acids", "Vitamin A", "Lutein-rich foods", "Water"],
        ["Vitamin A", "Vitamin C", "Leafy greens", "Eggs"],
        ["Vitamin C", "Vitamin A", "Zinc", "Probiotics"]
    ]
    
    workouts = [
        ["Rest", "Gentle stretching", "Avoid strenuous activity"],
        ["Complete rest", "Avoid heat", "Slowly return to activity"],
        ["Rest during episodes", "Deep breathing exercises", "Yoga"],
        ["Low-intensity indoor exercise", "Yoga", "Swimming"],
        ["Gentle yoga", "Walking", "Avoid sweat-heavy workouts"],
        ["Low-sweat exercises", "Swimming (if chlorine doesn't irritate)", "Yoga"],
        ["Low-sweat activities", "Shower immediately after", "Swimming"],
        ["Scalp massage", "Yoga", "Regular washing post-workout"],
        ["Avoid public gym showers", "Keep feet dry", "Change shoes after"],
        ["Wear loose workout gear", "Shower immediately after", "Keep area dry"],
        ["Avoid contact sports", "Wipe down gym equipment", "Wash gym clothes"],
        ["Wear moisture-wicking socks", "Clean feet after workout"],
        ["Maintain low stress", "Yoga", "Avoid sharing gym gear"],
        ["Gentle activity", "Avoid heavy mouth breathing if painful"],
        ["Normal exercise", "Hydrate well"],
        ["Gentle activity", "Avoid high impact if throbbing"],
        ["Normal exercise", "Avoid swimming if ear is painful"],
        ["Rest eyes from screens", "Blink exercises"],
        ["Avoid swimming", "Clean sweat away from eyes"],
        ["Avoid swimming", "Avoid group classes to prevent spread"]
    ]

    symptoms_list = [
        ["itching", "skin_rash", "burning_micturition"], # Sunburn
        ["high_fever", "headache", "nausea", "vomiting", "dizziness", "fatigue"], # Heat Stroke
        ["nausea", "vomiting", "dizziness"], # Motion Sickness
        ["continuous_sneezing", "shivering", "watering_from_eyes"], # Seasonal Allergies
        ["skin_rash", "itching", "nodal_skin_eruptions"], # Hives
        ["skin_rash", "itching", "silver_like_dusting"], # Eczema
        ["pus_filled_pimples", "blackheads", "scurring"], # Acne
        ["itching", "skin_rash"], # Dandruff
        ["itching", "skin_rash", "burning_micturition"], # Athlete's Foot (proxy for burning)
        ["itching", "skin_rash"], # Jock Itch
        ["itching", "skin_rash", "nodal_skin_eruptions"], # Ringworm
        ["yellowing_of_eyes", "nausea"], # Nail Fungus (proxy for discoloration)
        ["skin_rash", "itching"], # Cold Sores
        ["stomach_pain", "loss_of_appetite"], # Canker Sores (proxy for mouth pain/eating)
        ["swelling_joints", "stiff_neck"], # Gingivitis (proxy for swelling/inflammation)
        ["stomach_pain", "headache"], # Toothache (proxy)
        ["dizziness", "headache"], # Earwax
        ["watering_from_eyes", "visual_disturbances"], # Dry Eyes
        ["watering_from_eyes", "headache"], # Stye
        ["watering_from_eyes", "redness_of_eyes", "visual_disturbances"] # Pink Eye
    ]

    for i in range(len(diseases)):
        d = diseases[i]
        update_csv('description.csv', [d, descriptions[i]])
        p = precautions[i]
        update_csv('precautions.csv', [d, p[0], p[1], p[2], p[3]])
        update_csv('medications.csv', [d, json.dumps(medications[i])])
        update_csv('diets.csv', [d, json.dumps(diets[i])])
        update_csv('workout.csv', [d, json.dumps(workouts[i])])

    if os.path.exists('Diseases_and_Symptoms_dataset.csv'):
        with open('Diseases_and_Symptoms_dataset.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)
        
        for i in range(len(diseases)):
            d = diseases[i]
            new_row = [0] * len(header)
            new_row[0] = d
            symptoms_low = [s.lower() for s in symptoms_list[i]]
            for j, col in enumerate(header):
                if col.lower() in symptoms_low:
                    new_row[j] = 1
            update_csv('Diseases_and_Symptoms_dataset.csv', new_row)

    print(f"Successfully added {len(diseases)} diseases in Batch 5.")

if __name__ == "__main__":
    add_batch_5()
