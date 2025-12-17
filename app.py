import streamlit as st
import numpy as np
import tensorflow as tf
import cv2
from PIL import Image
from groq import Groq

# Streamlit page config
st.set_page_config(page_title="Place Recognition & Info Generator", page_icon="🌍", layout="centered")

# Categorical classes
categorical = [
    'Acropolis_of_Athens', 'Arc_de_Triomphe', 'Atomium', 'Beijing', 'Berlin_Museum_Island',
    'Hagia_Sophia', 'Helsinki_Cathedral', 'hiroshima', 'Kabukicho', 'Kamakura', 'Kremlin',
    'Leaning_Tower_of_Pisa', 'Londonmuseum', 'Machu_Picchu', 'Shibuyacrossing',
    'Shwedagon_Pagoda', 'The_Great_Sphinx', 'The_Pyramids_of_Giza', 'Tian_Tan_Buddha',
    'Umeda', 'Washington_Monument'
]

@st.cache_resource
def load_model():
    return tf.keras.models.load_model("tour_New_models.h5")

model = load_model()

# Groq client setup
groq_client = Groq(api_key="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")

# Generate full info using Groq
def generate_full_info_with_groq(place_name, user_location="Coimbatore, India", stay_days=5):
    prompt = f"""
You are a travel expert assistant. I am currently in {user_location}, and I need detailed travel information for a place called **{place_name}**.

Please respond with the following:

1. **Place Description**: Include where it is (country), history, cultural importance, and key facts.
2. **Safety**: Describe if it's safe for women and children, crime rate level, and general travel safety tips.
3. **Natural or Manmade Disasters**: Any recent or historic earthquakes, floods, wars, etc.
4. **Health Warnings**: Any disease outbreaks or vaccination requirements.
5. **Travel Distance**: Estimate distance in kilometers from {user_location}.
6. **Travel Costs**: 
   - ✈️ Flight: $...
   - 🚆 Train: $...
   - 🚗 Car: $...
7. **Best Transport Mode**: Choose the most efficient based on cost and comfort.
8. **Nearby Places**: Suggest 3 tourist attractions near {place_name}.
9. **Living Costs**: Estimate average total cost (in USD) for a tourist staying {stay_days} days. Include:
   - 🏨 Accommodation
   - 🍽️ Food
   - 🚕 Local transport
   - 🎟️ Sightseeing
10. Suggest Best hotel of near and hostipal for emergency situtaion and help line
Please return it in **rich markdown**, with clear **section headers** and emojis. Use bullet points and bold key information where helpful.
"""

    response = groq_client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# CSS Styles
st.markdown("""
<style>
.main { background-color: #1E0033; color: white; }
.title { text-align: center; font-size: 2.5em; color: #FEE5A5; }
.output { background-color: #2B0040; padding: 1em; border-radius: 0.5em; margin-top: 2em; font-size: 1.1em; color: white; }
</style>
""", unsafe_allow_html=True)

st.markdown("<div class='title'>🌍 Place Recognition & Travel Planner</div>", unsafe_allow_html=True)

# User location & travel duration input
user_location = st.text_input("📍 Enter your current location:", "Coimbatore, India")
stay_days = st.slider("🛏️ How many days do you plan to stay?", min_value=1, max_value=30, value=5)

# File uploader
uploaded_file = st.file_uploader("📸 Upload an image of the place (JPG/PNG):", type=["jpg", "jpeg", "png"])

if uploaded_file:
    image_data = Image.open(uploaded_file)
    st.image(image_data, caption="Uploaded Image", use_container_width=True)

    if st.button("🔍 Predict and Explore"):
        with st.spinner('Analyzing the image and gathering details...'):
            img = np.array(image_data)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, (150, 150)) / 255.0
            img = np.expand_dims(img, axis=0)

            prediction = model.predict(img)
            prediction_output = np.argmax(prediction)
            place_name = categorical[prediction_output].replace('_', ' ')

            # Get detailed information
            place_info = generate_full_info_with_groq(place_name, user_location, stay_days)

        st.markdown(f"<div class='output'><b style='color:#FFD700;'>🏛️ Predicted Place:</b> {place_name}<br><br>{place_info}</div>", unsafe_allow_html=True)
