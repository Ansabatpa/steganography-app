from PIL import Image
import os

def encode_image(image_path, message, output_path):
    """Hide text message in image using LSB technique"""
    try:
        img = Image.open(image_path)
        
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        encoded_img = img.copy()
        width, height = img.size
        
        # Add delimiter to mark end of message
        message += '###END###'
        binary_message = ''.join(format(ord(char), '08b') for char in message)
        
        data_len = len(binary_message)
        data_index = 0
        
        # Iterate through pixels
        for y in range(height):
            for x in range(width):
                if data_index >= data_len:
                    break
                    
                pixel = list(img.getpixel((x, y)))
                
                # Modify RGB values
                for n in range(3):  # R, G, B channels
                    if data_index < data_len:
                        # Replace LSB with message bit
                        pixel[n] = pixel[n] & ~1 | int(binary_message[data_index])
                        data_index += 1
                
                encoded_img.putpixel((x, y), tuple(pixel))
            
            if data_index >= data_len:
                break
        
        # Save as PNG to avoid compression
        encoded_img.save(output_path, 'PNG')
        return True, "Message encoded successfully!"
    
    except Exception as e:
        return False, str(e)


def decode_image(image_path):
    """Extract hidden message from image"""
    try:
        img = Image.open(image_path)
        width, height = img.size
        
        binary_data = ''
        
        # Extract LSBs from pixels
        for y in range(height):
            for x in range(width):
                pixel = img.getpixel((x, y))
                
                # Extract from RGB channels
                for n in range(3):
                    binary_data += str(pixel[n] & 1)
        
        # Convert binary to text
        message = ''
        for i in range(0, len(binary_data), 8):
            byte = binary_data[i:i+8]
            if len(byte) == 8:
                char = chr(int(byte, 2))
                message += char
                
                # Check for delimiter
                if message.endswith('###END###'):
                    return True, message[:-9]  # Remove delimiter
        
        return False, "No hidden message found"
    
    except Exception as e:
        return False, str(e)
