import streamlit as st
import pandas as pd
from PIL import Image
from datetime import datetime, timedelta
import os

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Fridge Monitor",
    page_icon="🧊",
    layout="centered"
)

# ---------------- TITLE ----------------
st.title("🧊 AI Smart Fridge Inventory Monitor ❄️")

# ---------------- DARK MODE UI ----------------
st.markdown(
    """
    <style>

    /* Background */
    .stApp {
        background-color: #0e1117;
        color: #ffffff;
    }

    /* Title styling */
    h1 {
        color: #00ffcc;
        text-align: center;
        font-size: 38px;
    }

    /* Subheaders */
    h2, h3 {
        color: #00ccff;
    }

    /* Buttons */
    div.stButton > button {
        background-color: #00ffcc;
        color: black;
        border-radius: 10px;
        font-weight: bold;
    }

    div.stButton > button:hover {
        background-color: #00cc99;
        color: white;
    }

    /* Dataframe */
    .stDataFrame {
        border-radius: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)

st.write("Upload a food image and manage fridge inventory.")

# ---------------- FOOD EXPIRY DAYS ----------------
expiry_days = {
    "Milk": 5,
    "Eggs": 14,
    "Apple": 10,
    "Banana": 4,
    "Tomato": 7,
    "Bread": 6,
    "Cheese": 20,
    "Chicken": 3
}

# ---------------- FOOD CATEGORY ----------------
food_category = {
    "Milk": "Dairy",
    "Eggs": "Protein",
    "Apple": "Fruit",
    "Banana": "Fruit",
    "Tomato": "Vegetable",
    "Bread": "Bakery",
    "Cheese": "Dairy",
    "Chicken": "Protein"
}

# ---------------- FOOD WASTE REDUCTION SUGGESTIONS ----------------
def get_suggestion(food_item, days_left):

    suggestions = {
        "Milk": "🥛 Make a milkshake or use it for coffee/tea",
        "Eggs": "🍳 Make omelette or boiled eggs",
        "Apple": "🍎 Eat fresh or make apple juice",
        "Banana": "🍌 Make banana smoothie or cake",
        "Tomato": "🍅 Make sauce or curry",
        "Bread": "🍞 Make toast or sandwich",
        "Cheese": "🧀 Use in pasta or sandwich",
        "Chicken": "🍗 Cook immediately (grill/curry)"
    }

    if days_left < 0:
        return "⚠ Already expired → Discard safely"

    elif days_left <= 1:
        return "🔥 Use immediately → " + suggestions[food_item]

    elif days_left <= 3:
        return "⚠ Use soon → " + suggestions[food_item]

    else:
        return "✅ Fresh food → No urgent action needed"

# ---------------- IMAGE UPLOAD ----------------
uploaded_file = st.file_uploader(
    "Upload Food Image",
    type=["jpg", "png", "jpeg", "webp", "jfif"]
)

if uploaded_file is not None:

    # Open image
    image = Image.open(uploaded_file)

    # Show image
    st.image(
        image,
        caption="Uploaded Food Image",
        use_container_width=True
    )

    st.success("Image Uploaded Successfully")

    # Food selection
    food_item = st.selectbox(
        "Select Food Item",
        list(expiry_days.keys())
    )

    # Calculate expiry
    today = datetime.today()

    expiry_date = today + timedelta(
        days=expiry_days[food_item]
    )

    st.write("Predicted Expiry Date:")

    st.info(expiry_date.strftime("%Y-%m-%d"))

    # Add button
    if st.button("Add to Inventory"):

        data = {
            "Food_Item": [food_item],
            "Category": [food_category[food_item]],
            "Added_Date": [today.strftime("%Y-%m-%d")],
            "Expiry_Date": [expiry_date.strftime("%Y-%m-%d")]
        }

        df = pd.DataFrame(data)

        file_name = "inventory.csv"

        # Append old data
        if os.path.exists(file_name):

            old_df = pd.read_csv(file_name)

            df = pd.concat(
                [old_df, df],
                ignore_index=True
            )

        # Save CSV
        df.to_csv(file_name, index=False)

        st.success("✅ Item Added to Inventory")

# ---------------- INVENTORY DISPLAY ----------------
st.subheader("📦 Your Fridge Inventory")

file_name = "inventory.csv"

if os.path.exists(file_name):

    inventory_df = pd.read_csv(file_name)

    # Show inventory table
    st.dataframe(
        inventory_df[
            ["Food_Item", "Category", "Added_Date", "Expiry_Date"]
        ]
    )

    # ---------------- DELETE FEATURE ----------------
    st.subheader("🗑 Remove Consumed Items")

    inventory_df["Label"] = (
        inventory_df["Food_Item"]
        + " | Exp: "
        + inventory_df["Expiry_Date"]
    )

    item_to_delete = st.selectbox(
        "Select item to delete",
        inventory_df["Label"]
    )

    if st.button("Delete Item"):

        inventory_df = inventory_df[
            inventory_df["Label"] != item_to_delete
        ]

        inventory_df = inventory_df.drop(columns=["Label"])

        inventory_df.to_csv(file_name, index=False)

        st.success("✅ Item deleted successfully!")

        st.rerun()

    # ---------------- DAYS REMAINING COUNTER ----------------
    st.subheader("⏳ Days Remaining Counter")

    today_date = datetime.today()

    for _, row in inventory_df.iterrows():

        expiry = datetime.strptime(
            row["Expiry_Date"],
            "%Y-%m-%d"
        )

        days_left = (expiry - today_date).days

        food_name = row["Food_Item"]

        # Display remaining days
        if days_left < 0:

            st.error(
                f"❌ {food_name} → Expired {-days_left} day(s) ago"
            )

        elif days_left == 0:

            st.warning(
                f"⚠ {food_name} → Expires today"
            )

        elif days_left == 1:

            st.warning(
                f"⚠ {food_name} → 1 day left"
            )

        else:

            st.success(
                f"✅ {food_name} → {days_left} days left"
            )

        # ---------------- FOOD WASTE SUGGESTIONS ----------------
        suggestion = get_suggestion(
            food_name,
            days_left
        )

        st.info(suggestion)

else:
    st.write("No inventory found.")