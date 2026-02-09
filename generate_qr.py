import qrcode

url = "http://127.0.0.1:8000/login/"  # ← this is your Django login page
qr = qrcode.make(url)
qr.save("farmstore/static/images/qr_code.png")

print("QR code created!")