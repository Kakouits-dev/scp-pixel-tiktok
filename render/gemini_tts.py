"""Synthèse vocale Gemini (Google). La clé est lue dans la variable d'environnement GEMINI_API_KEY."""
import base64, json, os, time, urllib.request, urllib.error, wave

MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts", "gemini-2.5-pro-preview-tts"]
STYLE = ("Lis ce texte en français, comme le narrateur d'une vidéo d'horreur sur la Fondation SCP : "
         "voix d'homme grave et chaleureuse, ton calme, posé et mystérieux, presque en confidence, "
         "proche du micro. Débit fluide et régulier, phrases enchaînées naturellement, sans pauses inutiles, "
         "avec des variations d'intonation qui maintiennent l'attention. Prononce « SCP » en lettres : èss-cé-pé.\n\n")


def synth(text, voice, out_wav, style=STYLE, retries=4, models=None):
    """models : liste imposée de modèles (sinon MODELS, avec repli sur les suivants)."""
    key = os.environ["GEMINI_API_KEY"]
    body = {"contents": [{"parts": [{"text": style + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    last = None
    for model in models or MODELS:
        for attempt in range(retries):
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    data = json.load(r)
                cand = (data.get("candidates") or [{}])[0]
                if not (cand.get("content") or {}).get("parts"):
                    raise RuntimeError(f"pas d'audio, finishReason={cand.get('finishReason')} {cand.get('finishMessage', '')} {data.get('promptFeedback', '')}")
                part = cand["content"]["parts"][0]["inlineData"]
                pcm = base64.b64decode(part["data"])
                rate = 24000
                mt = part.get("mimeType", "")
                if "rate=" in mt: rate = int(mt.split("rate=")[1].split(";")[0])
                with wave.open(out_wav, "wb") as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
                print(f"Gemini OK ({model}, voix {voice})")
                return model
            except urllib.error.HTTPError as e:
                msg = e.read().decode()[:300]; last = f"{model}: HTTP {e.code} {msg}"
                print("Gemini erreur :", last)
                if e.code in (400, 403, 404): break          # modèle indisponible -> suivant
                time.sleep(30 * (attempt + 1))               # quota par minute -> on attend
            except Exception as e:
                last = f"{model}: {e}"; print("Gemini erreur :", last); time.sleep(10)
    raise RuntimeError("Gemini TTS indisponible : " + str(last))
