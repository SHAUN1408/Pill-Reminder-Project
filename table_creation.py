import psycopg2

DATABASE_URL = "postgresql://neondb_owner:npg_jNb2k9DuFEYC@ep-fancy-water-a1esg79w-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"

def create_tables():
    commands = [
        """
        CREATE TABLE "User" (
            user_id SERIAL PRIMARY KEY,
            full_name VARCHAR(255) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            phone_number VARCHAR(20),
            password TEXT NOT NULL,
            date_of_birth DATE
        );
        """,
        """
        CREATE TABLE "Prescription" (
            prescription_id SERIAL PRIMARY KEY,
            user_id INT NOT NULL,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            doctor_name VARCHAR(255) NOT NULL,
            notes TEXT,
            CONSTRAINT fk_prescription_user FOREIGN KEY (user_id) REFERENCES "User"(user_id) ON DELETE CASCADE
        );
        """,
        """
        CREATE TABLE "Medication" (
            medication_id SERIAL PRIMARY KEY,
            prescription_id INT NOT NULL,
            name VARCHAR(255) NOT NULL,
            dosage VARCHAR(100),
            form VARCHAR(100),
            instructions TEXT,
            quantity INT NOT NULL CHECK (quantity > 0),
            remaining_quantity INT NOT NULL CHECK (remaining_quantity >= 0),
            CONSTRAINT fk_medication_prescription FOREIGN KEY (prescription_id) REFERENCES "Prescription"(prescription_id) ON DELETE CASCADE
        );
        """,
        """
        CREATE TABLE "Schedule" (
            schedule_id SERIAL PRIMARY KEY,
            medication_id INT NOT NULL,
            time_of_day TIME NOT NULL,
            frequency VARCHAR(100) NOT NULL,
            days_of_week VARCHAR(50),
            active BOOLEAN DEFAULT TRUE,
            CONSTRAINT fk_schedule_medication FOREIGN KEY (medication_id) REFERENCES "Medication"(medication_id) ON DELETE CASCADE
        );
        """,
        """
        CREATE TABLE "Reminder" (
            reminder_id SERIAL PRIMARY KEY,
            schedule_id INT NOT NULL,
            reminder_time TIMESTAMP NOT NULL,
            status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'sent', 'missed', 'taken')),
            is_taken BOOLEAN DEFAULT FALSE,
            CONSTRAINT fk_reminder_schedule FOREIGN KEY (schedule_id) REFERENCES "Schedule"(schedule_id) ON DELETE CASCADE
        );
        """,
        """
        CREATE TABLE "ReminderLog" (
            log_id SERIAL PRIMARY KEY,
            reminder_id INT NOT NULL,
            taken_time TIMESTAMP NOT NULL,
            status VARCHAR(50) NOT NULL CHECK (status IN ('successful', 'skipped', 'missed')),
            notes TEXT,
            CONSTRAINT fk_reminder_log FOREIGN KEY (reminder_id) REFERENCES "Reminder"(reminder_id) ON DELETE CASCADE
        );
        """
    ]

    try:
        # Connect to the PostgreSQL database
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()

        # Execute each table creation command
        for command in commands:
            cur.execute(command)
        
        # Commit changes
        conn.commit()
        print("✅ Tables created successfully!")
        
        # Close connection
        cur.close()
        conn.close()

    except Exception as e:
        print(f"❌ Error creating tables: {e}")

if __name__ == "__main__":
    create_tables()
