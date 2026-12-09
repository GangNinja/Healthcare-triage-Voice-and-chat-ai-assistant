import pandas as pd
import numpy as np
import os
import time
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
import joblib

def main():
    print("Loading dataset...")
    dataset_path = r"e:\health_voice_agent\disease_call\Diseases_and_Symptoms_dataset.csv"
    output_dir = r"e:\health_voice_agent\disease_call\model_comparison_results"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    df = pd.read_csv(dataset_path)
    
    # Use 35000 rows to ensure fast execution but enough data to prevent overfitting
    if len(df) > 35000:
        print(f"Dataset has {len(df)} rows. Sampling 35000 rows for robust training...")
        df = df.sample(n=35000, random_state=42)

    X = df.drop(columns=['diseases'])
    y = df['diseases']

    print(f"Total features (symptoms): {X.shape[1]}")
    print(f"Total unique diseases in sample: {len(y.unique())}")

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    models = {
        "Naive Bayes": GaussianNB(),
        "Decision Tree": DecisionTreeClassifier(random_state=42, max_depth=50), # Prevent infinite depth overfitting
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, max_depth=50),
        "SVM (Linear)": LinearSVC(random_state=42, max_iter=1000) 
    }

    test_accuracies = {}
    train_accuracies = {}
    report_lines = ["# Model Evaluation & Overfitting Report\n"]

    print("\n--- Training Models ---")
    for name, model in models.items():
        print(f"\nTraining {name}...")
        start_time = time.time()
        
        # Fit model
        model.fit(X_train, y_train)
        
        # Predict on Train Set (To check for Underfitting)
        y_train_pred = model.predict(X_train)
        train_acc = accuracy_score(y_train, y_train_pred)
        train_accuracies[name] = train_acc
        
        # Predict on Test Set (To check for Overfitting / Generalization)
        y_test_pred = model.predict(X_test)
        test_acc = accuracy_score(y_test, y_test_pred)
        test_accuracies[name] = test_acc
        
        time_taken = time.time() - start_time
        
        # Overfit / Underfit Analysis
        status = "Genuine (Well-Fitted)"
        if train_acc - test_acc > 0.15:
            status = "Overfitting (Memorized training data, failed on test data)"
        elif train_acc < 0.60 and test_acc < 0.60:
            status = "Underfitting (Model is too simple to learn the patterns)"

        log = f"**{name}**\n- Training Accuracy: {train_acc*100:.2f}%\n- Testing Accuracy: {test_acc*100:.2f}%\n- Status: {status}\n- Time Taken: {time_taken:.2f}s\n"
        print(log)
        report_lines.append(log)

        # Generate Confusion Matrix image (Top 10 Diseases)
        top_diseases = y_test.value_counts().index[:10]
        mask = y_test.isin(top_diseases)
        y_test_sub = y_test[mask]
        y_pred_sub = pd.Series(y_test_pred)[mask.reset_index(drop=True)].values if isinstance(y_test_pred, np.ndarray) else y_test_pred[mask]
        
        cm = confusion_matrix(y_test_sub, y_pred_sub, labels=top_diseases.tolist())
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=top_diseases.tolist(), yticklabels=top_diseases.tolist())
        plt.title(f'Confusion Matrix - {name} (Top 10 Diseases)')
        plt.ylabel('Actual Disease')
        plt.xlabel('Predicted Disease')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'{name.replace(" ", "_")}_confusion_matrix.png'))
        plt.close()

    # Save Report
    with open(os.path.join(output_dir, "overfitting_analysis_report.md"), "w") as f:
        f.writelines("\n".join(report_lines))

    # Generate Accuracy Comparison Bar Chart
    plt.figure(figsize=(12, 6))
    x = np.arange(len(models))
    width = 0.35
    
    plt.bar(x - width/2, train_accuracies.values(), width, label='Train Accuracy', color='lightblue')
    plt.bar(x + width/2, test_accuracies.values(), width, label='Test Accuracy', color='salmon')
    
    plt.ylabel('Accuracy')
    plt.title('Training vs Testing Accuracy (Overfitting Check)')
    plt.xticks(x, models.keys())
    plt.legend()
    plt.ylim(0, 1.1)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'Accuracy_Overfitting_Check.png'))
    plt.close()

    # Save Best Model based on Test Accuracy
    best_model_name = max(test_accuracies, key=test_accuracies.get)
    best_model = models[best_model_name]
    model_path = os.path.join(r"e:\health_voice_agent\disease_call", 'best_disease_classifier.pkl')
    joblib.dump(best_model, model_path)
    
    print(f"\nBest Model selected: {best_model_name} with {test_accuracies[best_model_name]*100:.2f}% Test accuracy.")
    print(f"Saved best model to {model_path}")
    print(f"Saved all images and reports to {output_dir}")

if __name__ == "__main__":
    main()
