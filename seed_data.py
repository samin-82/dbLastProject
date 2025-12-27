from pymongo import MongoClient
from datetime import datetime, timedelta
import random

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "hospital"

random.seed(42)

FIRST_NAMES = ["Ali", "Reza", "Neda", "Sara", "Maryam", "Hassan", "Fatemeh", "Amir", "Zahra", "Mahdi", "Parsa", "Sina"]
LAST_NAMES = ["Ahmadi", "Mohammadi", "Karimi", "Hosseini", "Azizi", "Rahimi", "Shirazi", "Tehrani", "Ebrahimi", "Kazemi"]
SPECIALTIES = ["Cardiology", "Internal", "Neurology", "Dermatology", "Orthopedics", "Pediatrics", "ENT", "Oncology"]

def rand_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

def rand_phone():
    return "09" + "".join(str(random.randint(0, 9)) for _ in range(9))

def rand_birth_date():
    # سن تقریبی 18 تا 80
    days = random.randint(18 * 365, 80 * 365)
    return datetime.now() - timedelta(days=days)

def rand_datetime_in_last_days(days=180):
    return datetime.now() - timedelta(days=random.randint(0, days), hours=random.randint(0, 23), minutes=random.randint(0, 59))

def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    # اگر خواستی از صفر بسازی (اختیاری)
    # db.patients.delete_many({})
    # db.doctors.delete_many({})
    # db.visits.delete_many({})
    # db.payments.delete_many({})

    # پیدا کردن آخرین ID ها برای جلوگیری از تکراری شدن
    def next_id(col, field, start):
        last = db[col].find_one(sort=[(field, -1)])
        return (last[field] + 1) if last and field in last else start

    patient_id = next_id("patients", "patient_id", 1000)
    doctor_id = next_id("doctors", "doctor_id", 200)
    record_id = next_id("visits", "record_id", 5000)
    payment_id = next_id("payments", "payment_id", 9000)

    # ---------- doctors ----------
    doctors = []
    for _ in range(30):
        doctors.append({
            "doctor_id": doctor_id,
            "full_name": "Dr. " + rand_name(),
            "specialty": random.choice(SPECIALTIES),
            "phone": rand_phone(),
            "active": True
        })
        doctor_id += 1
    if doctors:
        db.doctors.insert_many(doctors)

    # ---------- patients ----------
    patients = []
    for _ in range(200):
        patients.append({
            "patient_id": patient_id,
            "full_name": rand_name(),
            "gender": random.choice(["Male", "Female", "Other"]),
            "birth_date": rand_birth_date(),
            "phone": rand_phone(),
            "address": random.choice(["Tehran", "Shiraz", "Isfahan", "Tabriz", "Mashhad", "Karaj"])
        })
        patient_id += 1
    if patients:
        db.patients.insert_many(patients)

    # لیست ID ها برای رفرنس دادن
    patient_ids = [p["patient_id"] for p in patients]
    doctor_ids = [d["doctor_id"] for d in doctors]

    # ---------- visits ----------
    visits = []
    record_types = ["Visit", "Emergency", "FollowUp", "Admission"]
    symptoms_list = ["Fever", "Cough", "Headache", "Chest pain", "Back pain", "Nausea", "Sore throat", "Fatigue"]
    diagnosis_list = ["Flu", "Cold", "Migraine", "Checkup", "Allergy", "Infection", "Hypertension", "Diabetes"]

    for _ in range(400):
        visits.append({
            "record_id": record_id,
            "patient_id": random.choice(patient_ids),
            "doctor_id": random.choice(doctor_ids),
            "record_date": rand_datetime_in_last_days(365),
            "record_type": random.choice(record_types),
            "symptoms": random.choice(symptoms_list),
            "diagnosis": random.choice(diagnosis_list),
        })
        record_id += 1
    if visits:
        db.visits.insert_many(visits)

    # ---------- payments ----------
    payments = []
    for v in random.sample(visits, 300):
        amount = float(random.choice([300, 500, 800, 1200, 1500, 2000]))
        status = random.choices(["Paid", "Unpaid", "Partial"], weights=[0.65, 0.25, 0.10])[0]
        payments.append({
            "payment_id": payment_id,
            "patient_id": v["patient_id"],
            "record_id": v["record_id"],
            "amount": amount,
            "status": status,
            "created_at": v["record_date"] + timedelta(hours=random.randint(0, 72))
        })
        payment_id += 1
    if payments:
        db.payments.insert_many(payments)

    print("✅ Inserted:")
    print("Doctors:", len(doctors))
    print("Patients:", len(patients))
    print("Visits:", len(visits))
    print("Payments:", len(payments))
    print("\nTry in UI:")
    print(" - /c/patients/")
    print(" - /c/doctors/")
    print(" - /c/visits/")
    print(" - /c/payments/")
    print(" - /reports/")

if __name__ == "__main__":
    main()
