import streamlit as st
import requests
import pandas as pd

# ---------------- BACKGROUND ---------------- #
def set_bg():
    st.markdown("""
    <style>
    .stApp {
        background-image: url("https://images.unsplash.com/photo-1588776814546-1ffcf47267a5");
        background-size: cover;
        background-position: center;
    }

    .stApp::before {
        content: "";
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: rgba(0,0,0,0.5);
    }

    .block-container {
        position: relative;
        z-index: 1;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

set_bg()

# ---------------- CONFIG ---------------- #
BASE_URL = "http://127.0.0.1:8000"

st.title("🏥 Patient Management System")

menu = st.sidebar.selectbox(
    "Menu",
    [
        "Select Option",
        "Add Patient",
        "View All Patients",
        "View Patient",
        "Update Patient",
        "Delete Patient",
        "Sort Patients"
    ],
    index=0
)

# ---------------- ADD PATIENT ---------------- #
if menu == "Add Patient":
    st.header("➕ Add New Patient")

    id = st.text_input("Patient ID")
    name = st.text_input("Name")
    city = st.text_input("City")
    age = st.number_input("Age", min_value=1)
    gender = st.selectbox("Gender", ["male", "female", "other"])
    height = st.number_input("Height (in meters)", min_value=0.1)
    weight = st.number_input("Weight (in kg)", min_value=1.0)

    if st.button("Create Patient"):
        if not id or not name:
            st.warning("Please fill required fields")
        else:
            data = {
                "id": id,
                "name": name,
                "city": city,
                "age": age,
                "gender": gender,
                "height": height,
                "weight": weight
            }

            res = requests.post(f"{BASE_URL}/create", json=data)

            if res.status_code == 201:
                st.success("Patient created successfully")
            else:
                try:
                    st.error(res.json()["detail"])
                except:
                    st.error("Error creating patient")

# ---------------- VIEW ALL ---------------- #
elif menu == "View All Patients":
    st.header("📋 All Patients")

    if st.button("Fetch Data"):
        res = requests.get(f"{BASE_URL}/view_patients")

        if res.status_code == 200:
            data = res.json()
            df = pd.DataFrame(data).T
            st.dataframe(df, use_container_width=True)
        else:
            st.error("Error fetching data")

# ---------------- VIEW ONE ---------------- #
elif menu == "View Patient":
    st.header("🔍 Search Patient")

    pid = st.text_input("Enter Patient ID")

    if st.button("Search"):
        res = requests.get(f"{BASE_URL}/view/{pid}")

        if res.status_code == 200:
            data = res.json()

            st.metric("BMI", data.get("bmi", "N/A"))
            st.success(f"Verdict: {data.get('verdict', 'N/A')}")
            st.write(data)
        else:
            st.error(res.json().get("detail", "Error"))

# ---------------- UPDATE ---------------- #
elif menu == "Update Patient":
    st.header("✏️ Update Patient")

    pid = st.text_input("Patient ID")

    name = st.text_input("New Name")
    city = st.text_input("New City")
    age = st.number_input("New Age", min_value=1, step=1)
    height = st.number_input("New Height", min_value=0.1)
    weight = st.number_input("New Weight", min_value=1.0)

    if st.button("Update"):
        data = {}

        if name:
            data["name"] = name
        if city:
            data["city"] = city
        if age is not None:
            data["age"] = age
        if height is not None:
            data["height"] = height
        if weight is not None:
            data["weight"] = weight

        res = requests.put(f"{BASE_URL}/change/{pid}", json=data)

        if res.status_code == 202:
            st.success("Updated successfully")
        else:
            st.error(res.json().get("detail", "Error"))

# ---------------- DELETE ---------------- #
elif menu == "Delete Patient":
    st.header("❌ Delete Patient")

    pid = st.text_input("Patient ID")

    if st.button("Delete"):
        res = requests.delete(f"{BASE_URL}/delete/{pid}")

        if res.status_code == 201:
            st.success("Patient deleted successfully")
        else:
            st.error(res.json().get("detail", "Error"))

# ---------------- SORT ---------------- #
elif menu == "Sort Patients":
    st.header("🔃 Sort Patients")

    sort_by = st.selectbox("Sort by", ["height", "weight", "bmi"])
    order = st.selectbox("Order", ["asc", "desc"])

    if st.button("Sort"):
        res = requests.get(
            f"{BASE_URL}/sort",
            params={"sort_by": sort_by, "order": order}
        )

        if res.status_code == 200:
            df = pd.DataFrame(res.json())
            st.dataframe(df, use_container_width=True)
        else:
            st.error(res.json().get("detail", "Error"))

# ---------------- DEFAULT ---------------- #
else:
    st.info("👈 Select an option from the sidebar to continue")