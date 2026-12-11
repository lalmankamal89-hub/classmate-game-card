import io
import os
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageOps
import streamlit as st

# Page Configuration
st.set_page_config(
    page_title="Classmate Player Card Maker", page_icon="🎮", layout="centered"
)

# Gallery images save karne ke liye folder banana
GALLERY_DIR = "saved_cards"
os.makedirs(GALLERY_DIR, exist_ok=True)

st.title("🎮 Classmate Game Frame Generator")
st.write(
    "Apni photo aur details bharein, apna Gaming Card banayein, aur Class"
    " Gallery mein shamil hon!"
)


# Font loader (Streamlit Cloud Linux aur Windows dono par kaam karega)
def get_fonts():
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Linux / Streamlit Cloud
        "arialbd.ttf",  # Windows
        "Arial.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            return (
                ImageFont.truetype(path, 38),
                ImageFont.truetype(path, 26),
                ImageFont.truetype(path, 20),
            )
    # Fallback agar koi font na mile
    return (
        ImageFont.load_default(size=36),
        ImageFont.load_default(size=24),
        ImageFont.load_default(size=18),
    )


def create_game_frame(user_img, name, role, power, tagline):
    W, H = 600, 860
    # Dark Gaming Background
    card = Image.new("RGB", (W, H), color=(15, 19, 29))
    draw = ImageDraw.Draw(card)

    # Neon Borders
    neon_green = (0, 255, 170)
    neon_pink = (255, 0, 128)
    draw.rectangle([15, 15, W - 15, H - 15], outline=neon_green, width=8)
    draw.rectangle([30, 30, W - 30, H - 30], outline=neon_pink, width=3)

    # User Photo ko resize aur square crop karna
    user_img = ImageOps.convert(user_img, "RGB")
    user_img = ImageOps.fit(user_img, (420, 420), Image.Resampling.LANCZOS)

    # Photo Frame
    draw.rectangle([85, 75, 515, 505], fill=neon_green)
    card.paste(user_img, (90, 80))

    font_large, font_med, font_small = get_fonts()

    # Power Rating Badge (Top Right)
    draw.ellipse(bbox, fill=(255, 20, 147), outline="white", width=4)

    draw.text((462, 78), f"{power}", fill="white", font=font_large)

    # Player Details
    draw.text((60, 535), f"{name.upper()}", fill=neon_green, font=font_large)
    draw.text((60, 595), f"ROLE: {role}", fill=(255, 255, 255), font=font_med)

    if tagline.strip():
        draw.text(
            (60, 650), f'"{tagline}"', fill=(200, 210, 220), font=font_small
        )

    # Footer
    draw.line([(60, 740), (540, 740)], fill=neon_pink, width=3)
    draw.text(
        (135, 768),
        "CLASS OF 2026 • OFFICIAL PLAYER",
        fill=(150, 160, 175),
        font=font_small,
    )

    return card


# Input Form
with st.form("player_form"):
    name = st.text_input("Apna Naam Likhein (e.g., Aarav Sharma)", max_chars=22)
    role = st.selectbox(
        "Aapka Class Role / Title",
        [
            "Backbencher Legend",
            "Topper Pro",
            "Code Ninja",
            "Meme Lord",
            "Class Monitor",
            "Sports Captain",
            "Late Comer King/Queen",
        ],
    )
    power = st.slider("Power Level / Aura Rating", 50, 100, 90)
    tagline = st.text_input(
        "Ek Short Tagline (e.g., Chai & Code)", max_chars=35
    )
    uploaded_file = st.file_uploader(
        "Apni Photo Upload Karein (JPG/PNG)", type=["jpg", "jpeg", "png"]
    )

    submit = st.form_submit_button("Generate My Game Card 🚀")

if submit:
    if uploaded_file is not None and name.strip() != "":
        image = Image.open(uploaded_file)
        final_card = create_game_frame(image, name, role, power, tagline)

        # Card ko Gallery folder mein save karna
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(c for c in name if c.isalnum() or c in (" ", "_")).rstrip()
        save_path = os.path.join(GALLERY_DIR, f"{timestamp}_{safe_name}.png")
        final_card.save(save_path)

        st.success(f"Badhai ho {name}! Aapka Game Frame taiyaar hai!")
        st.image(final_card, caption=f"{name}'s Player Card", width=350)

        # Download Button
        buf = io.BytesIO()
        final_card.save(buf, format="PNG")
        st.download_button(
            label="📥 Apna Card Download Karein",
            data=buf.getvalue(),
            file_name=f"{safe_name}_game_card.png",
            mime="image/png",
        )
    else:
        st.error("Kripya apna naam aur photo dono zaroor bharein!")

# --- Shared Class Gallery Section ---
st.divider()
st.subheader("🏆 Classmates Player Gallery")

saved_files = sorted(os.listdir(GALLERY_DIR), reverse=True)
if saved_files:
    cols = st.columns(3)  # Ek row mein 3 cards dikhenge
    for idx, file_name in enumerate(saved_files):
        file_path = os.path.join(GALLERY_DIR, file_name)
        with cols[idx % 3]:
            st.image(file_path, use_container_width=True)
else:
    st.info("Abhi tak kisi ne card nahi banaya hai. Pehle aap banayein!")
