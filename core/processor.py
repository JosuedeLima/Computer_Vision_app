import cv2
import mediapipe as mp
import numpy as np
import joblib
from core.models import MP_MODEL_PATH, CUSTOM_MODEL_PATH, ENCODER_PATH

class GestureRecognizerProcessor:
    def __init__(self, running_mode=mp.tasks.vision.RunningMode.VIDEO):
        self.running_mode = running_mode
        self._load_models()
        self._init_mediapipe()
        self._init_drawing_utils()

    def _load_models(self):
        print("--- Carregando modelos customizados ---")
        self.clf = joblib.load(CUSTOM_MODEL_PATH)
        self.label_encoder = joblib.load(ENCODER_PATH)

    def _init_mediapipe(self):
        BaseOptions = mp.tasks.BaseOptions
        GestureRecognizer = mp.tasks.vision.GestureRecognizer
        GestureRecognizerOptions = mp.tasks.vision.GestureRecognizerOptions

        options = GestureRecognizerOptions(
            base_options=BaseOptions(model_asset_path=MP_MODEL_PATH),
            running_mode=self.running_mode,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.recognizer = GestureRecognizer.create_from_options(options)

    def _init_drawing_utils(self):
        self.mp_hands = mp.tasks.vision.HandLandmarksConnections
        self.mp_drawing = mp.tasks.vision.drawing_utils
        self.mp_drawing_styles = mp.tasks.vision.drawing_styles

    def process_frame(self, frame: np.ndarray, draw_landmarks: bool = True, timestamp_ms: int = None) -> tuple:
        """Processa uma imagem e retorna a imagem com desenhos e uma lista de labels."""
        # Cria uma cópia para não alterar o original
        processed_frame = frame.copy()
        
        # Inverte horizontalmente (efeito espelho)
        processed_frame = cv2.flip(processed_frame, 1)
        
        # Converte para RGB para o MediaPipe
        rgb_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        if timestamp_ms is None:
            timestamp_ms = int(cv2.getTickCount() / cv2.getTickFrequency() * 1000)
            
        # Extrai landmarks usando MediaPipe
        if self.running_mode == mp.tasks.vision.RunningMode.VIDEO:
            recognition_result = self.recognizer.recognize_for_video(mp_image, timestamp_ms)
        else:
            recognition_result = self.recognizer.recognize(mp_image)

        labels = []
        gestures = []

        if recognition_result.hand_landmarks:
            for i, hand_landmarks in enumerate(recognition_result.hand_landmarks):
                # 1. Desenha os landmarks
                if draw_landmarks:
                    self.mp_drawing.draw_landmarks(
                        processed_frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing_styles.get_default_hand_landmarks_style(),
                        self.mp_drawing_styles.get_default_hand_connections_style())

                # 2. Prepara dados para o modelo customizado
                hand_label = recognition_result.handedness[i][0].category_name
                handedness_val = 0 if hand_label == 'Left' else 1
                
                landmarks_array = [handedness_val]
                for lm in hand_landmarks:
                    landmarks_array.extend([lm.x, lm.y, lm.z])
                
                # Converte para o formato esperado pelo sklearn
                features = np.array(landmarks_array).reshape(1, -1)
                
                # Predição do modelo customizado
                prediction_idx = self.clf.predict(features)[0]
                prediction_prob = np.max(self.clf.predict_proba(features))
                gesture_name = self.label_encoder.inverse_transform([prediction_idx])[0]
                gestures.append(gesture_name)

                # 3. Coleta o resultado
                hand_text = "Mão Esquerda" if hand_label == 'Left' else "Mão Direita"
                display_text = f"{hand_text}: {gesture_name} ({prediction_prob:.2f})"
                labels.append(display_text)

        match_image = None
        if len(gestures) == 2 and gestures[0] == gestures[1]:
            match_image = f"{gestures[0].lower().replace(' ', '')}.png"

        return processed_frame, labels, match_image

    def close(self):
        """Libera recursos."""
        self.recognizer.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
