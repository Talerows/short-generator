from enum import Enum
from moviepy import AudioFileClip
import os
STATIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__),"static"))

class Concepto(Enum):
    EMPOWERMENT = "empowerment"
    RATIONALITY = "rationality"
    MINDFULNESS = "mindfulness"
    PEACE = "peace"
    AWARENESS = "awareness"
    HUMILITY = "humility"
    CREATIVITY = "creativity"
    ACHIEVEMENT = "achievement"
    FREEDOM = "freedom"
    RESISTANCE = "resistance"

def selector(concepto: Concepto , video_duration):

    match concepto:
        case Concepto.EMPOWERMENT:
            print("Empowerment:not define")
            return None
        case Concepto.RATIONALITY:
            print("Rationality:not define")
            return None
        case Concepto.MINDFULNESS:
            print("Mindfulness")
            audio_path = f"{STATIC_DIR}/Ludovico Einaudi - Una Mattina.mp3"
            offset = 127
            audio = AudioFileClip(audio_path)
            return audio.subclipped(offset, offset + video_duration)
        case Concepto.PEACE:
            print("Peace:not define")
            return None
        case Concepto.AWARENESS:
            print("Awareness:not define")
            return None
        case Concepto.HUMILITY:
            print("Humility:not define")
            return None
        case Concepto.CREATIVITY:
            print("Creativity:not define")
            return None
        case Concepto.ACHIEVEMENT:
            print("Achievement:not define")
            return None
        case Concepto.FREEDOM:
            print("Freedom:not define")
            return None
        case Concepto.RESISTANCE:
            print("Resistance:not define")
            return None
        case _:
            print("Default")
            return None
            # audio_path = "Classical Music for the Villains out there ✦ Epic Music ✦.mp3"
            # offset = 30

def return_mood_list():
    return [concepto.value for concepto in Concepto]

# Obtener los valores del Enum como una lista
# enum_values = list(Concepto)

# # Si solo quieres los valores (no los nombres)
# enum_value_strings = [concepto.value for concepto in Concepto]

# print(enum_values)          # Muestra los miembros del Enum
# print(enum_value_strings)