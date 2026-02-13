const captureBtn = document.getElementById('capture');
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const previewImage = document.getElementById('previewImage');
const capturedImageInput = document.getElementById('capturedImage');
const processBtn = document.getElementById('processBtn');

// Get webcam stream
if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
  navigator.mediaDevices.getUserMedia({ video: true }).then(stream => {
    video.srcObject = stream;
    video.play();
  }).catch(err => {
    alert("🚫 No camera found or permission denied.");
  });
} else {
  alert("🚫 No camera found or not supported on this browser.");
}

// Capture image from webcam
captureBtn.addEventListener('click', () => {
  const context = canvas.getContext('2d');
  context.drawImage(video, 0, 0, canvas.width, canvas.height);
  const dataUrl = canvas.toDataURL('image/jpeg');
  previewImage.src = dataUrl;
  previewImage.classList.remove('hidden');
  capturedImageInput.value = dataUrl;
  processBtn.disabled = false;
  alert("📸 Image captured successfully!");
});

// Toggle parameter inputs based on selected operation
document.querySelectorAll('input[name="operation"]').forEach(radio => {
  radio.addEventListener('change', () => {
    document.querySelectorAll('#param-section > div').forEach(div => div.classList.add('hidden'));

    switch (radio.value) {
      case 'blur':
        document.getElementById('blurParams').classList.remove('hidden');
        break;
      case 'resize':
        document.getElementById('resizeParams').classList.remove('hidden');
        break;
      case 'rotate':
        document.getElementById('rotateParams').classList.remove('hidden');
        break;
      case 'brightness':
        document.getElementById('brightnessParams').classList.remove('hidden');
        break;
      case 'contrast':
        document.getElementById('contrastParams').classList.remove('hidden');
        break;
    }

    // ✅ Show selected operation in alert
    alert("⚙️ Selected operation: " + radio.value.charAt(0).toUpperCase() + radio.value.slice(1));
  });
});
