import os
import warnings
# Suppress MediaPipe/Protobuf warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings('ignore', category=DeprecationWarning)
warnings.filterwarnings('ignore', message='.*GetPrototype.*')

import tensorflow
import cv2
import numpy as np
import mediapipe as mp
from deepface import DeepFace
import base64
from io import BytesIO
from PIL import Image

def get_ai():
    return {
        "tf": tensorflow,
        "cv2": cv2,
        "np": np,
        "mp": mp,
        "DeepFace": DeepFace,
        "base64": base64,
        "BytesIO": BytesIO,
        "Image": Image,
    }

def detect(request):
    try:
        ai = get_ai()
    except ImportError:
        return HttpResponse("AI modules are still installing. Please wait.")

    cv2 = ai["cv2"]
    DeepFace = ai["DeepFace"]
    np = ai["np"]

    # now safe to use


class FaceAnalyzer:
    """Lightweight face analyzer with head movement detection"""
    
    def __init__(self):
        try:
            # Initialize MediaPipe Face Mesh
            self.mp_face_mesh = mp.solutions.face_mesh
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                static_image_mode=False,     # better for video tracking
                max_num_faces=1,
                refine_landmarks=False,      # faster & stable
                min_detection_confidence=0.5
)
            
        except Exception as e:
            # If MediaPipe fails to initialize, it's likely due to protobuf issues
            print(f"Warning: MediaPipe initialization warning (can be safely ignored): {e}")
            # Continue anyway - the methods will handle the error gracefully
            self.mp_face_mesh = mp.solutions.face_mesh
            try:
                self.face_mesh = self.mp_face_mesh.FaceMesh(
                    static_image_mode=True,
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.5
                )
            except:
                self.face_mesh = None
        
        # Eye landmarks indices (MediaPipe)
        self.LEFT_EYE_TOP = 159
        self.LEFT_EYE_BOTTOM = 145
        self.RIGHT_EYE_TOP = 386
        self.RIGHT_EYE_BOTTOM = 374
        
        # Mouth landmarks indices
        self.MOUTH_TOP = 13
        self.MOUTH_BOTTOM = 14
        self.MOUTH_LEFT = 78
        self.MOUTH_RIGHT = 308
        
        # Nose tip for head orientation
        self.NOSE_TIP = 1  # landmark index for nose tip
    
    def base64_to_cv2(self, base64_string):
        try:
            if ',' in base64_string:
                base64_string = base64_string.split(',')[1]
            img_data = base64.b64decode(base64_string)
            img = Image.open(BytesIO(img_data))
            img_array = np.array(img)
            if len(img_array.shape) == 3 and img_array.shape[2] == 4:
                img_array = cv2.cvtColor(img_array, cv2.COLOR_RGBA2BGR)
            elif len(img_array.shape) == 3:
                img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            return img_array
        except Exception as e:
            print(f"Error converting base64: {e}")
            return None
    
    def get_face_quality_score(self, image):
        try:
            faces = DeepFace.extract_faces(
                img_path=image,
                detector_backend='opencv',
                enforce_detection=False
            )
            if not faces:
                return 0, None
            face = faces[0]
            confidence = face.get('confidence', 0)
            facial_area = face.get('facial_area', {})
            face_width = facial_area.get('w', 0)
            face_height = facial_area.get('h', 0)
            face_size_score = min((face_width * face_height) / 10000, 1)
            quality_score = (confidence * 0.7) + (face_size_score * 0.3)
            return quality_score, facial_area
        except Exception as e:
            print(f"Error calculating quality: {e}")
            return 0, None
    
    def detect_eye_state(self, image):
        try:
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_image)
            if not results.multi_face_landmarks:
                return None, None
            landmarks = results.multi_face_landmarks[0].landmark
            h, _ = image.shape[:2]
            
            def get_ear(top_idx, bottom_idx):
                top = landmarks[top_idx]
                bottom = landmarks[bottom_idx]
                return abs(top.y - bottom.y) * h
            
            left_ear = get_ear(self.LEFT_EYE_TOP, self.LEFT_EYE_BOTTOM)
            right_ear = get_ear(self.RIGHT_EYE_TOP, self.RIGHT_EYE_BOTTOM)
            
            EYE_THRESHOLD = 8
            return left_ear < EYE_THRESHOLD, right_ear < EYE_THRESHOLD
        except Exception as e:
            print(f"Error detecting eye state: {e}")
            return None, None
    
    def detect_mouth_state(self, image):
        try:
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_image)
            if not results.multi_face_landmarks:
                return None
            landmarks = results.multi_face_landmarks[0].landmark
            h, w = image.shape[:2]
            vertical_dist = abs(landmarks[self.MOUTH_TOP].y - landmarks[self.MOUTH_BOTTOM].y) * h
            horizontal_dist = abs(landmarks[self.MOUTH_LEFT].x - landmarks[self.MOUTH_RIGHT].x) * w
            mar = vertical_dist / horizontal_dist if horizontal_dist > 0 else 0
            return mar > 0.15
        except Exception as e:
            print(f"Error detecting mouth state: {e}")
            return None
    
    def detect_head_movement(self, image):
        """
        Simple head movement detection using nose tip relative to image center
        Returns: 'center', 'left', 'right', 'up', 'down'
        """
        try:
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_image)
            if not results.multi_face_landmarks:
                return "Unknown"
            
            landmarks = results.multi_face_landmarks[0].landmark
            h, w = image.shape[:2]
            
            nose_x = landmarks[self.NOSE_TIP].x * w
            nose_y = landmarks[self.NOSE_TIP].y * h
            center_x = w / 2
            center_y = h / 2
            
            dx = nose_x - center_x
            dy = nose_y - center_y
            
            THRESH_X = w * 0.05  # 5% of width
            THRESH_Y = h * 0.05  # 5% of height
            
            if dx > THRESH_X:
                horizontal = "Right"
            elif dx < -THRESH_X:
                horizontal = "Left"
            else:
                horizontal = "Center"
            
            if dy > THRESH_Y:
                vertical = "Down"
            elif dy < -THRESH_Y:
                vertical = "Up"
            else:
                vertical = "Center"
            
            if horizontal == "Center" and vertical == "Center":
                return "Center"
            else:
                return f"{vertical}-{horizontal}" if vertical != "Center" else horizontal
        except Exception as e:
            print(f"Error detecting head movement: {e}")
            return "Unknown"
    
    def analyze_face(self, image):
        try:
            analysis = DeepFace.analyze(
                img_path=image,
                actions=['age', 'gender', 'emotion', 'race'],
                detector_backend='opencv',
                enforce_detection=False,
                silent=True
            )
            if isinstance(analysis, list):
                analysis = analysis[0]
            return {
                'age': analysis.get('age'),
                'gender': analysis.get('dominant_gender'),
                'gender_confidence': analysis.get('gender', {}).get(
                    analysis.get('dominant_gender'), 0
                ),
                'emotion': analysis.get('dominant_emotion'),
                'emotion_confidence': analysis.get('emotion', {}).get(
                    analysis.get('dominant_emotion'), 0
                ),
                'race': analysis.get('dominant_race'),
                'race_confidence': analysis.get('race', {}).get(
                    analysis.get('dominant_race'), 0
                ),
                'all_emotions': analysis.get('emotion', {}),
                'all_races': analysis.get('race', {})
            }
        except Exception as e:
            print(f"Error in face analysis: {e}")
            return None
    
    def calculate_ear(self, top_idx, bottom_idx, landmarks, h):
        top = landmarks[top_idx]
        bottom = landmarks[bottom_idx]

        # normalized distance (no multiplication by height)
        dist = abs(top.y - bottom.y)

        return dist
    
    def calculate_mar(self, landmarks, h, w):
        """Calculate Mouth Aspect Ratio from landmarks."""
        vertical_dist = abs(landmarks[self.MOUTH_TOP].y - landmarks[self.MOUTH_BOTTOM].y) * h
        horizontal_dist = abs(landmarks[self.MOUTH_LEFT].x - landmarks[self.MOUTH_RIGHT].x) * w
        mar = vertical_dist / horizontal_dist if horizontal_dist > 0 else 0
        return mar
    
    def get_attention_metrics(self, image):
        image = cv2.resize(image, (320,240))
        """Calculate attention metrics: score (0-100), eye state, mouth state, position."""
        try:
            if self.face_mesh is None:
                return {
                    'score': 50,
                    'eyes': 'Unknown',
                    'mouth': 'Unknown',
                    'position': 'Unknown'
                }
            
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_image)
            
            if not results.multi_face_landmarks:
                return {
                    'score': 50,
                    'eyes': 'Unknown',
                    'mouth': 'Unknown',
                    'position': 'Unknown'
                }
            
            landmarks = results.multi_face_landmarks[0].landmark
            h, w = image.shape[:2]
            
            # Calculate EAR (Eye Aspect Ratio)
            left_ear = self.calculate_ear(self.LEFT_EYE_TOP, self.LEFT_EYE_BOTTOM, landmarks, h)
            right_ear = self.calculate_ear(self.RIGHT_EYE_TOP, self.RIGHT_EYE_BOTTOM, landmarks, h)
            
            # Calculate MAR (Mouth Aspect Ratio)
            mar = self.calculate_mar(landmarks, h, w)
            
            # Determine states
            EAR_THRESHOLD = 0.015
            MAR_THRESHOLD = 0.035
            
            if left_ear < EAR_THRESHOLD and right_ear < EAR_THRESHOLD:
                eyes_state = "Closed"
            else:
                eyes_state = "Open"

            mouth_state = 'Open' if mar > MAR_THRESHOLD else 'Closed'
            
            # Determine head position
            nose_x = landmarks[self.NOSE_TIP].x * w
            center_x = w / 2
            THRESH_X = w * 0.1
            
            if abs(nose_x - center_x) > THRESH_X:
                position_state = 'Away'
                position_score = 50
            else:
                position_state = 'Forward'
                position_score = 100
            
            # Calculate attention score
            eyes_score = 100 if eyes_state == 'Open' else 20
            mouth_score = 80 if mouth_state == 'Closed' else 40
            attention_score = int((eyes_score * 0.5 + mouth_score * 0.25 + position_score * 0.25))
            
            return {
                'score': attention_score,
                'eyes': eyes_state,
                'mouth': mouth_state,
                'position': position_state,
                'ear_left': left_ear,
                'ear_right': right_ear,
                'mar': mar
            }
        except Exception as e:
            # Silently return default values on error (suppress protobuf warnings)
            return {
                'score': 50,
                'eyes': 'Unknown',
                'mouth': 'Unknown',
                'position': 'Unknown'
            }
    
    def select_best_frame(self, frames_base64):
        best_score = 0
        best_frame = None
        best_index = -1
        for idx, frame_b64 in enumerate(frames_base64):
            image = self.base64_to_cv2(frame_b64)
            if image is None:
                continue
            score, _ = self.get_face_quality_score(image)
            if score > best_score:
                best_score = score
                best_frame = image
                best_index = idx
        return best_frame, best_index, best_score
    
    def full_analysis(self, frames_base64):
        if not frames_base64 or len(frames_base64) < 2:
            return {'success': False, 'error': 'Minimum 2 frames required'}
        
        best_frame, best_index, quality_score = self.select_best_frame(frames_base64)
        if best_frame is None or quality_score < 0.3:
            return {'success': False, 'error': 'No clear face detected'}
        
        face_analysis = self.analyze_face(best_frame)
        left_eye_closed, right_eye_closed = self.detect_eye_state(best_frame)
        mouth_open = self.detect_mouth_state(best_frame)
        head_movement = self.detect_head_movement(best_frame)
        
        return {
            'success': True,
            'frame_info': {
                'selected_frame_index': best_index,
                'total_frames': len(frames_base64),
                'quality_score': round(quality_score, 3)
            },
            'demographics': {
                'age': face_analysis['age'],
                'gender': face_analysis['gender'],
                'gender_confidence': round(face_analysis['gender_confidence'], 2)
            },
            'emotion': {
                'dominant': face_analysis['emotion'],
                'confidence': round(face_analysis['emotion_confidence'], 2),
                'all_emotions': {k: round(v, 2) for k, v in face_analysis['all_emotions'].items()}
            },
            'race': {
                'dominant': face_analysis['race'],
                'confidence': round(face_analysis['race_confidence'], 2),
                'all_races': {k: round(v, 2) for k, v in face_analysis['all_races'].items()}
            },
            'facial_states': {
                'left_eye_closed': left_eye_closed,
                'right_eye_closed': right_eye_closed,
                'eyes_status': self._get_eyes_status(left_eye_closed, right_eye_closed),
                'mouth_open': mouth_open,
                'head_movement': head_movement
            }
        }
    
    def _get_eyes_status(self, left_closed, right_closed):
        if left_closed is None or right_closed is None:
            return "Unknown"
        if left_closed and right_closed:
            return "Both eyes closed"
        elif left_closed:
            return "Left eye closed"
        elif right_closed:
            return "Right eye closed"
        else:
            return "Both eyes open"


# Global analyzer instance
analyzer = FaceAnalyzer()
