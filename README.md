# 🎢 ThrillZone - Amusement Park Management System

A Django-based web application developed as an MCA Final Year Project to simplify amusement park management. The system enables visitors to book tickets online, participate in quizzes, submit feedback, report lost items, and access ride information, while providing administrators with tools to manage park operations efficiently.

---

## 📌 Features

### 👤 User Module
- User Registration & Login
- View Ride Information
- Online Ticket Booking
- Dummy Payment Gateway
- Ticket Verification
- Quiz-Based Free Ticket Feature
- Submit Feedback with Images
- Lost & Found Reporting
- Safety Guidelines

### 🔐 Admin Module
- Admin Login
- View Ticket Bookings
- Manage Ride Information
- View Customer Feedback
- Manage Lost & Found Reports
- Manage Quiz Questions
- Ticket Verification

---

## 🛠 Technologies Used

### Backend
- Python
- Django

### Frontend
- HTML5
- CSS3
- JavaScript

### Database
- SQLite

### Tools
- Visual Studio Code
- Git
- GitHub

---

## 📁 Project Structure

```
THRILLZONE/
│
├── thrill_zone/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── admin.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│
├── thrillzone_project/
│   ├── settings.py
│   ├── urls.py
│
├── media/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Installation

### Clone the Repository

```bash
git clone https://github.com/sreepoojapd/THRILLZONE.git
```

Move into the project directory.

```bash
cd THRILLZONE
```

---

### Create Virtual Environment

Windows

```bash
python -m venv venv
venv\Scripts\activate
```

Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🗄 Database Setup

The database file **`thrillzone_db.db`** is **not included** in this repository.

Create a new SQLite database named:

```
thrillzone_db.db
```

Execute the following SQL statements to create the required tables.

---

### Registration Table

```sql
CREATE TABLE registration (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    password TEXT
);
```

---

### Ride Details

```sql
CREATE TABLE ride_details (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ride_name TEXT NOT NULL,
    ride_info TEXT,
    ride_image TEXT
);
```

---

### Ticket Booking

```sql
CREATE TABLE ticket_booking (
    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    num_adults INTEGER DEFAULT 1,
    num_children INTEGER DEFAULT 0,
    food TEXT,
    ticket_id TEXT,
    delivery_location TEXT,
    payment_status TEXT DEFAULT 'Pending'
        CHECK(payment_status IN ('Pending','Paid','Failed')),
    booking_date TEXT DEFAULT (DATE('now')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount REAL DEFAULT 0,
    is_verified INTEGER DEFAULT 0,
    FOREIGN KEY(user_id) REFERENCES registration(id)
);
```

---

### Feedback

```sql
CREATE TABLE feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    rating INTEGER NOT NULL,
    comment TEXT,
    photo TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES registration(id)
);
```

---

### Lost Items

```sql
CREATE TABLE lost_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    photo TEXT,
    user_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES registration(id)
);
```

---

### Lost Comments

```sql
CREATE TABLE lost_comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lost_item_id INTEGER NOT NULL,
    comment TEXT NOT NULL,
    user_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(lost_item_id) REFERENCES lost_items(id) ON DELETE CASCADE,
    FOREIGN KEY(user_id) REFERENCES registration(id) ON DELETE CASCADE
);
```

---

### Quiz Questions

```sql
CREATE TABLE quiz_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    option1 TEXT NOT NULL,
    option2 TEXT NOT NULL,
    option3 TEXT NOT NULL,
    option4 TEXT NOT NULL,
    correct_option INTEGER NOT NULL
        CHECK(correct_option BETWEEN 1 AND 4)
);
```

---

### Quiz Attempts

```sql
CREATE TABLE quiz_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    score INTEGER,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id),
    FOREIGN KEY(user_id) REFERENCES registration(id) ON DELETE CASCADE
);
```

---

## ▶️ Run the Project

```bash
python manage.py runserver
```

Open your browser:

```
http://127.0.0.1:8000/
```

---

## 📸 Screenshots

You can add screenshots of the application inside a folder named **screenshots**.

Suggested screenshots:

- Home Page
- User Registration
- User Login
- Ticket Booking
- Dummy Payment
- Ticket Confirmation
- Lost & Found
- Feedback
- Quiz
- Admin Dashboard

---

## ⭐ Future Enhancements

- Online Payment Gateway Integration
- QR Code Ticket Verification
- Email Ticket Confirmation
- Ride Availability Tracking
- Mobile Responsive Design
- Notification System
- User Profile Management
- Analytics Dashboard

---

## 👩‍💻 Author

**SREEPOOJA P D**

Master of Computer Applications (MCA)

---

## 📄 License

This project was developed for educational purposes as part of the MCA curriculum.
