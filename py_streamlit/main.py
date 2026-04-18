import streamlit as st
import requests
import pandas as pd

def set_bg():
    st.markdown(
        """
        <style>
        .stApp {
            background-image: url("https://images.unsplash.com/photo-1588776814546-1ffcf47267a5");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

set_bg()

Base_url="http://127.0.0.1:8000"
st.title("Patient Management System")

menu=st.selectbox("Menu",["Add Patient",
    "View All Patients",
    "View Patient",
    "Update Patient",
    "Delete Patient",
    "Sort Patients",
    "None"
    ],index=6)

if menu=="Add Patient":
    st.header("Add New Patient")
    id=st.text_input("Enter Patient Id")
    name=st.text_input("Enter Patient Name")
    city = st.text_input("City")
    age = st.number_input("Age", min_value=1)
    gender = st.selectbox("Gender", ["male", "female", "other"])
    height = st.number_input("Height (in meters)")
    weight = st.number_input("Weight (in kg)")

    if st.button("Create"):
        data={
            "id": id,
            "name": name,
            "city": city,
            "age": age,
            "gender": gender,
            "height": height,
            "weight": weight
        }
        res=requests.post(f"{Base_url}/create",json=data)
        if res.satus_code==201:
            st.success("Patient created successfully")
        else:
            st.error(res.json())

elif menu=="View All Patients":
    st.header("All Patients Data")
    if st.button("Fetch"):
        res=requests.get(f"{Base_url}/view_patients")
        if res.status_code==200:
            data=res.json()
            df=pd.DataFrame(data).T
            st.dataframe(df)
        else:
            st.error("Error fetching data")

elif menu=="Update Patient":
    st.header("Update Patient")
    Id=st.text_input("Patient Id")
    name = st.text_input("New Name (Optional)")
    city = st.text_input("New City (Optional)")
    age = st.number_input("New Age (Optional)", min_value=1)
    height = st.number_input("New Height (Optional)")
    weight = st.number_input("New Weight (Optional)")

    if st.button("Update"):
        data = {}

        if name:
            data["name"] = name
        if city:
            data["city"] = city
        if age:
            data["age"] = age
        if height:
            data["height"] = height
        if weight:
            data["weight"] = weight

        res = requests.put(f"{Base_url}/change/{Id}", json=data)

        if res.status_code == 202:
            st.success("Updated successfully")
        else:
            st.error(res.json()["detail"])  

elif menu=="Delete Patient":
    st.header("Delete Patient")
    Id=st.text_input("Enter Patient ID")
    if st.button("Delete"):
        res=requests.delete(f"{Base_url}/delete/{Id}")
        if res.status_code==201:
            st.success("Patient Deleted Successfully")
        else:
            st.error(res.json()["detail"])

elif menu == "View Patient":
    st.header("Search Patient")

    pid = st.text_input("Enter Patient ID")

    if st.button("Search"):
        res = requests.get(f"{Base_url}/view/{pid}")

        if res.status_code == 200:
            st.json(res.json())
        else:
            st.error(res.json()["detail"])

elif menu=="Sort Patients":
    st.header("Sort Patients")
    sort_by=st.selectbox("select catergory",["height", "weight", "bmi"])
    order = st.selectbox("Order", ["asc", "desc"])
    if st.button("Sort"):
        res=requests.get(f"{Base_url}/sort",params={"sort_by":sort_by,"order":order})
        if res.status_code==200:
            df=pd.DataFrame(res.json())
            st.dataframe(df)
        else:
            st.error(res.json()["detail"])

else:
    st.header("Select any Options on the menu to continue")