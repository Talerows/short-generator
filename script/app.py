# pip install moviepy==2.2.1
# pip install Pillow==10.4.0
from moviepy import (
    ImageClip,
    AudioFileClip,
    concatenate_videoclips,
    TextClip,
    CompositeVideoClip,
    vfx
)
import argparse
import os 
from PIL import Image
import math
import requests
import numpy as np
from audio_selector import selector ,Concepto

def zoom_in_effect(clip, zoom_ratio=0.04):
    def effect(get_frame, t):
        img = Image.fromarray(get_frame(t))
        base_size = img.size

        new_size = [
            math.ceil(img.size[0] * (1 + (zoom_ratio * t))),
            math.ceil(img.size[1] * (1 + (zoom_ratio * t)))
        ]

        # The new dimensions must be even.
        new_size[0] = new_size[0] + (new_size[0] % 2)
        new_size[1] = new_size[1] + (new_size[1] % 2)

        img = img.resize(new_size, Image.LANCZOS)

        x = math.ceil((new_size[0] - base_size[0]) / 2)
        y = math.ceil((new_size[1] - base_size[1]) / 2)

        img = img.crop([
            x, y, new_size[0] - x, new_size[1] - y
        ]).resize(base_size, Image.LANCZOS)

        result = np.array(img)
        img.close()

        return result

    return clip.transform(effect)

def CreateInterLine(text,limit = 12):
    buffer = text.strip().split(" ")
    # print (buffer)
    newText = ''
    lineas = []
    for i, word in enumerate(buffer):
        if len(newText) > limit:
            # newText = newText + "\n"
            lineas.append(newText)
            newText = word
        else:
            newText = newText + " " + word
    lineas.append(newText)
    # print (lineas)
    newText = ""
    
    for i,linea in enumerate(lineas):
        newText = newText + " " + linea +"\n"
    # print (newText)
    return newText

def main():
    parser = argparse.ArgumentParser(description="Recibe tres entradas de texto.")
    parser.add_argument("--texto1", help="frase", default='Esto es un test')
    parser.add_argument("--texto2", help="autor", default='-Imaginario-')
    parser.add_argument("--nombre", help="nombre", default='nombre')
    parser.add_argument("--imagen", help="imagen url", default='https://images.pexels.com/photos/799443/pexels-photo-799443.jpeg?auto=compress&cs=tinysrgb&fit=crop&h=1200&w=800')
    parser.add_argument('--isWin', action='store_true', help='Activa modo debug')
    parser.add_argument('--mood', help="mood de la frase", default='Rage')

    args = parser.parse_args()

    try:
        mood = Concepto(args.mood.strip().lower())
        print (mood)
    except ValueError:
        mood = None

    if args.isWin:
        IMAGEMAGICK_BINARY = r"C:\Users\admin\Documents\Docker\python-app\tools\ImageMagick\magick.exe"
    else:
        IMAGEMAGICK_BINARY = "/usr/bin/magick"

    print(f"\033[95m[Started]\033[0m {args.nombre}") 

    # duracion_por_imagen = 3  # segundos
    duracion_por_imagen = 10  # segundos
    clips = []

    response = requests.get(args.imagen)
    if response.status_code == 200:
        with open("tmp.jpg", "wb") as f:
            f.write(response.content)
    else:
        print(f"Error al descargar: {url}")

    size = (720, 1280)
    img_clip = ImageClip("tmp.jpg").with_duration(duracion_por_imagen).with_fps(24).resized(size)

    texto = args.texto1
    # texto = ("""   \"No puedo cambiar la dirección del viento, pero sí ajustar mis velas para llegar siempre a mi destino.\" """)
    fontsize = 45
    video_w, video_h = img_clip.size
    y_pos = video_h/5 + 100

    txt_clip1 = (TextClip(
        text=f"\"{CreateInterLine(texto).strip()}\"",
        font='RockSalt-Regular.ttf',
        font_size=40,  # Tamaño del texto
        # stroke_color='black',
        # stroke_width = 2,
        color='#EDDABE',
        size=(500, None),  # Ancho del recuadro de texto, altura automática
        margin =(55, 0),
        # bg_color="black",
        method='label',
        interline=-12,
        text_align="center"
    ).with_position(("center",  "center"))
    .with_duration(duracion_por_imagen - 0.2)
    .with_start(0.2)
    ).with_effects([
    vfx.CrossFadeIn(1)
    ])

    texto2 = args.texto2
    delay = 4
    txt_clip2 = (TextClip(
        text=CreateInterLine(texto2.strip(),13),
        font='Rindu Hujan.otf',
        margin =(0, 40),
        font_size=fontsize,  
        stroke_color='black',
        stroke_width = 2,
        color='#CAB57F',
        text_align="center"
    ).with_position((230,  video_h/2 + txt_clip1.h/2))
    .with_duration(duracion_por_imagen - delay)
    .with_start(delay)
    )

    logoFont ="Poesing.ttf"
    logo = (TextClip(
        text="ElPerroDeDiogenes",
        font=logoFont,
        font_size=30,  
        stroke_color='black',
        stroke_width = 2,
        color='white'
        # bg_color="black"
    ).with_position(("center" ,20 ))
    .with_duration(duracion_por_imagen - delay)
    .with_start(delay)
    )

    logo2 = (TextClip(
        text="@",
        font=logoFont,
        font_size=30,  
        stroke_color='black',
        stroke_width = 2,
        color='#CAB57F',
        text_align="center"
    ).with_position(((video_w-logo.w)/2 -25, 20 ))
    .with_duration(duracion_por_imagen - delay)
    .with_start(delay)
    )

    # Aplicar Fx dinámico
    img_clip = zoom_in_effect(img_clip, 0.04)
    img_clip = img_clip.with_effects([
    vfx.MultiplyColor(0.4)
    ])

    clip_final = CompositeVideoClip([img_clip,txt_clip1,txt_clip2,logo,logo2])
    clips.append(clip_final)

    # Unir todos los clips
    video = concatenate_videoclips(clips, method="compose")

    from PIL import Image
    ultimo_frame = video.get_frame(video.duration - 0.3)
    ultimo_frame_uint8 = ultimo_frame.astype(np.uint8)
    ultimo_frame_img = Image.fromarray(ultimo_frame_uint8)
    ultimo_frame_img.save(f"../shared_data/{args.nombre}_ultimo_frame.png")

    # Agregar audio
    # audio_path = "Classical Music for the Villains out there ✦ Epic Music ✦.mp3"
    # audio = AudioFileClip(audio_path)
    # offset = 30
    # print(type(audio))
    # video = video.with_audio(audio.subclipped(offset, offset + video.duration))
    
    # Exportar video final
    cliped_audio = selector(mood, video.duration)
    video = video.with_audio(cliped_audio)
    video.write_videofile(f"../shared_data/{args.nombre}.mp4", fps=24, codec="libx264", audio_codec="aac")

    # print("Texto 1:", args.texto1)
    # print("Texto 2:", args.texto2)
    # print("nombre:", args.nombre)
    # print("isWin:", args.isWin)
    # print("IMAGEMAGICK_BINARY:", IMAGEMAGICK_BINARY)
    print(f"\033[92m[FINISHED]\033[0m {args.nombre}") 

if __name__ == "__main__":
    main()