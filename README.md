# 🔍 Campus Lost and Found Management System

A modern, responsive web application for managing lost and found items on campus. Built with Flask, SQLite, and Bootstrap 5.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 📌 Project Objectives

The primary objectives of this Campus Lost and Found Management System are:

1. **Streamline Lost Item Reporting** - Provide a centralized platform where students, faculty, and staff can easily report lost or found items with detailed descriptions and images.

2. **Facilitate Item Recovery** - Enable efficient matching between lost items and found items through a searchable database with filtering capabilities.

3. **Implement Secure Claim Verification** - Establish a claim process where item finders can verify ownership through proof descriptions before returning items.

4. **Provide Administrative Oversight** - Give campus administrators tools to manage users, monitor item reports, and resolve disputes.

5. **Ensure Accessibility** - Create a responsive, mobile-friendly interface accessible from any device on campus.

---

## 📚 Significance of the Study

### Problem Statement
Every year, thousands of personal belongings are lost on college and university campuses. Traditional lost and found systems rely on physical bulletin boards or manual record-keeping, which are:
- Inefficient and time-consuming
- Limited in reach and visibility
- Prone to human error and miscommunication
- Difficult to search through

### Impact and Benefits

| Stakeholder | Benefits |
|-------------|----------|
| **Students** | Quick reporting, easy browsing, claim tracking, higher recovery rates |
| **Faculty/Staff** | Efficient item management, reduced administrative burden |
| **Campus Security** | Centralized database, audit trails, statistical insights |
| **Administration** | Reduced operational costs, improved campus services |

### Key Contributions
- **Digital Transformation**: Modernizes the traditional lost and found process using web technology
- **Community Building**: Encourages honesty and mutual help within the campus community
- **Data-Driven Insights**: Provides statistics on commonly lost items, locations, and recovery rates
- **Scalable Solution**: Can be adopted by any educational institution with minimal customization

---

## ✨ Features

### 👤 User Features
- **User Registration & Authentication** - Secure signup/login with password hashing
- **Report Lost Items** - Submit lost item reports with photos, descriptions, and locations
- **Report Found Items** - Help return found items to their rightful owners
- **Browse & Search** - Filter items by type, category, and search keywords
- **Claim System** - Submit claims with proof of ownership
- **Personal Dashboard** - Track your reported items and claim statuses

### 🛡️ Admin Features
- **Admin Dashboard** - Overview statistics and pending claims
- **Manage Items** - View, update status, and delete items
- **Manage Users** - Promote/demote users, manage accounts
- **Manage Claims** - Approve or reject ownership claims

### 📱 Responsive Design
- Mobile-first responsive layout
- Collapsible navigation on mobile devices
- Adaptive tables and cards
- Touch-friendly forms and buttons

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/campus-lost-found.git
   cd campus-lost-found
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python user_account.py
   ```

4. **Open in browser**
   ```
   http://127.0.0.1:5000
   ```

---

## 🔐 Default Credentials

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | admin    | admin123  |

> ⚠️ **Important:** Change the default admin password in production!

---

## 📁 Project Structure

```
campus-lost-found/
├── user_account.py         # Main Flask application
├── admin.py                # Admin routes blueprint
├── database.py             # SQLite database operations
├── requirements.txt        # Python dependencies
├── campus_lost_found.db    # SQLite database (auto-generated)
│
├── templates/              # HTML templates
│   ├── base.html           # Base layout
│   ├── index.html          # Homepage
│   ├── login.html          # Login page
│   ├── register.html       # Registration page
│   ├── dashboard.html      # User dashboard
│   ├── items.html          # Browse items
│   ├── item_detail.html    # Item details
│   ├── report_item.html    # Report lost/found
│   ├── my_claims.html      # User claims
│   ├── error.html          # Error pages
│   └── admin/              # Admin templates
│       ├── dashboard.html
│       ├── items.html
│       ├── users.html
│       └── claims.html
│
└── static/                 # Static assets
    ├── css/
    │   └── style.css       # Custom styles
    ├── js/
    │   └── main.js         # JavaScript utilities
    └── uploads/            # Uploaded images
```

---

## 🗄️ Database Schema

### Users Table
| Column        | Type     | Description           |
|---------------|----------|-----------------------|
| id            | INTEGER  | Primary key           |
| username      | TEXT     | Unique username       |
| email         | TEXT     | Unique email          |
| password_hash | TEXT     | Hashed password       |
| full_name     | TEXT     | User's full name      |
| phone         | TEXT     | Contact number        |
| role          | TEXT     | 'user' or 'admin'     |
| created_at    | TIMESTAMP| Registration date     |

### Items Table
| Column          | Type     | Description                |
|-----------------|----------|----------------------------|
| id              | INTEGER  | Primary key                |
| title           | TEXT     | Item name                  |
| description     | TEXT     | Detailed description       |
| category        | TEXT     | Item category              |
| location        | TEXT     | Where lost/found           |
| date_lost_found | DATE     | Date of incident           |
| item_type       | TEXT     | 'lost' or 'found'          |
| status          | TEXT     | 'active', 'claimed', etc.  |
| image_path      | TEXT     | Uploaded image filename    |
| reporter_id     | INTEGER  | FK to users                |
| created_at      | TIMESTAMP| Report date                |

### Claims Table
| Column            | Type     | Description              |
|-------------------|----------|--------------------------|
| id                | INTEGER  | Primary key              |
| item_id           | INTEGER  | FK to items              |
| claimer_id        | INTEGER  | FK to users              |
| message           | TEXT     | Claim message            |
| proof_description | TEXT     | Ownership proof          |
| status            | TEXT     | 'pending', 'approved', 'rejected' |
| created_at        | TIMESTAMP| Claim date               |
| resolved_at       | TIMESTAMP| Resolution date          |

## 📋 How to Claim an Item (Item Owner Process)

When someone reports finding your lost item, here's how the claim process works:

### For the Claimant (Person who lost the item)
1. **Browse Items** - Go to the "Browse Items" page and filter by "Found" items
2. **Find Your Item** - Look for your item by searching or filtering by category
3. **View Item Details** - Click "View Details" on the item
4. **Submit Claim** - Click "Claim This Item" button
5. **Provide Proof** - Fill out the claim form:
   - **Message**: Explain why this item belongs to you
   - **Proof of Ownership**: Describe unique features, contents, scratches, stickers, or any identifying marks
6. **Wait for Approval** - The item reporter will review your claim

### For the Item Reporter (Person who found the item)
1. **Go to Dashboard** - View your reported items
2. **Check Claims** - Click on an item to see pending claims
3. **Review Claims** - Check each claim's message and proof of ownership
4. **Approve/Reject** - Click ✓ to approve or ✗ to reject claims
5. **Contact Claimant** - Once approved, coordinate item return via email

### Claim Status
| Status   | Description                              |
|----------|------------------------------------------|
| Pending  | Awaiting review by item reporter         |
| Approved | Ownership verified, item returned        |
| Rejected | Claim was not accepted                   |

---

## 🎨 Item Categories

- Electronics
- Books & Documents
- Clothing
- Accessories
- Keys
- ID Cards
- Bags & Wallets
- Sports Equipment
- Other

---

## 🛠️ Tech Stack

| Component   | Technology                        |
|-------------|-----------------------------------|
| Backend     | Flask 3.0, Python 3.8+            |
| Database    | SQLite                            |
| Frontend    | HTML5, CSS3, JavaScript           |
| UI Framework| Bootstrap 5.3                     |
| Icons       | Bootstrap Icons                   |
| Fonts       | Inter (Google Fonts)              |
| Auth        | Werkzeug (password hashing)       |

---

## 📡 API Routes

### Public Routes
| Method | Route              | Description           |
|--------|--------------------|-----------------------|
| GET    | `/`                | Homepage              |
| GET    | `/items`           | Browse all items      |
| GET    | `/item/<id>`       | View item details     |
| GET/POST| `/login`          | User login            |
| GET/POST| `/register`       | User registration     |
| GET    | `/logout`          | Logout                |

### User Routes (Login Required)
| Method | Route                | Description           |
|--------|----------------------|-----------------------|
| GET    | `/dashboard`         | User dashboard        |
| GET/POST| `/report/<type>`    | Report lost/found     |
| POST   | `/claim/<id>`        | Submit claim          |
| GET    | `/my-claims`         | View user's claims    |
| GET    | `/resolve-claim/<id>/<status>` | Resolve claim |
| GET    | `/delete-item/<id>`  | Delete item           |

### Admin Routes (Admin Only)
| Method | Route                      | Description          |
|--------|----------------------------|----------------------|
| GET    | `/admin`                   | Admin dashboard      |
| GET    | `/admin/items`             | Manage items         |
| GET    | `/admin/users`             | Manage users         |
| GET    | `/admin/claims`            | Manage claims        |
| GET    | `/admin/items/<id>/status/<s>` | Update item status |
| GET    | `/admin/users/<id>/role/<r>`   | Update user role   |

---

## 🔧 Configuration

Edit `user_account.py` to modify:

```python
app.secret_key = 'your-secret-key-here'  # Change in production
app.config['UPLOAD_FOLDER'] = 'path/to/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
```

---

## 🚢 Deployment

### Option 1: Quick Public URL with Ngrok (Free)

Get a public URL in minutes:

1. **Sign up for free:** https://dashboard.ngrok.com/signup
2. **Install ngrok:**
   ```bash
   # Windows
   winget install ngrok.ngrok
   
   # Or download from https://ngrok.com/download
   ```
3. **Add your authtoken:**
   ```bash
   ngrok config add-authtoken YOUR_TOKEN_HERE
   ```
4. **Run your Flask app:**
   ```bash
   python user_account.py
   ```
5. **Start ngrok tunnel:**
   ```bash
   ngrok http 5000
   ```
6. **Share your public URL:** Copy the `https://xxxx.ngrok.io` link

### Option 2: Deploy to PythonAnywhere (Free Tier)

1. Create account at https://www.pythonanywhere.com
2. Upload project files via Files tab
3. Create new Web app → Flask → Python 3.8+
4. Set source code path to your project folder
5. Configure WSGI file to import your app

### Option 3: Deploy to Render (Free Tier)

1. Push code to GitHub
2. Create account at https://render.com
3. New → Web Service → Connect your repo
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `gunicorn user_account:app`

### Option 4: Production Server

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn (Linux/Mac)
gunicorn -w 4 -b 0.0.0.0:8000 user_account:app

# For Windows, use Waitress
pip install waitress
waitress-serve --port=8000 user_account:app
```

---

## 📄 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

**Campus Lost & Found Management System**

---

## 🙏 Acknowledgments

- [Flask](https://flask.palletsprojects.com/)
- [Bootstrap](https://getbootstrap.com/)
- [Bootstrap Icons](https://icons.getbootstrap.com/)
- [Google Fonts - Inter](https://fonts.google.com/specimen/Inter)
