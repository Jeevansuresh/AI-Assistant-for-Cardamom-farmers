import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
import timm
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import numpy as np

# --- CONFIGURATION ---
MODEL_PATH = r"models\cardamom_disease_model.pth"
TEST_DIR = r"models\test" # Path to your test dataset
NUM_CLASSES = 3
BATCH_SIZE = 16

# Class names in alphabetical order of folder names
CLASS_NAMES = ['Blight1000', 'Healthy_1000', 'Phylosticta_LS_1000']

# --- SETUP ---

# Device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {device}")

# 1. Re-create the model architecture
model = timm.create_model('tf_efficientnetv2_s.in1k', pretrained=False, num_classes=NUM_CLASSES)

# 2. Load the saved weights
model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
model.to(device)

# 3. Set the model to evaluation mode
model.eval()

# 4. Define the image transformations (must be same as validation)
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# 5. Load the test dataset
test_dataset = datasets.ImageFolder(TEST_DIR, transform=transform)
test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

# --- EVALUATION LOOP ---
all_labels = []
all_predictions = []

with torch.no_grad():
    for images, labels in test_loader:
        images = images.to(device)
        labels = labels.to(device)
        
        outputs = model(images)
        _, predicted = torch.max(outputs, 1)
        
        # Append batch predictions and labels to the lists
        all_predictions.extend(predicted.cpu().numpy())
        all_labels.extend(labels.cpu().numpy())

# --- CALCULATE AND PRINT METRICS ---

# Overall Accuracy
accuracy = accuracy_score(all_labels, all_predictions)
print(f"\nOverall Test Accuracy: {accuracy * 100:.2f}%\n")

# Classification Report (Precision, Recall, F1-Score)
print("Classification Report:")
report = classification_report(all_labels, all_predictions, target_names=CLASS_NAMES)
print(report)

# --- GENERATE CONFUSION MATRIX GRAPH ---
print("Generating Confusion Matrix...")
cm = confusion_matrix(all_labels, all_predictions)

plt.figure(figsize=(10, 8))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
            xticklabels=CLASS_NAMES, yticklabels=CLASS_NAMES)
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.title('Confusion Matrix')
plt.show()