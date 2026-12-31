"""Potong latar foto/profil/santai_blazer.jpg -> foto_cutout.png.
Memakai rembg (model isnet-general-use, gratis, diunduh dari GitHub). GrabCut OpenCV meninggalkan sisa latar abu di samping leher.
pip install --break-system-packages rembg onnxruntime"""
import os
from rembg import remove, new_session
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(D))
remove(Image.open(os.path.join(R,"foto/profil/santai_blazer.jpg")),session=new_session("isnet-general-use")).save(os.path.join(D,"foto_cutout.png"))
