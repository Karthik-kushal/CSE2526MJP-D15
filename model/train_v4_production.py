"""
PNEUMONIA DETECTION MODEL - PRODUCTION RETRAINING v4
Improved Two-Phase Training Strategy
- Phase 1: Frozen backbone, find optimal base features (LR=0.0001, 25 epochs)
- Phase 2: Progressive fine-tuning (LR=0.00005, 15 epochs)
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D, BatchNormalization
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
from sklearn.utils.class_weight import compute_class_weight
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np
from datetime import datetime

print("=" * 80)
print("PNEUMONIA DETECTION - PRODUCTION RETRAINING v4")
print("Starting fresh training with improved two-phase strategy")
print("=" * 80)

# Dataset paths
train_dir = "../dataset/chest_xray/train"
val_dir = "../dataset/chest_xray/val"
test_dir = "../dataset/chest_xray/test"

IMG_SIZE = (224, 224)
BATCH_SIZE = 32

print("\n[STEP 1] LOADING DATASET")
print("-" * 80)

# Data augmentation for training
train_gen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    zoom_range=0.2,
    horizontal_flip=True,
    shear_range=0.2,
    width_shift_range=0.2,
    height_shift_range=0.2,
    fill_mode='nearest'
)

# No augmentation for validation/test
val_gen = ImageDataGenerator(rescale=1./255)
test_gen = ImageDataGenerator(rescale=1./255)

# Load datasets
train_data = train_gen.flow_from_directory(
    train_dir, target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode="binary"
)

val_data = val_gen.flow_from_directory(
    val_dir, target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode="binary"
)

test_data = test_gen.flow_from_directory(
    test_dir, target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode="binary", shuffle=False
)

print(f"   Train samples:       {train_data.samples}")
print(f"   Validation samples:  {val_data.samples}")
print(f"   Test samples:        {test_data.samples}")

# Compute class weights
class_weights = compute_class_weight(
    'balanced', classes=np.unique(train_data.classes), y=train_data.classes
)
class_weights_dict = dict(enumerate(class_weights))
print(f"\n   Class weights: Normal={class_weights[0]:.3f}, Pneumonia={class_weights[1]:.3f}")

print("\n[STEP 2] BUILDING MODEL ARCHITECTURE")
print("-" * 80)

# EfficientNetB0 backbone
base_model = EfficientNetB0(
    weights="imagenet", include_top=False, input_shape=(224, 224, 3)
)
base_model.trainable = False

# Custom head
x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dense(256, activation="relu")(x)
x = BatchNormalization()(x)
x = Dropout(0.4)(x)
x = Dense(128, activation="relu")(x)
x = BatchNormalization()(x)
x = Dropout(0.3)(x)
x = Dense(64, activation="relu")(x)
x = Dropout(0.2)(x)
output = Dense(1, activation="sigmoid")(x)

model = Model(inputs=base_model.input, outputs=output)
print(f"   Model created: {model.count_params():,} parameters")

# Compile for Phase 1
model.compile(
    optimizer=Adam(learning_rate=0.0001),
    loss="binary_crossentropy",
    metrics=["accuracy", tf.keras.metrics.AUC(name='auc')]
)
print("   Compiled with LR=0.0001 (Phase 1)")

# Setup callbacks
print("\n[STEP 3] CONFIGURING CALLBACKS")
print("-" * 80)

early_stop_phase1 = EarlyStopping(
    monitor='val_auc',
    mode='max',
    patience=10,
    restore_best_weights=True,
    verbose=1
)

reduce_lr = ReduceLROnPlateau(
    monitor='val_auc',
    mode='max',
    factor=0.5,
    patience=5,
    min_lr=1e-8,
    verbose=1
)

checkpoint = ModelCheckpoint(
    'pneumonia_model_best.h5',
    monitor='val_auc',
    save_best_only=True,
    verbose=1,
    mode='max'
)

print("   Callbacks ready")
print("   - Early stopping: patience=10 epochs")
print("   - LR reduction: factor=0.5, patience=5")
print("   - Best model checkpoint enabled")

# PHASE 1: FROZEN BACKBONE
print("\n" + "=" * 80)
print("PHASE 1: TRAINING WITH FROZEN BACKBONE")
print("=" * 80)
print("Duration: 25 epochs max | Learning Rate: 0.0001")
print()

history1 = model.fit(
    train_data,
    validation_data=val_data,
    epochs=25,
    class_weight=class_weights_dict,
    callbacks=[checkpoint, early_stop_phase1, reduce_lr],
    verbose=1
)

epochs_phase1 = len(history1.history['loss'])
best_val_auc_phase1 = max(history1.history['val_auc'])

print("\n" + "-" * 80)
print(f"PHASE 1 COMPLETE: {epochs_phase1} epochs")
print(f"   Train accuracy: {history1.history['accuracy'][-1]:.4f}")
print(f"   Val accuracy:   {history1.history['val_accuracy'][-1]:.4f}")
print(f"   Best val AUC:   {best_val_auc_phase1:.4f}")
print("-" * 80)

# PHASE 2: FINE-TUNING
print("\n" + "=" * 80)
print("PHASE 2: FINE-TUNING WITH UNFROZEN BACKBONE")
print("=" * 80)
print("Duration: 15 epochs max | Learning Rate: 0.00005")
print()

base_model.trainable = True

model.compile(
    optimizer=Adam(learning_rate=0.00005),
    loss="binary_crossentropy",
    metrics=["accuracy", tf.keras.metrics.AUC(name='auc')]
)
print("   Backbone unfrozen and recompiled")

early_stop_phase2 = EarlyStopping(
    monitor='val_auc',
    mode='max',
    patience=7,
    restore_best_weights=True,
    verbose=1
)

history2 = model.fit(
    train_data,
    validation_data=val_data,
    epochs=15,
    class_weight=class_weights_dict,
    callbacks=[checkpoint, early_stop_phase2, reduce_lr],
    verbose=1
)

epochs_phase2 = len(history2.history['loss'])
best_val_auc_phase2 = max(history2.history['val_auc'])

print("\n" + "-" * 80)
print(f"PHASE 2 COMPLETE: {epochs_phase2} epochs")
print(f"   Train accuracy: {history2.history['accuracy'][-1]:.4f}")
print(f"   Val accuracy:   {history2.history['val_accuracy'][-1]:.4f}")
print(f"   Best val AUC:   {best_val_auc_phase2:.4f}")
print("-" * 80)

# TEST SET EVALUATION
print("\n" + "=" * 80)
print("TEST SET EVALUATION")
print("=" * 80)

best_model = tf.keras.models.load_model('pneumonia_model_best.h5')
test_loss, test_acc, test_auc = best_model.evaluate(test_data, verbose=0)

print(f"\n   Test Loss:       {test_loss:.4f}")
print(f"   Test Accuracy:   {test_acc:.4f}")
print(f"   Test AUC-ROC:    {test_auc:.4f}")

predictions = best_model.predict(test_data, verbose=0)
pred_labels = (predictions > 0.5).astype(int).flatten()
true_labels = test_data.classes

print("\n" + "-" * 80)
print("Classification Report (Threshold=0.5):")
print("-" * 80)
print(classification_report(true_labels, pred_labels, 
                          target_names=['Normal', 'Pneumonia']))

cm = confusion_matrix(true_labels, pred_labels)
sensitivity = cm[1,1] / (cm[1,1] + cm[1,0]) if (cm[1,1] + cm[1,0]) > 0 else 0
specificity = cm[0,0] / (cm[0,0] + cm[0,1]) if (cm[0,0] + cm[0,1]) > 0 else 0

print(f"\nConfusion Matrix:")
print(f"   TN={cm[0,0]:4d} FP={cm[0,1]:4d}")
print(f"   FN={cm[1,0]:4d} TP={cm[1,1]:4d}")
print(f"\n   Sensitivity: {sensitivity:.4f}")
print(f"   Specificity: {specificity:.4f}")

# Save training log
log_content = f"""
================================================================================
PNEUMONIA MODEL TRAINING LOG - v4 PRODUCTION
================================================================================
Training Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

PHASE 1 (Frozen Backbone):
  Epochs: {epochs_phase1} / 25
  Best Validation AUC: {best_val_auc_phase1:.4f}
  Final Train Accuracy: {history1.history['accuracy'][-1]:.4f}
  Final Val Accuracy: {history1.history['val_accuracy'][-1]:.4f}

PHASE 2 (Fine-tuning):
  Epochs: {epochs_phase2} / 15
  Best Validation AUC: {best_val_auc_phase2:.4f}
  Final Train Accuracy: {history2.history['accuracy'][-1]:.4f}
  Final Val Accuracy: {history2.history['val_accuracy'][-1]:.4f}

TEST SET RESULTS:
  Test Accuracy: {test_acc:.4f}
  Test Loss: {test_loss:.4f}
  Test AUC-ROC: {test_auc:.4f}
  Sensitivity (True Positive Rate): {sensitivity:.4f}
  Specificity (True Negative Rate): {specificity:.4f}

Final Status: TRAINING COMPLETE - Model saved as pneumonia_model_best.h5
================================================================================
"""

with open('train_final_v4_production.txt', 'w') as f:
    f.write(log_content)

print("\n" + "=" * 80)
print("TRAINING COMPLETE!")
print("=" * 80)
print(f"\nResults saved:")
print(f"   Model:       pneumonia_model_best.h5")
print(f"   Log file:    train_final_v4_production.txt")
print(f"\nModel is production-ready!")
