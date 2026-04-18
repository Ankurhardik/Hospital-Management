from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel,computed_field,Field
from typing import Annotated,Literal,Optional
import json
app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Patient(BaseModel):
    id:Annotated[str,Field(...,description='ID of the patient',examples=['P001'])]
    name: Annotated[str,Field(...,max_length=25,description='Name of the Patient',examples=['Ankur Hardik'])]
    city: Annotated[str,Field(...,description='City where patient is currently residing',examples=['Ranchi'])]
    age: Annotated[int,Field(...,ge=1,le=120,description='Age of the patient',examples=['40'])]
    gender:Annotated[Literal['male','female','other'],Field(...,description='Gender of the Patient')]
    height:Annotated[float,Field(...,gt=0,description='Height of the Patient')]
    weight:Annotated[float,Field(...,gt=0,description='Weight of the Patient')]

    @computed_field
    @property
    def bmi(self)->float:
        bmi=round(self.weight/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi<18.5:
            return 'Underweight'
        elif self.bmi<30:
            return 'Normal'
        else:
            return 'Obese'

class upatePatient(BaseModel):
    name: Annotated[Optional[str],Field(default=None)]
    city: Annotated[Optional[str],Field(default=None)]
    age: Annotated[Optional[int],Field(default=None)]
    gender:Annotated[Optional[Literal['male','female','other']],Field(default=None)]
    height:Annotated[Optional[float],Field(default=None,gt=0)]
    weight:Annotated[Optional[float],Field(default=None,gt=0)]


def load_data():
    with open('patients.json','r') as f:
        data=json.load(f)

        return data
    
def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)

@app.get('/')
def ab():
    return {'Patients':'Data'}

@app.get('/view_patients')
def view():
    data=load_data()
    return data

@app.get('/view/{Patient_id}')
def view_x(Patient_id:str=Path(...,description='Enter patient id',example='PXXX')):  
    data=load_data()
    if Patient_id in data:
        return data[Patient_id]
    else:
        raise HTTPException(status_code=404,detail='Patient not in DB')
    
@app.get('/sort')
def sort_patients(sort_by: str= Query(...,description='Sort on basis of weight and height'),order:str = Query('asc', description='sort in asc or desc order')):
    valid_fields=['height','weight','bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400,detail=f'Choose from {valid_fields}')
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400,detail=f'Choose from {valid_fields}')
    data = load_data()

    sort_order=True if order=='desc' else False
    sorted_data=sorted(data.values(),key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data

@app.post('/create')
def create_patient(patient:Patient):
    data=load_data()

    if patient.id in data:
        raise HTTPException(status_code=400,detail='Patient already exists')
    
    data[patient.id]=patient.model_dump(exclude=['id'])
    save_data(data)

    return JSONResponse(status_code=201,content={'message':'patient created successfully'})

@app.put('/change/{Patient_id}')
def change(Patient_id: str, patient_update: upatePatient):
    data=load_data()
    if Patient_id not in data:
        raise HTTPException(status_code=401,detail='Enter a valid Patient Id')
    existing_info=data[Patient_id]
    updated_info=patient_update.model_dump(exclude_unset=True)
    for key,value in updated_info.items():
        existing_info[key]=value

    existing_info['id']=Patient_id
    existing_pydantic=Patient(**existing_info)
    existing_info=existing_pydantic.model_dump(exclude='id')
    data[Patient_id]=existing_info
    save_data(data)
    return JSONResponse(status_code=202,content={'message':'details updated successfully'})

@app.delete('/delete/{Patient_id}')
def delete_patient(Patient_id:str):
    data=load_data()
    if Patient_id not in data:
        raise HTTPException(status_code=403,detail='Enter a valid Patient Id')
    del(data[Patient_id])
    save_data(data)

    return JSONResponse(status_code=201,content={'message':'Patient details deleted successfully'})