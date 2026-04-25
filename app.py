import os
from flask import Flask, jsonify, render_template, request
from deep_translator import GoogleTranslator

app = Flask(__name__)

LANGUAGES = {
    "auto": "Detect Automatically",
    "en": "English",
    "hi": "Hindi",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "it": "Italian",
    "pt": "Portuguese",
    "ja": "Japanese",
    "ko": "Korean",
    "ru": "Russian",
    "ar": "Arabic",
    "zh-CN": "Chinese (Simplified)",
}


def translate_text(text: str, source: str, target: str) -> str:
    return GoogleTranslator(source=source, target=target).translate(text)


def validate_translation_input(text: str, source: str, target: str) -> str:
    if not text.strip():
        return "Please enter text to translate."
    if source == target and source != "auto":
        return "Source and target languages must be different."
    return ""


@app.route("/", methods=["GET"])
def index():
    form = {
        "source_lang": "auto",
        "target_lang": "hi",
        "input_text": "",
    }
    return render_template(
        "index.html",
        languages=LANGUAGES,
        translated_text="",
        error="",
        form=form,
    )


@app.post("/translate")
def translate_api():
    if request.is_json:
        payload = request.get_json(silent=True) or {}
        source = payload.get("source_lang", "auto")
        target = payload.get("target_lang", "hi")
        input_text = (payload.get("input_text") or "").strip()
    else:
        source = request.form.get("source_lang", "auto")
        target = request.form.get("target_lang", "hi")
        input_text = (request.form.get("input_text") or "").strip()

    error = validate_translation_input(input_text, source, target)
    if error:
        return jsonify({"ok": False, "error": error}), 400

    try:
        translated_text = translate_text(input_text, source, target)
        return jsonify(
            {
                "ok": True,
                "translated_text": translated_text,
                "source_lang": source,
                "target_lang": target,
            }
        )
    except Exception as exc:
        return jsonify({"ok": False, "error": f"Translation failed: {exc}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 5010)))
