# # pip install torch torchvision --index-url https://download.pytorch.org/whl/cu126
# # pip install openai-whisper
# import whisper 
# import torch
# import time
# from pprint import pprint
# import sys
# import os

# # print (torch.cuda.is_available())

# # print (whisper._MODELS.keys())
# """
#     {'tiny.en': 'https://openaipublic.azureedge.net/main/whisper/models/d3dd57d32accea0b295c96e26691aa14d8822fac7d9d27d5dc00b4ca2826dd03/tiny.en.pt', 'tiny': 'https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9/tiny.pt', 'base.en': 'https://openaipublic.azureedge.net/main/whisper/models/25a8566e1d0c1e2231d1c762132cd20e0f96a85d16145c3a00adf5d1ac670ead/base.en.pt', 'base': 'https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt', 'small.en': 'https://openaipublic.azureedge.net/main/whisper/models/f953ad0fd29cacd07d5a9eda5624af0f6bcf2258be67c92b79389873d91e0872/small.en.pt', 'small': 'https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt', 'medium.en': 'https://openaipublic.azureedge.net/main/whisper/models/d7440d1dc186f76616474e0ff0b3b6b879abc9d1a4926b7adfa41db2d497ab4f/medium.en.pt', 'medium': 'https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt', 'large-v1': 'https://openaipublic.azureedge.net/main/whisper/models/e4b87e7e0bf463eb8e6956e646f1e277e901512310def2c24bf0e11bd3c28e9a/large-v1.pt', 'large-v2': 'https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt', 'large-v3': 'https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt', 'large': 'https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt', 'large-v3-turbo': 'https://openaipublic.azureedge.net/main/whisper/models/aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a/large-v3-turbo.pt', 'turbo': 'https://openaipublic.azureedge.net/main/whisper/models/aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a/large-v3-turbo.pt'}
# """
# def stt_wisper(audio_path, model_size="small", language="en"):
#     s={
#         "texto": "",
#         "srt_fraces": "",
#         "srt_palabras": "",
#         "archivo_entrada": audio_path,
#         "idioma": language,
#         "modelo": model_size,
#         "tiempo": None,
#         "res": None
#     }
#     inicio = time.time()
#     print(f"Cargando modelo {model_size}...")
#     try:
#         model = whisper.load_model(model_size)
#     except Exception as e:
#         s["res"] = f"Error cargando modelo: {str(e)}"
#         return s
    
#     try:
#         res = model.transcribe(audio_path, language=language, word_timestamps=True, verbose=False)
#     except Exception as e:
#         s["res"] = f"Error transcribiendo: {str(e)}"
#         return s
    
#     # pprint(res, sort_dicts=False)
#     s["texto"] = res["text"].strip()
    
#     for i, seg in enumerate(res.get("segments", [])):

#         start = segundos_to_timestamp(seg["start"])
#         end = segundos_to_timestamp(seg["end"])
#         text = seg["text"].strip()
#         s["srt_fraces"] += f"{i+1}\n{start} --> {end}\n{text}\n\n"
        
#         for j, word in enumerate(seg.get("words", [])):
#             print (f"{j*i} - word:  {word}")
#             start = segundos_to_timestamp(word["start"])
#             end = segundos_to_timestamp(word["end"])
#             text = word["word"].strip()
#             s["srt_palabras"] += f"{j*i+1}\n{start} --> {end}\n{text}\n\n"
            
            
#     s["tiempo"] = round(time.time() - inicio, 2)
#     s["res"] = "OK"
#     return s
    
# def segundos_to_timestamp(segundos):
#     return whisper.utils.format_timestamp(segundos, always_include_hours=False, decimal_marker=',')


# if __name__ == "__main__":
    
#     audio_path = "es-US-Chirp-HD-F.wav"
#     if len(sys.argv) == 1:
#         print(f"Usando archivo de audio de prueba - {audio_path}")
#     else:
#         audio_path = sys.argv[1]
    
    
#     res = stt_wisper(audio_path, model_size="base", language="es")
#     pprint(res, sort_dicts=False)
    
#     with open( os.path.splitext(audio_path)[0] + ".srt", "w", encoding="utf-8") as f:
#         f.write(res["srt_fraces"])
    ################ NOT_IMPLEMENTED