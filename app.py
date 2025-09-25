import os
import uuid
import base64
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from PIL import Image
from openai import OpenAI

# Initialize
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set. Add it in your environment variables.")

openai = OpenAI(api_key=OPENAI_API_KEY)
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key')
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Ensure folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/generated', exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_image(file_path):
    """Check if uploaded file is a valid image"""
    try:
        with Image.open(file_path) as img:
            img.verify()
        return True
    except Exception:
        return False


def encode_image_to_base64(image_path):
    """Convert image to base64 for OpenAI API"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def save_generated_image_from_base64(image_b64):
    """Save the base64 generated image locally"""
    filename = f"outfit_{uuid.uuid4().hex}.png"
    filepath = os.path.join('static/generated', filename)

    image_data = base64.b64decode(image_b64)
    with open(filepath, 'wb') as f:
        f.write(image_data)

    return filename


def generate_outfit_combination(top_image_path, bottom_image_path):
    """Use GPT-5 + DALL·E 3 to combine outfit"""

    # Convert images to base64
    top_base64 = encode_image_to_base64(top_image_path)
    bottom_base64 = encode_image_to_base64(bottom_image_path)

    # Step 1: Analyze garments with GPT-5 Vision
    analysis_response = openai.chat.completions.create(
        model="gpt-5",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Analyze these two clothing items in detail. "
                            "Describe the exact style, color, pattern, fabric texture, cut, and type of each garment. "
                            "Be very specific. Then propose a cohesive outfit description combining these two pieces."
                        ),
                    },
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{top_base64}"}},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{bottom_base64}"}},
                ],
            }
        ],
        max_tokens=2048,
    )

    outfit_description = analysis_response.choices[0].message.content.strip()

    # Step 2: Generate final image with DALL·E 3
    generation_prompt = (
        f"Professional fashion photography: {outfit_description}. "
        "Show the outfit on a slim fashion model in a clean modern studio with a neutral white background. "
        "Use professional photography lighting with soft shadows. Natural pose. "
        "High-end fashion photography style, sharp focus, excellent composition."
    )

    image_response = openai.images.generate(
        model="dall-e-3",
        prompt=generation_prompt,
        n=1,
        size="1024x1024",
        quality="standard",
        response_format="b64_json",
    )

    if image_response and image_response.data:
        return save_generated_image_from_base64(image_response.data[0].b64_json)
    else:
        raise Exception("OpenAI did not return any image.")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/combine", methods=["POST"])
def combine_outfit():
    if "top_image" not in request.files or "bottom_image" not in request.files:
        flash("Please upload both a top and bottom clothing item.")
        return redirect(url_for("home"))

    top_file = request.files["top_image"]
    bottom_file = request.files["bottom_image"]

    if top_file.filename == "" or bottom_file.filename == "":
        flash("Please select both images.")
        return redirect(url_for("home"))

    if not (allowed_file(top_file.filename) and allowed_file(bottom_file.filename)):
        flash("Invalid file type. Upload PNG, JPG, JPEG, GIF, or WEBP.")
        return redirect(url_for("home"))

    try:
        # Save files
        top_filename = secure_filename(f"top_{uuid.uuid4().hex}_{top_file.filename}")
        bottom_filename = secure_filename(f"bottom_{uuid.uuid4().hex}_{bottom_file.filename}")

        top_path = os.path.join(app.config["UPLOAD_FOLDER"], top_filename)
        bottom_path = os.path.join(app.config["UPLOAD_FOLDER"], bottom_filename)

        top_file.save(top_path)
        bottom_file.save(bottom_path)

        if not (validate_image(top_path) and validate_image(bottom_path)):
            flash("One or both uploaded files are not valid images.")
            return redirect(url_for("home"))

        generated_image_filename = generate_outfit_combination(top_path, bottom_path)

        return render_template(
            "result.html",
            top_image=top_filename,
            bottom_image=bottom_filename,
            generated_image=generated_image_filename,
        )

    except Exception as e:
        flash(f"Error: {str(e)}")
        return redirect(url_for("home"))


@app.errorhandler(413)
def too_large(e):
    flash("File is too large (max 16MB).")
    return redirect(url_for("home"))


@app.errorhandler(500)
def server_error(e):
    flash("An internal error occurred.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
