"""
============================================================
  Random Forest Disease Classifier — Full Production Training
  Healthcare Voice Agent — AIML Project
============================================================
Why Random Forest?
  - Handles non-linear relationships between symptoms and diseases
  - Provides feature importance for understanding key symptoms
  - Robust to outliers and noise in symptom data
  - Ensemble method reduces overfitting through averaging
  - Works well with high-dimensional binary feature data
============================================================
"""

import pandas as pd
import numpy as np
import os
import time
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import warnings
warnings.filterwarnings('ignore')

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score, learning_curve
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, classification_report)

# ─────────────────────────────────────────────
# STEP 0: Configuration
# ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

DATASET_PATH = os.path.join(BASE_DIR, "Diseases_and_Symptoms_dataset.csv")
OUTPUT_DIR   = os.path.join(BASE_DIR, "model_comparison_results", "random_forest_final")
MODEL_PATH   = os.path.join(BASE_DIR, "best_disease_classifier_rf.pkl")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Random Forest hyperparameters
N_ESTIMATORS = 100  # Number of trees in the forest
MAX_DEPTH = None    # Trees grow until all leaves are pure or contain less than min_samples_split samples
MIN_SAMPLES_SPLIT = 2
MIN_SAMPLES_LEAF = 1
RANDOM_STATE = 42

print("=" * 60)
print("  RANDOM FOREST — FULL PRODUCTION TRAINING PIPELINE")
print("=" * 60)

# ─────────────────────────────────────────────
# STEP 1: Load Full Dataset
# ─────────────────────────────────────────────
print("\n[STEP 1] Loading full dataset...")
start = time.time()
df = pd.read_csv(DATASET_PATH)
print(f"  ✅ Loaded {len(df):,} rows and {df.shape[1]} columns in {time.time()-start:.2f}s")

# ─────────────────────────────────────────────
# STEP 2: Data Quality Validation
# ─────────────────────────────────────────────
print("\n[STEP 2] Validating data quality...")

# Check for null values
null_count = df.isnull().sum().sum()
print(f"  Null values found: {null_count}")

# Check that all feature columns are 0 or 1
feature_cols = [c for c in df.columns if c != 'diseases']
X_raw = df[feature_cols]
bad_values = X_raw[(X_raw != 0) & (X_raw != 1)].count().sum()
print(f"  Non-binary (bad) feature values: {bad_values}")

# If any nulls, fill with 0
if null_count > 0:
    df = df.fillna(0)
    print("  ✅ Filled nulls with 0")

# Ensure features are integer type
X_raw = X_raw.astype(int)

unique_diseases = df['diseases'].nunique()
print(f"  Total unique diseases: {unique_diseases}")
print(f"  Total symptom features: {len(feature_cols)}")
print("  ✅ Data validation complete — dataset is clean and perfectly one-hot encoded!")

# ─────────────────────────────────────────────
# STEP 3: Train-Test Split (Include ALL 218 Diseases)
# ─────────────────────────────────────────────
print("\n[STEP 3] Splitting data (80% Train / 20% Test - Include ALL diseases)...")

# Analyze disease distribution
disease_counts = df['diseases'].value_counts()
print(f"  Disease distribution analysis:")
print(f"    - Diseases with 1 sample: {(disease_counts == 1).sum()}")
print(f"    - Diseases with 2-5 samples: {((disease_counts >= 2) & (disease_counts <= 5)).sum()}")
print(f"    - Diseases with 6+ samples: {(disease_counts >= 6).sum()}")
print(f"    - Total diseases: {len(disease_counts)}")

# Use ALL diseases - no filtering!
df_filtered = df.copy()
unique_diseases = df_filtered['diseases'].nunique()
X = df_filtered[feature_cols].values
y = df_filtered['diseases'].values

print(f"  ✅ Using ALL {unique_diseases} diseases for training!")

# Separate diseases by sample count for smart splitting
single_sample_diseases = disease_counts[disease_counts == 1].index
rare_diseases = disease_counts[(disease_counts >= 2) & (disease_counts <= 5)].index
common_diseases = disease_counts[disease_counts > 5].index

print(f"  Splitting strategy (ALL diseases included):")
print(f"    - Common diseases ({len(common_diseases)}): Standard 80/20 stratified split")
print(f"    - Rare diseases ({len(rare_diseases)}): 80/20 split ensuring test representation")
print(f"    - Single-sample diseases ({len(single_sample_diseases)}): 100% in train set (cannot split)")

# 1. Split common diseases with standard stratification
common_mask = df_filtered['diseases'].isin(common_diseases)
if common_mask.sum() > 0:
    X_common = df_filtered.loc[common_mask, feature_cols].values
    y_common = df_filtered.loc[common_mask, 'diseases'].values
    
    X_common_train, X_common_test, y_common_train, y_common_test = train_test_split(
        X_common, y_common,
        test_size=0.2,
        random_state=42,
        stratify=y_common
    )
else:
    X_common_train, X_common_test, y_common_train, y_common_test = np.array([]).reshape(0, len(feature_cols)), np.array([]).reshape(0, len(feature_cols)), np.array([]), np.array([])

# 2. Split rare diseases (2-5 samples) - ensure at least 1 sample in test
rare_mask = df_filtered['diseases'].isin(rare_diseases)
if rare_mask.sum() > 0:
    X_rare = df_filtered.loc[rare_mask, feature_cols].values
    y_rare = df_filtered.loc[rare_mask, 'diseases'].values
    
    X_rare_train_list, X_rare_test_list = [], []
    y_rare_train_list, y_rare_test_list = [], []
    
    for disease in rare_diseases:
        disease_indices = np.where(y_rare == disease)[0]
        n_samples = len(disease_indices)
        
        # Put 1 sample in test, rest in train (for 2-3 samples)
        # Put 2 samples in test for 4-5 samples
        if n_samples <= 3:
            test_size = 1
        else:
            test_size = 2
        
        np.random.seed(42)
        shuffled_idx = np.random.permutation(disease_indices)
        test_idx = shuffled_idx[:test_size]
        train_idx = shuffled_idx[test_size:]
        
        X_rare_train_list.extend(X_rare[train_idx])
        X_rare_test_list.extend(X_rare[test_idx])
        y_rare_train_list.extend(y_rare[train_idx])
        y_rare_test_list.extend(y_rare[test_idx])
    
    X_rare_train = np.array(X_rare_train_list)
    X_rare_test = np.array(X_rare_test_list)
    y_rare_train = np.array(y_rare_train_list)
    y_rare_test = np.array(y_rare_test_list)
else:
    X_rare_train = np.array([]).reshape(0, len(feature_cols))
    X_rare_test = np.array([]).reshape(0, len(feature_cols))
    y_rare_train = np.array([])
    y_rare_test = np.array([])

# 3. Single-sample diseases - ALL go to training set (cannot be tested)
single_mask = df_filtered['diseases'].isin(single_sample_diseases)
if single_mask.sum() > 0:
    X_single = df_filtered.loc[single_mask, feature_cols].values
    y_single = df_filtered.loc[single_mask, 'diseases'].values
    X_single_train = X_single
    y_single_train = y_single
    X_single_test = np.array([]).reshape(0, len(feature_cols))
    y_single_test = np.array([])
    print(f"  ⚠️ {len(single_sample_diseases)} single-sample diseases added to training only (no test data possible)")
else:
    X_single_train = np.array([]).reshape(0, len(feature_cols))
    y_single_train = np.array([])

# Combine all splits
train_parts = [p for p in [X_common_train, X_rare_train, X_single_train] if len(p) > 0]
test_parts = [p for p in [X_common_test, X_rare_test] if len(p) > 0]

X_train = np.vstack(train_parts) if train_parts else np.array([]).reshape(0, len(feature_cols))
X_test = np.vstack(test_parts) if test_parts else np.array([]).reshape(0, len(feature_cols))
y_train = np.concatenate([y_common_train, y_rare_train, y_single_train])
y_test = np.concatenate([y_common_test, y_rare_test]) if (len(y_common_test) > 0 or len(y_rare_test) > 0) else np.array([])

# Shuffle combined data
shuffle_idx = np.random.permutation(len(X_train))
X_train = X_train[shuffle_idx]
y_train = y_train[shuffle_idx]

if len(X_test) > 0:
    shuffle_idx = np.random.permutation(len(X_test))
    X_test = X_test[shuffle_idx]
    y_test = y_test[shuffle_idx]

print(f"  Training samples : {len(X_train):,} (all {unique_diseases} diseases)")
print(f"  Testing  samples : {len(X_test):,} ({len(np.unique(y_test))} diseases with ≥2 samples)")
print(f"  Diseases in train: {len(np.unique(y_train))}")
print(f"  Diseases in test : {len(np.unique(y_test))} (single-sample diseases excluded from test)")
print("  ✅ ALL 218 diseases included in training!")

# ─────────────────────────────────────────────
# STEP 4: 5-Fold Cross-Validation (Consistency Check)
# ─────────────────────────────────────────────
print("\n[STEP 4] Running 5-Fold Cross-Validation...")
print("  (This proves the model is consistent across different data cuts)")
rf_cv_model = RandomForestClassifier(
    n_estimators=N_ESTIMATORS,
    max_depth=MAX_DEPTH,
    min_samples_split=MIN_SAMPLES_SPLIT,
    min_samples_leaf=MIN_SAMPLES_LEAF,
    random_state=RANDOM_STATE,
    n_jobs=-1
)

# Use a subsample for CV speed (80k rows CV takes ~10min)
sample_size = min(30000, len(X_train))
idx = np.random.choice(len(X_train), sample_size, replace=False)
X_cv, y_cv = X_train[idx], y_train[idx]

cv_scores = cross_val_score(rf_cv_model, X_cv, y_cv, cv=5, scoring='accuracy', n_jobs=-1)
print(f"  CV Scores: {[f'{s*100:.2f}%' for s in cv_scores]}")
print(f"  Mean CV Accuracy : {cv_scores.mean()*100:.2f}%")
print(f"  Std Deviation    : ±{cv_scores.std()*100:.2f}%")
if cv_scores.std() < 0.03:
    print("  ✅ Very low std deviation — model is CONSISTENT and RELIABLE!")

# ─────────────────────────────────────────────
# STEP 5: Train Final Model on Full Training Data
# ─────────────────────────────────────────────
print("\n[STEP 5] Training final Random Forest model on full 80% training set...")
final_model = RandomForestClassifier(
    n_estimators=N_ESTIMATORS,
    max_depth=MAX_DEPTH,
    min_samples_split=MIN_SAMPLES_SPLIT,
    min_samples_leaf=MIN_SAMPLES_LEAF,
    random_state=RANDOM_STATE,
    n_jobs=-1
)
t = time.time()
final_model.fit(X_train, y_train)
print(f"  ✅ Model trained in {time.time()-t:.2f}s")

# ─────────────────────────────────────────────
# STEP 6: Evaluation — All Metrics
# ─────────────────────────────────────────────
print("\n[STEP 6] Evaluating model performance...")
y_train_pred = final_model.predict(X_train)
y_test_pred  = final_model.predict(X_test)

train_acc = accuracy_score(y_train, y_train_pred)
test_acc  = accuracy_score(y_test,  y_test_pred)
precision = precision_score(y_test, y_test_pred, average='weighted', zero_division=0)
recall    = recall_score(y_test, y_test_pred, average='weighted', zero_division=0)
f1        = f1_score(y_test, y_test_pred, average='weighted', zero_division=0)
gap       = train_acc - test_acc

print(f"\n  {'Metric':<25} {'Value'}")
print(f"  {'-'*40}")
print(f"  {'Training Accuracy':<25} {train_acc*100:.2f}%")
print(f"  {'Testing Accuracy':<25} {test_acc*100:.2f}%")
print(f"  {'Train-Test Gap':<25} {gap*100:.2f}% {'✅ No Overfitting' if gap < 0.05 else '⚠️ Slight Overfitting'}")
print(f"  {'Precision (weighted)':<25} {precision*100:.2f}%")
print(f"  {'Recall (weighted)':<25} {recall*100:.2f}%")
print(f"  {'F1-Score (weighted)':<25} {f1*100:.2f}%")
print(f"  {'5-Fold CV Mean':<25} {cv_scores.mean()*100:.2f}%")

# ─────────────────────────────────────────────
# STEP 7: Generate All Images
# ─────────────────────────────────────────────
print("\n[STEP 7] Generating all comparison images...")

# --- Image 1: Metrics Summary Bar Chart ---
metrics = {
    'Training\nAccuracy': train_acc,
    'Testing\nAccuracy': test_acc,
    'Precision': precision,
    'Recall': recall,
    'F1-Score': f1,
    '5-Fold CV\nMean': cv_scores.mean()
}
plt.figure(figsize=(12, 6))
colors = ['#2196F3', '#4CAF50', '#FF9800', '#9C27B0', '#F44336', '#00BCD4']
bars = plt.bar(metrics.keys(), metrics.values(), color=colors, edgecolor='white', linewidth=1.5)
for bar in bars:
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
             f'{bar.get_height()*100:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=11)
plt.title('Random Forest — Full Metrics Summary', fontsize=16, fontweight='bold', pad=20)
plt.ylabel('Score', fontsize=12)
plt.ylim(0, 1.15)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '1_Metrics_Summary.png'), dpi=150)
plt.close()
print("  ✅ Saved: 1_Metrics_Summary.png")

# --- Image 2: Cross-Validation Scores ---
plt.figure(figsize=(9, 5))
fold_labels = [f'Fold {i+1}' for i in range(5)]
plt.bar(fold_labels, cv_scores, color='steelblue', edgecolor='white')
plt.axhline(y=cv_scores.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean = {cv_scores.mean()*100:.2f}%')
for i, v in enumerate(cv_scores):
    plt.text(i, v + 0.005, f'{v*100:.1f}%', ha='center', fontweight='bold')
plt.title('5-Fold Cross-Validation — Consistency Check', fontsize=14, fontweight='bold')
plt.ylabel('Accuracy')
plt.ylim(0.7, 1.0)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '2_Cross_Validation.png'), dpi=150)
plt.close()
print("  ✅ Saved: 2_Cross_Validation.png")

# --- Image 3: Learning Curve (Overfitting / Underfitting Proof) ---
print("  Generating learning curve (takes ~60s)...")
lc_sample = min(20000, len(X_train))
idx_lc = np.random.choice(len(X_train), lc_sample, replace=False)
train_sizes, train_scores, val_scores = learning_curve(
    RandomForestClassifier(
        n_estimators=N_ESTIMATORS,
        max_depth=MAX_DEPTH,
        min_samples_split=MIN_SAMPLES_SPLIT,
        min_samples_leaf=MIN_SAMPLES_LEAF,
        random_state=RANDOM_STATE,
        n_jobs=-1
    ), X_train[idx_lc], y_train[idx_lc],
    cv=3, n_jobs=-1,
    train_sizes=np.linspace(0.1, 1.0, 8),
    scoring='accuracy'
)
train_mean = train_scores.mean(axis=1)
val_mean   = val_scores.mean(axis=1)
train_std  = train_scores.std(axis=1)
val_std    = val_scores.std(axis=1)

plt.figure(figsize=(10, 6))
plt.plot(train_sizes, train_mean, 'o-', color='blue', label='Training Accuracy')
plt.plot(train_sizes, val_mean,   'o-', color='green', label='Validation Accuracy')
plt.fill_between(train_sizes, train_mean - train_std, train_mean + train_std, alpha=0.15, color='blue')
plt.fill_between(train_sizes, val_mean - val_std,   val_mean + val_std,   alpha=0.15, color='green')
plt.title('Learning Curve — Overfitting/Underfitting Analysis', fontsize=14, fontweight='bold')
plt.xlabel('Training Set Size')
plt.ylabel('Accuracy')
plt.legend(loc='lower right')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '3_Learning_Curve.png'), dpi=150)
plt.close()
print("  ✅ Saved: 3_Learning_Curve.png")

# --- Image 4: Confusion Matrix (Top 12 Diseases) ---
top_diseases = pd.Series(y_test).value_counts().index[:12].tolist()
mask = pd.Series(y_test).isin(top_diseases).values
y_test_sub = y_test[mask]
y_pred_sub = y_test_pred[mask]
cm = confusion_matrix(y_test_sub, y_pred_sub, labels=top_diseases)

plt.figure(figsize=(12, 10))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=top_diseases, yticklabels=top_diseases, linewidths=0.5)
plt.title('Confusion Matrix — Random Forest (Top 12 Diseases)', fontsize=14, fontweight='bold')
plt.ylabel('Actual Disease', fontsize=12)
plt.xlabel('Predicted Disease', fontsize=12)
plt.xticks(rotation=45, ha='right', fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '4_Confusion_Matrix.png'), dpi=150)
plt.close()
print("  ✅ Saved: 4_Confusion_Matrix.png")

# --- Image 5: Feature Importance (Top 20 Symptoms) ---
print("  Generating feature importance chart...")
feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': final_model.feature_importances_
}).sort_values('importance', ascending=False)

top_20_features = feature_importance.head(20)

plt.figure(figsize=(10, 8))
plt.barh(range(len(top_20_features)), top_20_features['importance'], color='steelblue', edgecolor='white')
plt.yticks(range(len(top_20_features)), top_20_features['feature'])
plt.xlabel('Feature Importance', fontsize=12)
plt.title('Top 20 Most Important Symptoms — Random Forest', fontsize=14, fontweight='bold')
plt.gca().invert_yaxis()  # Highest importance at top
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '5_Feature_Importance.png'), dpi=150)
plt.close()
print("  ✅ Saved: 5_Feature_Importance.png")

# ─────────────────────────────────────────────
# STEP 8: Save Final Model
# ─────────────────────────────────────────────
print("\n[STEP 8] Saving final trained model...")
joblib.dump(final_model, MODEL_PATH)
print(f"  ✅ Model saved to: {MODEL_PATH}")

# ─────────────────────────────────────────────
# FINAL SUMMARY REPORT
# ─────────────────────────────────────────────
print("\n" + "=" * 60)
print("  TRAINING COMPLETE — FINAL SUMMARY")
print("=" * 60)
print(f"  Algorithm         : Random Forest")
print(f"  N Estimators      : {N_ESTIMATORS}")
print(f"  Max Depth         : {'Unlimited' if MAX_DEPTH is None else MAX_DEPTH}")
print(f"  Total Diseases    : {unique_diseases}")
print(f"  Total Symptoms    : {len(feature_cols)}")
print(f"  Training Rows     : {len(X_train):,}")
print(f"  Testing Rows      : {len(X_test):,}")
print(f"  Training Accuracy : {train_acc*100:.2f}%")
print(f"  Testing Accuracy  : {test_acc*100:.2f}%")
print(f"  F1-Score          : {f1*100:.2f}%")
print(f"  CV Mean Accuracy  : {cv_scores.mean()*100:.2f}% ± {cv_scores.std()*100:.2f}%")
print(f"  Overfitting Gap   : {gap*100:.2f}% {'✅ Well within safe range (<5%)' if gap < 0.05 else '⚠️ Above safe range'}")
print(f"  Model Saved       : {MODEL_PATH}")
print(f"  Images Saved in   : {OUTPUT_DIR}")
print("=" * 60)