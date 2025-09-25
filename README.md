# AI Outfit Combiner 

AI Outfit Combiner is a Flask-based web application that allows users to upload two clothing items (a top and a bottom), then uses **GPT-5 Vision** to analyze them and **DALL·E 3** to generate a realistic, styled outfit image.

Perfect for fashion tech, e-commerce previews, or just exploring AI-powered styling.


## Features
- Upload **top (shirt, blouse, jacket, etc.)** and **bottom (pants, skirt, shorts, etc.)**.
- AI-powered analysis with **GPT-5 Vision**.
- Outfit generation with **DALL·E 3**.
- Preview uploaded images before submission.
- Download the generated outfit image.
- Clean, modern, responsive design (desktop + mobile).

## 🗂 Project Structure
```text
ai-outfit-combiner/
│
├── app.py               # Flask backend logic
├── requirements.txt     # Dependencies list
├── Procfile             # Deployment entrypoint (Render/Heroku)
├── .gitignore           # Ignore temp files & secrets
├── README.md            # Project documentation
│
├── static/              # Static assets (CSS, images)
│   ├── css/
│   │   └── style.css    # Frontend styling
│   ├── uploads/         # User-uploaded clothing images (ignored in git)
│   └── generated/       # AI-generated outfit images
│
└── templates/           # Jinja2 HTML templates
    ├── base.html        # Base layout
    ├── index.html       # Upload form page
    └── result.html      # Results display page
```
