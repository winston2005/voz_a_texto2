# app.py - Versión mejorada para Render.com
from flask import Flask, render_template, request
import os
import speech_recognition as sr

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

def transcribir_google(ruta_audio):
    r = sr.Recognizer()
    try:
        with sr.AudioFile(ruta_audio) as source:
            audio_data = r.record(source)
            return r.recognize_google(audio_data, language="es-ES")
    except sr.UnknownValueError:
        return "No se pudo entender el audio. Por favor, hable más claro."
    except sr.RequestError as e:
        return f"Error en el servicio de Google: {e}"
    except Exception as e:
        return f"Error al procesar el archivo de audio: {str(e)}"

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        audio_file = request.files.get("audio")
        if audio_file:
            ext = os.path.splitext(audio_file.filename)[1]
            ruta_original = os.path.join(app.config["UPLOAD_FOLDER"], f"upload_temp{ext}")
            audio_file.save(ruta_original)

            if ext.lower() in ['.wav', '.flac', '.aiff']:  # Formatos soportados por SpeechRecognition
                ruta_audio = ruta_original
            else:
                return render_template("index.html", texto="Error: Formato de archivo no soportado. Usa WAV, FLAC o AIFF.")
            
            if os.path.exists(ruta_audio):
                texto = transcribir_google(ruta_audio)
                return render_template("index.html", texto=texto)
            else:
                return render_template("index.html", texto="Error: No se pudo procesar el archivo.")
        
        return render_template("index.html", texto="Error: No se recibió archivo.")

    return render_template("index.html", texto="")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)