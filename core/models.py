import os

# Caminhos para os modelos (relativos à raiz do projeto quando executado com -m core.webcam_recog)
MP_MODEL_PATH = "models/gesture_recognizer.task" 
CUSTOM_MODEL_PATH = "models/gesture_model.joblib"
ENCODER_PATH = "models/label_encoder.joblib"

def check_models():
    """Verifica se os arquivos de modelo existem."""
    paths = [MP_MODEL_PATH, CUSTOM_MODEL_PATH, ENCODER_PATH]
    return all(os.path.exists(p) for p in paths)
