# SupportBot AI

Intelligent customer service chatbot with NLP-based FAQ matching, order tracking,
human escalation and an administrative analytics dashboard.

## Technology

Python, Flask, scikit-learn (TF-IDF + cosine similarity), NLTK, MySQL (XAMPP),
pandas, NumPy, Matplotlib, Seaborn, HTML5/CSS3/JavaScript.

## Requirements

- Python 3.10+
- XAMPP with MySQL running (Apache optional)

## Setup

1. Create and activate a virtual environment.

       python -m venv .venv
       .venv\Scripts\activate      (Windows)
       source .venv/bin/activate   (macOS / Linux)

2. Install dependencies.

       pip install -r requirements.txt

3. Start MySQL from the XAMPP control panel.

4. Import the schema into MySQL (phpMyAdmin > Import, or CLI).

       mysql -u root -p < db/schema.sql
       mysql -u root -p < db/seed_faqs.sql

   The seed file contains the starter knowledge base content. It is regular
   business information and can be edited or extended from the admin UI.

5. Copy `.env.example` to `.env` and set a strong `SECRET_KEY`.

6. Create the administrator account.

       flask --app app create-admin

7. (Optional) Download NLTK corpora for lemmatisation. The pipeline works
   without them but benefits from the improved lemmatiser.

       python -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet')"

8. Run the application.

       flask --app app run --debug

   Open http://127.0.0.1:5000

## Usage

- Customers register, sign in and chat with the bot.
- Order status is returned when a customer sends an order code in the format
  `ORD-YYYY-NNNN` that belongs to their registered email address.
- Administrators add order records under Admin > Orders, manage the knowledge
  base under Admin > Knowledge Base, and review analytics under Admin > Dashboard.
- Administrators add labelled samples under Admin > Evaluation to obtain
  accuracy, precision, recall and F1 metrics for the NLP engine.

## Security

- Passwords hashed with PBKDF2-SHA256.
- Server-side and client-side input validation on registration and login.
- Account lockout after repeated failed login attempts.
- CSRF tokens on every state-changing request.
- Parameterised SQL statements throughout.
- Session cookies are HTTP-only and SameSite=Lax.