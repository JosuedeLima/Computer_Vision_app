const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const wsUrl = location.protocol === 'https:' ? `wss://${location.host}/ws` : `ws://${location.host}/ws`;
const ws = new WebSocket(wsUrl);

navigator.mediaDevices.getUserMedia({video: true}).then(stream => {
    video.srcObject = stream;
}).catch(console.error);

const qualitySliderDOM = document.getElementById('quality-slider');
const qualityValDOM = document.getElementById('quality-val');
if (qualitySliderDOM && qualityValDOM) {
    qualitySliderDOM.addEventListener('input', (e) => {
        qualityValDOM.textContent = Math.round(e.target.value * 100) + '%';
    });
}

let isProcessing = false;

ws.onopen = () => {
    const tempCanvas = document.createElement('canvas');
    const tempCtx = tempCanvas.getContext('2d');
    
    const sendFrame = () => {
        if (video.readyState === video.HAVE_ENOUGH_DATA && !isProcessing) {
            isProcessing = true;
            // Otimização de performance: redimensionando imagem e reutilizando canvas
            const maxWidth = 1280;
            let w = video.videoWidth;
            let h = video.videoHeight;
            if (w > maxWidth) {
                 h = Math.floor(h * (maxWidth / w));
                 w = maxWidth;
            }
            if (tempCanvas.width !== w) tempCanvas.width = w;
            if (tempCanvas.height !== h) tempCanvas.height = h;
            
            tempCtx.drawImage(video, 0, 0, w, h);
            
            // Usando qualidade de compressão pelo slider para aumentar a velocidade de transmissão
            const qualitySlider = document.getElementById('quality-slider');
            const hideLandmarksCheckbox = document.getElementById('hide-landmarks-checkbox');
            const quality = qualitySlider ? parseFloat(qualitySlider.value) : 0.5;
            const hideLandmarks = hideLandmarksCheckbox ? hideLandmarksCheckbox.checked : false;

            const frame = JSON.stringify({
                image: tempCanvas.toDataURL('image/jpeg', quality),
                hide_landmarks: hideLandmarks
            });
            ws.send(frame);
        }
        requestAnimationFrame(sendFrame);
    };
    requestAnimationFrame(sendFrame);
};

ws.onmessage = (event) => {
    isProcessing = false; // Libera o envio do próximo frame
    const data = JSON.parse(event.data);
    const img = new Image();
    img.onload = () => {
        canvas.width = img.width;
        canvas.height = img.height;
        ctx.drawImage(img, 0, 0);
        
        const gestureDOMImg = document.getElementById('gesture-img');
        if (data.match_image) {
            gestureDOMImg.src = `/assets/images/gestures/${data.match_image}`;
            gestureDOMImg.style.display = 'block';
        } else if (gestureDOMImg) {
            gestureDOMImg.style.display = 'none';
            gestureDOMImg.src = '';
        }
        
        const fpsDisplay = document.getElementById('fps-display');
        if (fpsDisplay && data.fps !== undefined) {
            fpsDisplay.textContent = `FPS: ${data.fps}`;
        }

        const feedDataContainer = document.getElementById('feed-data');
        if (feedDataContainer) {
            feedDataContainer.innerHTML = '';
            if (data.labels && data.labels.length > 0) {
                data.labels.forEach((label) => {
                    const row = document.createElement('div');
                    row.className = 'data-row';
                    
                    const regex = /(Mão.*?): (.*?)\s*\((0\.\d+)\)/;
                    const match = label.match(regex);
                    
                    if (match) {
                        const hand = match[1];
                        const gesture = match[2];
                        const prob = parseFloat(match[3]) * 100;
                        
                        const nameSpan = document.createElement('span');
                        nameSpan.textContent = `${hand}: ${gesture}`;
                        
                        const probSpan = document.createElement('span');
                        probSpan.className = 'probability';
                        probSpan.textContent = `${prob.toFixed(1)}%`;
                        
                        row.appendChild(nameSpan);
                        row.appendChild(probSpan);
                    } else {
                        row.textContent = label;
                    }
                    feedDataContainer.appendChild(row);
                });
            } else {
                const row = document.createElement('div');
                row.className = 'data-row empty';
                row.textContent = 'Sem gestos detectados';
                feedDataContainer.appendChild(row);
            }
        }
    };
    img.src = data.image;
};
