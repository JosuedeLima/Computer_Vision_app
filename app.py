import cv2
import base64
import numpy as np
import warnings
import json
from fasthtml.common import *
from core.processor import GestureRecognizerProcessor
from core.utils import decode_image, encode_image

# Suprime o aviso de "feature names" do scikit-learn
warnings.filterwarnings("ignore", category=UserWarning, module="sklearn")

app, rt = fast_app(exts=['ws'])
processor = GestureRecognizerProcessor()

@rt("/assets/{fname:path}")
def serve_assets(fname: str):
    return FileResponse(f'assets/{fname}')
import time

@rt("/")
def get():
    custom_style = Style('''
        :root {
            --bg-color: #0e101e;
            --box-bg: #17192f;
            --border-color: #262945;
            --text-primary: #ffffff;
            --text-secondary: #8589a8;
            --accent-green: #4ceb8b;
            --highlight: #262845;
        }
        body {
            background-color: var(--bg-color);
            color: var(--text-primary);
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            margin: 0;
            padding: 2rem;
            box-sizing: border-box;
        }
        header {
            text-align: center;
            margin-bottom: 2rem;
        }
        h1 {
            font-weight: 800;
            margin: 0;
            font-size: 2.5rem;
            background: linear-gradient(90deg, #7c83fd 20%, #4ceb8b 80%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .subtitle {
            color: var(--text-secondary);
            font-weight: 500;
            margin-top: 0.5rem;
            font-size: 0.95rem;
        }
        #main-layout {
            display: flex;
            gap: 1.5rem;
            width: 100%;
            max-width: 1100px;
            box-sizing: border-box;
            align-items: flex-start;
        }
        .camera-section {
            flex: 2;
            background-color: var(--box-bg);
            border-radius: 16px;
            padding: 1.2rem;
            border: 1px solid var(--border-color);
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
        }
        .fps-counter {
            position: absolute;
            top: 1.5rem;
            right: 1.5rem;
            background-color: rgba(14, 16, 30, 0.7);
            padding: 0.4rem 0.8rem;
            border-radius: 20px;
            color: #38bdf8;
            font-family: monospace;
            font-size: 1.0rem;
            font-weight: 700;
            z-index: 10;
            letter-spacing: 1px;
        }
        #canvas {
            width: 100%;
            height: auto;
            border-radius: 12px;
            display: block;
        }
        .data-section {
            flex: 1;
            min-width: 320px;
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }
        .info-box {
            background-color: var(--box-bg);
            border-radius: 16px;
            padding: 1.5rem;
            border: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            min-height: 140px;
        }
        .info-box h3 {
            margin: 0 0 1.2rem 0;
            color: var(--text-secondary);
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 1.2px;
            text-transform: uppercase;
        }
        #feed-data {
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
        }
        .data-row {
            background-color: var(--highlight);
            border-radius: 8px;
            padding: 0.9rem 1.2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.9rem;
            font-weight: 600;
            border-left: 3px solid #7c83fd;
        }
        .data-row .probability {
            color: var(--accent-green);
            font-family: monospace;
            font-size: 0.95rem;
        }
        .data-row.empty {
            border-left: 3px solid transparent;
            color: var(--text-secondary);
            font-weight: 500;
        }
        #gesture-img-container {
            flex: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 120px;
        }
        #gesture-img {
            max-width: 80%;
            max-height: 120px;
            object-fit: contain;
            display: none;
        }

        /* Custom Slider Styles */
        input[type=range] {
            -webkit-appearance: none;
            width: 100%;
            background: transparent;
            margin: 0;
        }
        input[type=range]::-webkit-slider-thumb {
            -webkit-appearance: none;
            height: 18px;
            width: 18px;
            border-radius: 50%;
            background: #7c83fd;
            cursor: pointer;
            margin-top: -7px;
            box-shadow: 0 0 10px rgba(124, 131, 253, 0.4);
        }
        input[type=range]::-webkit-slider-runnable-track {
            width: 100%;
            height: 4px;
            cursor: pointer;
            background: var(--highlight);
            border-radius: 2px;
        }
        .quality-container {
            display: flex;
            align-items: center;
            gap: 1rem;
            margin-bottom: 1.5rem;
        }
        .quality-val-box {
            background-color: var(--highlight);
            padding: 0.3rem 0.6rem;
            border-radius: 6px;
            font-family: monospace;
            font-size: 0.85rem;
            font-weight: 700;
            color: var(--accent-green);
            min-width: 45px;
            text-align: center;
            white-space: nowrap;
        }
    ''')
    
    return Title("Rockit Vision"), custom_style, Main(
        Video(id="video", autoplay=True, style="display:none;"),
        Header(
            H1("Rockit Vision"),
            P("Sistema Inteligente de Reconhecimento de Gestos", cls="subtitle")
        ),
        Div(
            Div(
                Div("FPS: 0", id="fps-display", cls="fps-counter"),
                Canvas(id="canvas", width=1280, height=720),
                cls="camera-section"
            ),
            Div(
                Div(
                    H3("CONTROLE DE QUALIDADE"),
                    Div(
                        Input(type="range", id="quality-slider", min="0.0", max="1.0", step="0.1", value="0.60"),
                        Div("60%", id="quality-val", cls="quality-val-box"),
                        cls="quality-container"
                    ),
                    Div(
                        Input(type="checkbox", id="hide-landmarks-checkbox", style="margin-right: 0.5rem; cursor: pointer;"),
                        Label("Ocultar Articulações das Mãos", fr="hide-landmarks-checkbox", style="font-size: 0.85rem; color: var(--text-secondary); cursor: pointer;"),
                        style="display: flex; align-items: center; margin-bottom: 1.5rem;"
                    ),
                    H3("DADOS EM TEMPO REAL"),
                    Div(id="feed-data"),
                    cls="info-box"
                ),
                Div(
                    H3("GESTO DETECTADO"),
                    Div(
                        Img(id="gesture-img", src=""),
                        id="gesture-img-container"
                    ),
                    cls="info-box"
                ),
                cls="data-section"
            ),
            id="main-layout"
        ),
        Script(src=f"/assets/main.js?v={int(time.time())}")
    )

class FPSCounter:
    def __init__(self):
        self.prev_time = time.time()
        self.fps = 0
    
    def get_fps(self):
        current_time = time.time()
        diff = current_time - self.prev_time
        if diff > 0:
            self.fps = 0.9 * self.fps + 0.1 * (1.0 / diff)
        self.prev_time = current_time
        return int(self.fps)

fps_tracker = FPSCounter()

@app.ws('/ws')
async def ws_handler(image: str, send, hide_landmarks: bool = False):
    if image and image.startswith('data:image'):
        try:
            img = decode_image(image)
            if img is not None:
                # Processa o frame
                processed_img, labels, match_image = processor.process_frame(img, draw_landmarks=not hide_landmarks)
                
                # Compute FPS
                fps = fps_tracker.get_fps()
                
                # Codifica a nova imagem
                out_msg = encode_image(processed_img)
                
                payload = json.dumps({'image': out_msg, 'labels': labels, 'match_image': match_image, 'fps': fps})
                await send(payload)
        except Exception as e:
            print(f"Erro ao processar: {e}")

if __name__ == '__main__':
    serve(reload=False)