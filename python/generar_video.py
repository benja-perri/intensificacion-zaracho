from pathlib import Path
import shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

ANCHO = 1080
ALTO = 1920
SEGUNDOS_POR_ESCENA = 3
FPS = 30
CARPETA_SALIDA = Path("output")
VIDEO_FINAL = CARPETA_SALIDA / "clima_miramar.mp4"

AZUL = (26, 74, 110)
ARENA = (244, 234, 214)
DORADO = (196, 140, 60)
NOCHE = (18, 40, 62)

ESCENAS = [
    {"kicker": "6.° 3.ª  ·  ZARACHO", "titulo": "Clima\nde Miramar", "cuerpo": "Promedios 1991-2020\nCosta de Buenos Aires"},
    {"kicker": "TEMPERATURA", "titulo": "Enero 23,6 °C\nJulio 6,6 °C", "cuerpo": "Máxima media del mes más cálido\ny mínima media del mes más frío."},
    {"kicker": "LLUVIA", "titulo": "837 mm\nal año", "cuerpo": "Noviembre es el mes más lluvioso: 81 mm.\nMayo es el más seco: 54 mm."},
    {"kicker": "FUENTE", "titulo": "No es el\npronóstico", "cuerpo": "Weather and Climate\nOpen-Meteo, ERA5"},
]

def buscar_fuente(tamanio, negrita=False):

    ruta = r"C:\Windows\Fonts\arialbd.ttf" if negrita else r"C:\Windows\Fonts\arial.ttf"
    if Path(ruta).exists():
        return ImageFont.truetype(ruta, tamanio)
    return ImageFont.load_default()

def dibujar_centrado(draw, texto, y, fuente, color):

    lineas = texto.split("\n")
    alto = fuente.size + 12
    for i, linea in enumerate(lineas):
        caja = draw.textbbox((0, 0), linea, font=fuente)
        x = (ANCHO - (caja[2] - caja[0])) // 2
        draw.text((x, y + i * alto), linea, font=fuente, fill=color)
    return y + len(lineas) * alto

def crear_escena(datos, indice):
   
    img = Image.new("RGB", (ANCHO, ALTO), AZUL)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, ANCHO, 90), fill=NOCHE)
    draw.rectangle((0, ALTO - 90, ANCHO, ALTO), fill=NOCHE)
    y = 360
    y = dibujar_centrado(draw, datos["kicker"], y, buscar_fuente(36, True), DORADO) + 40
    y = dibujar_centrado(draw, datos["titulo"], y, buscar_fuente(92, True), ARENA) + 50
    dibujar_centrado(draw, datos["cuerpo"], y, buscar_fuente(44, False), ARENA)
    dibujar_centrado(draw, "Benjamin Zaracho · 6° 3ª", ALTO - 58, buscar_fuente(28, False), ARENA)
    return img

def generar():
    
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("No está ffmpeg.")
        sys.exit(1)
    CARPETA_SALIDA.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        lineas = []
        for i, escena in enumerate(ESCENAS):
            archivo = tmp_path / f"escena_{i:02d}.png"
            crear_escena(escena, i).save(archivo)
            lineas.append(f"file '{archivo.as_posix()}'")
            lineas.append(f"duration {SEGUNDOS_POR_ESCENA}")
        lineas.append(f"file '{(tmp_path / f'escena_{len(ESCENAS) - 1:02d}.png').as_posix()}'")
        lista = tmp_path / "lista.txt"
        lista.write_text("\n".join(lineas), encoding="utf-8")
        duracion = SEGUNDOS_POR_ESCENA * len(ESCENAS)
        audio = tmp_path / "audio.wav"
        subprocess.run([ffmpeg, "-y", "-f", "lavfi", "-i", f"sine=frequency=349:duration={duracion}", "-filter_complex", "volume=0.08", str(audio)], check=True)
        subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-i", str(audio), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-vf", f"fps={FPS}", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(VIDEO_FINAL)], check=True)
    print("Video creado:", VIDEO_FINAL.resolve())

if __name__ == "__main__":
    generar()
