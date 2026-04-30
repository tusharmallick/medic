import streamlit as st
import pandas as pd

# ---------------------------
# Load Dataset (LOCAL)
# ---------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/medicine_dataset.csv")
    df.columns = df.columns.str.strip().str.lower()
    return df

df = load_data()

# ---------------------------
# Symptom → Composition Map
# ---------------------------
SYMPTOM_TO_COMPOSITION = {
    "Fever": ["Paracetamol"],
    "Pain": ["Ibuprofen", "Diclofenac"],
    "Infection": ["Amoxicillin"],
    "Diabetes": ["Metformin"],
    "Hypertension": ["Amlodipine"],
    "Cold": ["Cetirizine"],
    "Cough": ["Dextromethorphan"]
}

# ---------------------------
# Find Medicines
# ---------------------------
def find_medicines(compositions):
    results = []
    
    for comp in compositions:
        match = df[
            df['short_composition1'].str.contains(comp, case=False, na=False) |
            df['short_composition2'].str.contains(comp, case=False, na=False)
        ]
        results.append(match)
    
    if results:
        return pd.concat(results).drop_duplicates()
    return pd.DataFrame()

# ---------------------------
# Safety Filter
# ---------------------------
def safety_filter(df, allergies, current_meds):
    safe = []
    
    for _, row in df.iterrows():
        name = str(row['name'])
        comp = str(row['short_composition1'])
        
        # Allergy check
        if any(a.lower() in comp.lower() for a in allergies):
            continue
        
        # Avoid same medicine already taken
        if any(name.lower() == m.lower() for m in current_meds):
            continue
        
        safe.append(row)
    
    return pd.DataFrame(safe)

# ---------------------------
# UI
# ---------------------------
st.set_page_config(page_title="Medicine Recommender", layout="wide")

st.title("💊 Medicine Recommendation System")
st.markdown("⚠️ *This is a decision-support tool. Always consult a doctor.*")

# Sidebar Inputs
st.sidebar.header("Patient Details")

age = st.sidebar.number_input("Age", 1, 100, 25)
gender = st.sidebar.selectbox("Gender", ["Male", "Female"])
weight = st.sidebar.number_input("Weight (kg)", 30, 150, 70)

symptoms = st.sidebar.multiselect(
    "Select Symptoms",
    list(SYMPTOM_TO_COMPOSITION.keys())
)

allergies = st.sidebar.text_input("Allergies (comma separated)")
current_meds = st.sidebar.text_input("Current Medications (comma separated)")

# ---------------------------
# Button Action
# ---------------------------
if st.sidebar.button("🔍 Recommend Medicines"):

    if not symptoms:
        st.warning("Please select at least one symptom.")
    
    else:
        # Step 1: Get compositions
        compositions = []
        for s in symptoms:
            compositions.extend(SYMPTOM_TO_COMPOSITION[s])
        
        compositions = list(set(compositions))
        
        # Step 2: Find medicines
        meds = find_medicines(compositions)
        
        # Step 3: Prepare inputs
        allergies_list = [a.strip() for a in allergies.split(",") if a.strip()]
        current_meds_list = [m.strip() for m in current_meds.split(",") if m.strip()]
        
        # Step 4: Safety filtering
        safe_meds = safety_filter(meds, allergies_list, current_meds_list)
        
        # ---------------------------
        # OUTPUT
        # ---------------------------
        st.subheader("💊 Recommended Medicines")
        
        if safe_meds.empty:
            st.error("No safe medicines found. Please consult a doctor.")
        
        else:
            for _, row in safe_meds.head(5).iterrows():
                st.markdown(f"### 💊 {row['name']}")
                st.write(f"**Composition:** {row['short_composition1']}, {row['short_composition2']}")
                st.write(f"**Manufacturer:** {row['manufacturer_name']}")
                st.write(f"**Price:** ₹{row['price(₹)']}")
                st.markdown("---")