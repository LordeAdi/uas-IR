import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"C:\Users\ASUS\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"

img = Image.open("test.png")  # bebas
text = pytesseract.image_to_string(img, lang="ind")

print(text)
