"""
Check current model accuracy on test set
"""

import tensorflow as tf
import numpy as np
from pathlib import Path
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

# Load the model (use best model if available, falls back to main model)
print("Loading model...")
best_model_path = 'model/pneumonia_model_best.h5'
main_model_path = 'model/pneumonia_model.h5'
model_path = best_model_path if Path(best_model_path).exists() else main_model_path
print(f"Loading from: {model_path}")
model = tf.keras.models.load_model(model_path)

# Prepare test data
test_dir = "dataset/chest_xray/test"
IMG_SIZE = (224, 224)
BATCH_SIZE = 32

test_gen = ImageDataGenerator(rescale=1./255)

test_data = test_gen.flow_from_directory(
    test_dir,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="binary",
    shuffle=False
)

print(f"\nTesting model on sufficient batches...")
print("=" * 70)

# Get predictions
predictions = []
true_labels = []

for x_batch, y_batch in test_data:
    preds = model.predict(x_batch, verbose=0)
    predictions.extend(preds.flatten())
    true_labels.extend(y_batch)
    
    if len(predictions) >= len(test_data) * BATCH_SIZE:
        break

# Convert to binary predictions with optimized threshold
predictions = np.array(predictions)
true_labels = np.array(true_labels)

# Use optimized threshold instead of default 0.5
# Higher threshold reduces false positives (normal cases flagged as pneumonia)
OPTIMAL_THRESHOLD = 0.75  # Can adjust between 0.6-0.85 for better balance
binary_preds = (predictions > OPTIMAL_THRESHOLD).astype(int)

print(f"\n[Using threshold: {OPTIMAL_THRESHOLD}]")
print(f"Prediction statistics:")

# Calculate metrics
accuracy = np.mean(binary_preds == true_labels)
auc_score = roc_auc_score(true_labels, predictions)

print(f"\nMODEL PERFORMANCE:")
print(f"   Accuracy: {accuracy:.2%}")
print(f"   AUC Score: {auc_score:.4f}")

print(f"\nCLASSIFICATION REPORT:")
print(classification_report(true_labels, binary_preds, target_names=['NORMAL', 'PNEUMONIA']))

print(f"\nCONFUSION MATRIX:")
cm = confusion_matrix(true_labels, binary_preds)
print(f"   True Negatives (NORMAL correctly identified):     {cm[0, 0]}")
print(f"   False Positives (NORMAL misclassified):           {cm[0, 1]}")
print(f"   False Negatives (PNEUMONIA misclassified):        {cm[1, 0]}")
print(f"   True Positives (PNEUMONIA correctly identified):  {cm[1, 1]}")

print("\n" + "=" * 70)
if accuracy > 0.95:
    print("Model is performing very well!")
elif accuracy > 0.90:
    print("Model is good, minimal retraining needed")
elif accuracy > 0.85:
    print("Model is okay but could be improved")
else:
    print("Model needs retraining - low accuracy")
