import qrcode
import os
from app import create_app

app = create_app()

def generate_qr(request_id, request_number):
    qr_data = f"https://docs.google.com/forms/d/e/1FAIpQLSdhZcExx6LSIXxk0ub55mSu-WIh23WYdGG9HY5EZhLDo7P8eA/viewform?entry.1234567890={request_number}"
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    qr_dir = os.path.join(app.root_path, 'static', 'qrcodes')
    if not os.path.exists(qr_dir):
        os.makedirs(qr_dir)
    filename = f'request_{request_id}.png'
    filepath = os.path.join(qr_dir, filename)
    img.save(filepath)
    return f'qrcodes/{filename}'