# ScrapSutra AI - Academic Project Report

## 1. Introduction
ScrapSutra AI is an innovative, AI-powered web platform aimed at modernizing household scrap collection and recycling. By leveraging artificial intelligence for scrap classification and a points-based incentive system, this platform encourages sustainable waste disposal habits.

## 2. Technical Architecture
The application implements a Monolithic Web Architecture using Python and Flask, allowing for rapid development and straightforward Server-Side Rendering (SSR) through Jinja2 templates.

### 2.1 Backend Layers
* **Framework:** Flask 3.0
* **Database:** SQLite managed via SQLAlchemy ORM
* **Authentication:** Flask-Login with secure `pbkdf2:sha256` password hashing
* **Email System:** Flask-Mail utilizing asynchronous threading for non-blocking SMTP transactions.

### 2.2 Frontend Layers
* **Rendering Engine:** Jinja2
* **Styling:** Custom CSS with Glassmorphism and modern UI components. FontAwesome is used for iconography.
* **Responsive Design:** Core Flexbox grids implemented directly into templates for cross-device compatibility.

### 2.3 AI Integration (Computer Vision)
The application utilizes Google Cloud Vision API to classify uploaded scrap images automatically. 
* **Confidence Threshold:** Only detections with an assigned confidence score $\ge 70\%$ are considered valid match candidates. 
* **Manual Override:** In cases where AI cannot determine the material with high confidence, users may opt to manually categorize their upload.

## 3. Database Schema
1. **User Object:** Tracks `name`, `email`, encrypted `password`, an integer `eco_score`, and role-based access tokens (`user` vs `admin`).
2. **ScrapUpload Object:** Links user IDs to image URLs and stores both the user-declared and AI-identified categories along with estimated weights, point bonuses, and authorization status (`pending`, `approved`, `rejected`).
3. **PickupRequest Object:** Associates user accounts with designated schedule dates, time blocks, and geographical addresses.

## 4. Workflows & State Machines
### Material Approval State Machine:
1. **Submission (Pending):** A user submits a scrap image. The system performs inline AI analysis.
2. **Verification (Admin review):** Administrators log in, review the uploaded photo against the AI labels, confirm the scrap classification, and enter the official physical weight.
3. **Distribution (Approved & Distributed):** Upon approval, the user's `eco_score` is automatically credited. An async email is dispatched to the user notifying them of their awarded points.

### Authorization Workflow:
All routes enforce `@login_required` hooks to protect against forced browsing. Administrative areas enforce localized `ensure_admin()` pre-flight checks validating `current_user.role`.

## 5. Security & Academic Integrity
* **Environment Configuration:** Sensitive SMTP keys and passwords are offloaded to OS-level environment variables (via `python-dotenv`).
* **Safe Parsing:** Werkzeug's `secure_filename()` is uniformly strictly applied to all user uploaded content to mitigate path traversal and execution threats.
* **SQL Injection:** Utilizing an implicit ORM layer completely insulates all parameter binds, avoiding dangerous raw cursor executions.

## 6. Future Scope
* Implementing true OAuth implementations.
* Transitioning from SQLite to PostgreSQL for broader scalability and horizontal concurrency.
* Developing a native mobile API client using standard JSON Web Tokens.
