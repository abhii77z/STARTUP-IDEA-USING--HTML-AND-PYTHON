# Startup Idea Validator

A robust web application built with **Flask** and **MySQL** that validates startup ideas. The platform connects startup **Founders** (users who submit ideas) with industry **Validators** (experts who review and score proposals) under the supervision of a system **Admin**.

---

## 🚀 Features

### 👤 Founder Module
- **Account Registration & Profile Management**: Sign up, manage credentials, and update profiles.
- **Idea Submission**: Submit startup ideas specifying expertise field, age, education, and attaching pitch files/documents.
- **My Ideas Dashboard**: Track the real-time evaluation status (Pending, Approved, Rejected), view scores, and download review documents.
- **Feedback Portal**: Provide system ratings and feedback.

### 🔍 Validator Module
- **Pending/Approved Registration**: Account requires system administrator approval before accessing the validator dashboard.
- **Expertise Matching**: Automatically receives startup ideas that fall under the validator's specific domain of expertise.
- **Idea Review & Scoring**: Assess proposals across 5 dimensions: *Innovation, Feasibility, Market, Scalability, and Business Model*.
- **Review Uploads**: Upload feedback documents and issue formal approval or rejection reports (with email notifications sent automatically).

### ⚙️ Admin Module
- **System Dashboard & Analytics**: High-level metrics on total ideas, pending applications, approved validators, and total users.
- **Validator Onboarding**: Review, approve, and add validators.
- **Expertise Management**: Manage the dictionary of valid industry domains and expertise fields.
- **System Settings**: Configure global evaluation settings (e.g., maximum score limits and scale types).
- **Feedback Monitoring**: Review system ratings and testimonials submitted by founders.

---

## 📁 Repository Structure

The project structure is organized as follows:

```
HTML-startup/
│
├── app.py                      # Main Flask application (routes & business logic)
├── config.py                   # MySQL database connector helper class
├── requirement.txt             # Python dependencies list
├── Readme.md                   # Project documentation (this file)
│
├── templates/                  # Frontend HTML templates
│   ├── base.html               # Base layout
│   ├── home.html               # Landing page
│   ├── login.html              # Authentication portal
│   ├── signup.html             # Account registration page
│   │
│   ├── admin/                  # Admin portal views
│   │   ├── dashboard.html, validators.html, ideas.html, analytics.html, etc.
│   │
│   ├── founder/                # Founder portal views
│   │   ├── dashboard.html, create_idea.html, my_ideas.html, etc.
│   │
│   └── validator/              # Validator portal views
│       ├── dashboard.html, active_ideas.html, review_idea.html, etc.
│
└── static/                     # Static assets
    ├── css/                    # Stylesheets (style.css, modern_home.css)
    ├── images/                 # Theme images and system assets
    └── uploads/                # Pitch decks, reports, and review uploads
```

---

## 🛠️ Setup & Installation

### 1. Prerequisites
Ensure you have the following installed on your system:
- **Python 3.8+**
- **MySQL Server**

### 2. Configure Database
Create a MySQL database named `startup_validator` and run your SQL schema script to generate the tables (`login`, `users`, `validator`, `idea`, `approved_reviews`, `rejected_reviews`, `settings`, `feedback`, `expertise`).

### 3. Environment Configuration
Define your MySQL database credentials via environment variables or configure them directly in `config.py` / `app.py`:
- `MYSQL_HOST` (Default: `localhost`)
- `MYSQL_DATABASE` (Default: `startup_validator`)
- `MYSQL_USERNAME` (Default: `root`)
- `MYSQL_PASSWORD` (Default: empty)
- `SECRET_KEY` (Used for Flask session encryption)

### 4. Install Dependencies
Initialize a virtual environment and install the required Python packages:
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install dependencies
pip install -r requirement.txt
```

### 5. Running the Application
Launch the Flask development server:
```bash
python app.py
```
The application will run locally at **`http://localhost:5000`**.