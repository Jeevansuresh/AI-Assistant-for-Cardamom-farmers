import torch
from torchvision import transforms
from PIL import Image
import timm

# --- CONFIGURATION ---
MODEL_PATH = r"models/cardamom_disease_model.pth"
NUM_CLASSES = 3
CLASS_NAMES = ['Blight1000', 'Healthy_1000', 'Phylosticta_LS_1000']

# --- MODEL LOADING ---
# 1. Re-create the model architecture
model = timm.create_model('tf_efficientnetv2_s.in1k', pretrained=False, num_classes=NUM_CLASSES)
# 2. Load the saved weights
model.load_state_dict(torch.load(MODEL_PATH, map_location=torch.device('cpu')))
# 3. Set the model to evaluation mode
model.eval()

# 4. Define the image transformations
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

def get_prediction(image_path: str) -> str:
    """Loads an image, processes it, and returns the model's prediction."""
    try:
        img = Image.open(image_path).convert('RGB')
        img_tensor = transform(img)
        img_tensor = img_tensor.unsqueeze(0)

        with torch.no_grad():
            outputs = model(img_tensor)
            _, predicted_idx = torch.max(outputs, 1)

        # We return the clean name, e.g., "Blight" from "Blight1000"
        predicted_class = CLASS_NAMES[predicted_idx.item()].split('_')[0]
        return predicted_class

    except Exception as e:
        print(f"Error during prediction: {e}")
        return "Error in processing image."