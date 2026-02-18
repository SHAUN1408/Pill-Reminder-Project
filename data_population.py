import psycopg2
from datetime import datetime, timedelta

DATABASE_URL = "postgresql://neondb_owner:npg_jNb2k9DuFEYC@ep-fancy-water-a1esg79w-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"

def insert_user(cur, full_name, email, phone_number, password, date_of_birth):
    cur.execute(
        """
        INSERT INTO "User" (full_name, email, phone_number, password, date_of_birth)
        VALUES (%s, %s, %s, %s, %s) RETURNING user_id;
        """,
        (full_name, email, phone_number, password, date_of_birth)
    )
    user_id = cur.fetchone()[0]
    return user_id


def insert_prescription(cur, user_id, start_date, end_date, doctor_name, notes):
    cur.execute(
        """
        INSERT INTO "Prescription" (user_id, start_date, end_date, doctor_name, notes)
        VALUES (%s, %s, %s, %s, %s) RETURNING prescription_id;
        """,
        (user_id, start_date, end_date, doctor_name, notes)
    )
    prescription_id = cur.fetchone()[0]
    return prescription_id


def insert_medication(cur, prescription_id, name, dosage, form, instructions, quantity, remaining_quantity):
    cur.execute(
        """
        INSERT INTO "Medication" (prescription_id, name, dosage, form, instructions, quantity, remaining_quantity)
        VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING medication_id;
        """,
        (prescription_id, name, dosage, form, instructions, quantity, remaining_quantity)
    )
    medication_id = cur.fetchone()[0]
    return medication_id


def insert_schedule(cur, medication_id, time_of_day, frequency, days_of_week, active):
    cur.execute(
        """
        INSERT INTO "Schedule" (medication_id, time_of_day, frequency, days_of_week, active)
        VALUES (%s, %s, %s, %s, %s) RETURNING schedule_id;
        """,
        (medication_id, time_of_day, frequency, days_of_week, active)
    )
    schedule_id = cur.fetchone()[0]
    return schedule_id


def insert_reminder(cur, schedule_id, reminder_time, status, is_taken):
    cur.execute(
        """
        INSERT INTO "Reminder" (schedule_id, reminder_time, status, is_taken)
        VALUES (%s, %s, %s, %s);
        """,
        (schedule_id, reminder_time, status, is_taken)
    )


def populate_data():
    try:
        # Connect to the PostgreSQL database
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()

        # Insert Users
        user_id = insert_user(cur, "Shaun Lai Kyaw San", "shoonleikyawsann18@gmail.com", "091234567", "password123", "1995-06-15")
        user_id2 = insert_user(cur, "Chan Mya Nyein", "chanmyanyein1@gmail.com", "098765432", "password456", "1993-08-21")
        user_id3 = insert_user(cur, "Mr. DHIRACHAT CHAYAPORN", "dhirachatchy@msme.au.edu", "097777777", "password789", "1987-12-30")
        
        # Insert Prescriptions
        prescription_id = insert_prescription(cur, user_id, datetime.now().date(), datetime.now().date() + timedelta(days=30), "Dr. John Doe", "General checkup")
        prescription_id2 = insert_prescription(cur, user_id2, datetime.now().date(), datetime.now().date() + timedelta(days=30), "Dr. Jane Smith", "Routine checkup")
        prescription_id3 = insert_prescription(cur, user_id3, datetime.now().date(), datetime.now().date() + timedelta(days=30), "Dr. Alan Brown", "Health checkup")

        # Insert Medications
        medication_id = insert_medication(cur, prescription_id, "Paracetamol", "500mg", "Tablet", "Take after meals", 30, 30)
        medication_id2 = insert_medication(cur, prescription_id2, "Ibuprofen", "400mg", "Capsule", "Take with water", 20, 20)
        medication_id3 = insert_medication(cur, prescription_id3, "Vitamin C", "1000mg", "Tablet", "Once a day", 60, 60)

        # Insert Schedules
        schedule_id = insert_schedule(cur, medication_id, "08:00:00", "Daily", "Monday, Wednesday, Friday", True)
        schedule_id2 = insert_schedule(cur, medication_id2, "14:00:00", "Daily", "Tuesday, Thursday", True)
        schedule_id3 = insert_schedule(cur, medication_id3, "20:00:00", "Daily", "Saturday, Sunday", True)

        # Insert Reminders
        insert_reminder(cur, schedule_id, datetime.now() + timedelta(minutes=10), "pending", False)
        insert_reminder(cur, schedule_id2, datetime.now() + timedelta(hours=6), "pending", False)
        insert_reminder(cur, schedule_id3, datetime.now() + timedelta(hours=12), "pending", False)

        # Commit changes
        conn.commit()
        print("✅ Data inserted successfully!")

        # Close connection
        cur.close()
        conn.close()

    except Exception as e:
        print(f"❌ Error inserting data: {e}")


if __name__ == "__main__":
    populate_data()
