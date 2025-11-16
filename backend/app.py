from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from steganography import encode_image, decode_image

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def home():
    return jsonify({"message": "Steganography API is running!"})


@app.route('/api/encode', methods=['POST'])
def encode():
    """Encode message into image"""
    try:
        # Check if file and message are present
        if 'image' not in request.files:
            return jsonify({"error": "No image file provided"}), 400
        
        if 'message' not in request.form:
            return jsonify({"error": "No message provided"}), 400
        
        file = request.files['image']
        message = request.form['message']
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file format. Use PNG, JPG, or BMP"}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(input_path)
        
        # Create output filename
        output_filename = 'encoded_' + os.path.splitext(filename)[0] + '.png'
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        # Encode message
        success, result = encode_image(input_path, message, output_path)
        
        if success:
            return send_file(output_path, as_attachment=True, download_name=output_filename)
        else:
            return jsonify({"error": result}), 500
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/decode', methods=['POST'])
def decode():
    """Decode message from image"""
    try:
        if 'image' not in request.files:
            return jsonify({"error": "No image file provided"}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file format"}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Decode message
        success, message = decode_image(filepath)
        
        if success:
            return jsonify({"message": message})
        else:
            return jsonify({"error": message}), 404
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
