import pandas as pd
from pathlib import Path
from sklearn.metrics import classification_report, confusion_matrix

BASE = Path(r"C:\Users\swapn\Desktop\returns-forensics-engine")

# Load classified output
classified = pd.read_csv(BASE / "00_data/processed/classified_returns.csv")

# Load ground truth labels
ground_truth = pd.read_csv(BASE / "02_labels/labeled_validation_set.csv")

# Merge on review_id
val = ground_truth.merge(
    classified[['review_id','assigned_class']],
    on='review_id',
    how='left',
    suffixes=('_true','_pred')
)

print(f"Validation set: {len(ground_truth)} rows")
print(f"Matched: {val['assigned_class_pred'].notna().sum()} rows")
print(f"Unmatched: {val['assigned_class_pred'].isna().sum()} rows")

val = val.dropna(subset=['assigned_class_pred'])

classes = ['NO_RETURN_SIGNAL','WRONG_ITEM','TRANSIT_DAMAGE',
           'PRODUCT_DEFECT','SPEC_MISMATCH','BUYER_REMORSE']

print("\n=== CLASSIFICATION REPORT ===")
print(classification_report(
    val['assigned_class_true'],
    val['assigned_class_pred'],
    labels=classes,
    zero_division=0
))

print("\n=== CONFUSION MATRIX ===")
cm = confusion_matrix(
    val['assigned_class_true'],
    val['assigned_class_pred'],
    labels=classes
)
cm_df = pd.DataFrame(cm, index=classes, columns=classes)
print(cm_df)

print("\n=== OVERALL ACCURACY ===")
accuracy = (val['assigned_class_true'] == val['assigned_class_pred']).mean()
print(f"Accuracy: {accuracy*100:.1f}%")