"""
AI Image Classification Module
Uses TensorFlow MobileNetV2 for real-time issue categorization
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TensorFlow warnings

try:
    from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input, decode_predictions
    from tensorflow.keras.preprocessing import image
    import numpy as np
    
    # Load pre-trained model
    model = MobileNetV2(weights="imagenet")
    AI_ENABLED = True
except ImportError:
    AI_ENABLED = False
    print("⚠️ TensorFlow not installed. AI classification disabled.")


def classify_issue(img_path):
    """
    Classify an issue image using MobileNetV2
    
    Args:
        img_path: Path to the image file
        
    Returns:
        str: Predicted label/category
    """
    if not AI_ENABLED:
        return "Unknown"
    
    try:
        # Load and preprocess image
        img = image.load_img(img_path, target_size=(224, 224))
        x = preprocess_input(
            np.expand_dims(image.img_to_array(img), axis=0)
        )
        
        # Make prediction
        preds = model.predict(x, verbose=0)
        predicted_label = decode_predictions(preds, top=1)[0][0][1]
        
        # Map predictions to issue categories
        category_map = {
            'accident': ['car', 'crash', 'traffic', 'collision'],
            'crime': ['person', 'weapon', 'robbery', 'assault'],
            'waste': ['garbage', 'trash', 'dump', 'pollution'],
            'animal': ['dog', 'cat', 'tiger', 'animal'],
            'infrastructure': ['road', 'pothole', 'bridge', 'construction'],
        }
        
        # Check if prediction matches any category
        for category, keywords in category_map.items():
            if any(keyword in predicted_label.lower() for keyword in keywords):
                return category
                
        return predicted_label
    except Exception as e:
        print(f"❌ AI Classification Error: {e}")
        return "Unknown"


def get_confidence_score(img_path):
    """Get confidence score for the prediction"""
    if not AI_ENABLED:
        return 0.0
    
    try:
        img = image.load_img(img_path, target_size=(224, 224))
        x = preprocess_input(
            np.expand_dims(image.img_to_array(img), axis=0)
        )
        preds = model.predict(x, verbose=0)
        confidence = float(np.max(preds))
        return round(confidence, 4)
    except Exception as e:
        print(f"❌ Confidence Score Error: {e}")
        return 0.0
