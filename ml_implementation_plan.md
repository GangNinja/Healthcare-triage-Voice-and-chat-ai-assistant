# Machine Learning Model Implementation & Comparison Plan

To satisfy your AIML project requirements, we will implement a pipeline to train multiple models, compare their accuracy, and integrate the best one into your voice agent.

## 1. The 4 Models We Will Compare

Because your data maps specific symptoms to specific diseases, this is a **Multiclass Classification** problem. We will evaluate these 4 classic machine learning models:

### A. Naive Bayes (Multinomial or Gaussian)
*   **How it works:** It calculates the probability of each disease given the presence of specific symptoms based on Bayes' theorem.
*   **Why use it:** It is famously fast and highly effective for medical diagnosis and symptom-checking because it assumes each symptom contributes independently to the probability of a disease.

### B. Decision Tree Classifier
*   **How it works:** It acts like a flowchart. It asks a series of Yes/No questions based on features (e.g., "Does the patient have a fever?", "Do they have a rash?") until it reaches a final disease diagnosis.
*   **Why use it:** Extremely easy to understand and explain to your teacher. You can actually print out the visual "tree" to show exactly how the AI made its decision.

### C. Random Forest Classifier
*   **How it works:** It builds dozens or hundreds of Decision Trees simultaneously and has them "vote" on the final diagnosis.
*   **Why use it:** It fixes the main problem of Decision Trees (overfitting). It is usually the most accurate model for tabular data like yours.

### D. Support Vector Machine (SVM)
*   **How it works:** It plots all your symptom data points in an N-dimensional space and tries to draw the widest possible boundaries (hyperplanes) between different disease categories.
*   **Why use it:** Highly accurate, especially when you have many features (symptoms) but a relatively small number of training examples.

---

## 2. How We Will Compare Them (The Metrics)

To prove to your teacher which model is best, we won't just guess; we will calculate standard AIML metrics using `scikit-learn`:

1.  **Accuracy Score:** Out of 100 patients, how many did the model diagnose correctly?
2.  **Precision & Recall:** If the model says a patient has Malaria, how often is it right? And out of all actual Malaria cases, how many did it catch?
3.  **F1-Score:** The harmonic mean of Precision and Recall (best overall metric).
4.  **Confusion Matrix:** A heat-map chart showing exactly where the models get confused (e.g., confusing a common cold with the flu). **Teachers love this visualization.**

---

## 3. Step-by-Step Implementation Plan

Here is exactly how we will build this into your project:

### Step 1: Data Preprocessing (The most important step)
We cannot feed text like "fever and cough" directly into these models. 
*   We will write a script to take your dataset.
*   We will extract every unique symptom (e.g., 132 unique symptoms).
*   We will create a massive table using **One-Hot Encoding**. Every row is a disease, and the columns are symptoms (1 if the symptom is present, 0 if it is not).

### Step 2: Training & Evaluation Script (`train_models.py`)
*   We will write a dedicated Python script that splits your data into Training Data (80%) and Testing Data (20%).
*   It will train all 4 models on the 80%.
*   It will test them on the 20% and generate a comparison report (Accuracy scores, Confusion Matrices).

### Step 3: Selecting the Best Model
*   Based on the output of Step 2, we pick the winner (likely Random Forest).
*   The script will save the winning model to your hard drive as a `.pkl` file using the `joblib` library.

### Step 4: Integrating with the Voice Agent (`main.py`)
*   We will update your `/voice/process` endpoint.
*   When a user speaks, instead of doing our old vector search, we will extract their symptoms, format them into the 1s and 0s array, and ask our saved `.pkl` model for the diagnosis.
*   We pass the model's prediction to the Twilio voice to speak to the patient!
