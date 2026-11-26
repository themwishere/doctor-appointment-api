import sqlite3
from datetime import date as DateType, time as TimeType
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

connection = sqlite3.connect("doctor_appointment.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_name TEXT NOT NULL,
    doctor_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL
)
""")

connection.commit()


app = FastAPI()
appointments = []
next_appointment_id = 1


class Appointment(BaseModel):
    patient_name: str
    doctor_id: int
    date: DateType
    time: TimeType


class AppointmentUpdate(BaseModel):
    patient_name: str | None = None
    doctor_id: int | None = None
    date: DateType | None = None
    time: TimeType | None = None


@app.get("/appointments/{appointment_id}")
def get_appointment(appointment_id: int):
    for i in appointments:
        if i["id"] == appointment_id:
            return i
    raise HTTPException(
        status_code=404,
        detail="Appointment not found"
    )


@app.delete("/appointments/{appointment_id}")
def delete_appointment(appointment_id: int):
    for i in appointments:
        if i["id"] == appointment_id:
            appointments.remove(i)
            return {
                "message": "Appointment deleted successfully!"
            }

    raise HTTPException(
        status_code=404,
        detail="Appointment not found"
    )


@app.patch("/appointments/{appointment_id}")
def update_appointment(
    appointment_id: int,
    appointment_update: AppointmentUpdate
):
    for i in appointments:
        if i["id"] == appointment_id:

            updates = appointment_update.model_dump(exclude_unset=True)

            updated_appointment = i.copy()
            updated_appointment.update(updates)

            for existing in appointments:
                if existing["id"] == appointment_id:
                    continue

                if (
                    existing["doctor_id"] == updated_appointment["doctor_id"]
                    and existing["date"] == updated_appointment["date"]
                    and existing["time"] == updated_appointment["time"]
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="This doctor already has an appointment at this date and time."
                    )

            i.update(updates)

            return {
                "message": "Appointment updated successfully!",
                "appointment": i
            }

    raise HTTPException(
        status_code=404,
        detail="Appointment not found"
    )


@app.post("/appointments", status_code=status.HTTP_201_CREATED)
def create_appointment(appointment: Appointment):
    global next_appointment_id

    for i in appointments:
        if (
            i["doctor_id"] == appointment.doctor_id
            and i["date"] == appointment.date
            and i["time"] == appointment.time
        ):
            raise HTTPException(
                status_code=400,
                detail="This doctor already has an appointment at this date and time."
            )

    new_appointment = {
        "id": next_appointment_id,
        "patient_name": appointment.patient_name,
        "doctor_id": appointment.doctor_id,
        "date": appointment.date,
        "time": appointment.time


    }

    appointments.append(new_appointment)

    next_appointment_id += 1

    return {
        "message": "Appointment created successfully!",
        "appointment": new_appointment
    }


@app.get("/appointments")
def get_appointments():
    return appointments
