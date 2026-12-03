# SupportBot AI

An intelligent customer service chatbot powered by Natural Language Processing (NLP), designed to automate customer support, answer frequently asked questions, track orders, manage customer interactions, and provide administrative analytics.

## Project Overview

SupportBot AI is a web-based customer support system that combines NLP-powered FAQ matching with customer account management, order tracking, human support escalation, and an administrative dashboard.

The chatbot uses TF-IDF vectorization and cosine similarity to identify the most relevant responses from its knowledge base, helping customers receive automated answers to common questions while allowing administrators to manage and monitor the support system.

## Key Features

- **AI-Powered Customer Support:** Automatically responds to customer inquiries using NLP-based FAQ matching.
- **Intelligent FAQ Matching:** Uses TF-IDF vectorization and cosine similarity to identify relevant knowledge-base responses.
- **Customer Authentication:** Customer registration, login, and account management.
- **Order Tracking:** Allows customers to check order statuses using their order codes.
- **Knowledge Base Management:** Administrators can create, edit, and manage FAQs and chatbot responses.
- **Human Support Escalation:** Enables customers to escalate unresolved inquiries to human support.
- **Conversation Management:** Provides administrators with tools to monitor customer conversations.
- **Analytics Dashboard:** Displays customer support metrics and chatbot performance insights.
- **Chatbot Evaluation:** Evaluates the NLP engine using labelled samples and performance metrics such as accuracy, precision, recall, and F1-score.

## NLP Model Evaluation

SupportBot AI's NLP engine was evaluated using a manually labelled dataset of 36 customer queries across 12 FAQ intent categories. Each category contains 3 evaluation samples.

The evaluation measures how effectively the chatbot maps customer queries to the expected FAQ intent using its TF-IDF-based matching system and cosine similarity.

### Baseline and Improved Evaluation Results

The following table compares the original evaluation results with the improved version after expanding the FAQ knowledge base and updating text preprocessing.

| Metric | Baseline Score | Improved Score |
|---|---:|---:|
| Evaluation Samples | 36 | 36 |
| Accuracy | 69.44% | 86.11% |
| Macro Precision | 70.38% | 90.83% |
| Macro Recall | 64.10% | 86.11% |
| Macro F1-score | 64.84% | 87.26% |
| Weighted F1-score | 70.24% | 87.26% |
| Average Confidence | 63.89% | 63.85% |
| Fallback Rate | 2.78% | 0.00% |

Accuracy increased from 69.44% to 86.11%, representing an improvement of 16.67 percentage points. Correct predictions increased from 25 to 31 out of 36 samples.

The accuracy improvement followed the addition of 48 alternative FAQ patterns across the 12 existing categories. Negation preservation was also retained as a preprocessing improvement, although it did not independently change the baseline metrics on these 36 samples.

### Baseline Per-Class Performance

The following table shows the original per-class evaluation results before the knowledge-base improvements.

| FAQ Intent | Precision | Recall | F1-score |
|---|---:|---:|---:|
| Business Hours | 100% | 100% | 100% |
| Delivery Duration | 50% | 66.67% | 57.14% |
| Delivery Coverage | 100% | 33.33% | 50% |
| Payment Methods | 75% | 100% | 85.71% |
| Product Catalogue | 66.67% | 66.67% | 66.67% |
| Installation Services | 50% | 33.33% | 40% |
| Return Policy | 66.67% | 66.67% | 66.67% |
| Refund Processing | 100% | 66.67% | 80% |
| Order Tracking | 40% | 66.67% | 50% |
| Greeting | 100% | 100% | 100% |
| Human Agent | 100% | 66.67% | 80% |
| Order Cancellation | 66.67% | 66.67% | 66.67% |

### Baseline Evaluation Screenshots

The following screenshots document the original baseline evaluation before the knowledge-base improvements.

#### Overall Metrics

![NLP Evaluation Metrics](static/images/screenshots/15_evaluation_metrics.png)

#### Per-Class Metrics

![Per-Class NLP Metrics](static/images/screenshots/16_evaluation_per_class_metrics.png)

#### Prediction Details

![NLP Prediction Details](static/images/screenshots/17_evaluation_prediction_details.png)

### Additional Challenge-Set Validation

A separate challenge set of 36 customer queries was used to explore how the chatbot handles alternative customer expressions across the 12 FAQ categories.

| Metric | Result |
|---|---:|
| Evaluation Samples | 36 |
| Accuracy | 63.89% |
| Macro Precision | 71.53% |
| Macro Recall | 63.89% |
| Macro F1-score | 62.94% |

These results indicate that the chatbot still has difficulty handling some unfamiliar expressions and distinguishing between similar FAQ intents.

**Evaluation caveat:** The challenge queries were developed after reviewing errors in the original evaluation. Consequently, this is an exploratory validation exercise rather than an independent, unbiased test of generalisation.

### Evaluation Insights and Limitations

- Expanding the FAQ knowledge base improved performance on the original evaluation dataset.
- Preserving negation words helps retain important meaning during text preprocessing.
- Delivery, returns, refunds, installation, and order-related questions still present opportunities for improvement.
- The original evaluation dataset contains only 36 manually constructed samples, with 3 examples per intent.
- The challenge-set results show that performance on the original evaluation does not necessarily translate to unfamiliar customer wording.
- Further testing with a larger, independently collected dataset is required before making claims about real-world performance.
- Word-level TF-IDF and cosine similarity remain the selected matching approach. Experimental character-based and hybrid approaches were not adopted because they did not provide consistent improvements.

## Application Screenshots

### 1. Landing Page

![SupportBot AI Landing Page](static/images/screenshots/01_landing_page.png)

### 2. Customer Chat Interface

#### Business Hours Inquiry

![Business Hours Response](static/images/screenshots/02_chat_business_hours.png)

#### Delivery FAQ

![Delivery FAQ Response](static/images/screenshots/03_chat_delivery_faq.png)

#### Fallback Response and Support Escalation

![Fallback and Escalation](static/images/screenshots/04_chat_fallback_and_escalation.png)

#### Order Tracking

![Order Tracking](static/images/screenshots/05_chat_order_tracking.png)

#### Invalid Order Code Handling

![Invalid Order Code](static/images/screenshots/06_chat_invalid_order_code.png)

### 3. Administrative Dashboard

#### Dashboard Overview and KPIs

![Admin Dashboard KPIs](static/images/screenshots/07_admin_dashboard_kpis.png)

#### Intent Analytics

![Dashboard Intent Analytics](static/images/screenshots/08_admin_dashboard_intents.png)

### 4. Knowledge Base Management

#### Knowledge Base Overview

![Knowledge Base Overview](static/images/screenshots/09_knowledge_base_overview.png)

#### FAQ Management

![Knowledge Base FAQ List](static/images/screenshots/10_knowledge_base_faq_list.png)

### 5. Order Management

![Order Management](static/images/screenshots/11_order_management.png)

### 6. Conversation Management

![Conversation Management](static/images/screenshots/12_conversations_management.png)

### 7. Human Support Escalations

![Support Escalations](static/images/screenshots/13_escalations_management.png)

### 8. Chatbot Evaluation

![Chatbot Evaluation](static/images/screenshots/14_chatbot_evaluation.png)

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Web Framework | Flask |
| Machine Learning / NLP | Scikit-learn, TF-IDF, Cosine Similarity |
| Natural Language Processing | NLTK |
| Database | MySQL |
| Database Environment | XAMPP |
| Data Analysis | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn |
| Frontend | HTML5, CSS3, JavaScript |
| Version Control | Git, GitHub |

## System Requirements

- Python 3.10 or higher
- XAMPP with MySQL
- Git
- Web browser
- Visual Studio Code (recommended)

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/EmmaOgah/SupportBot-AI.git
cd SupportBot-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment:

**Windows**

```bash
.venv\Scripts\activate
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Database

1. Start MySQL from the XAMPP Control Panel.
2. Open phpMyAdmin.
3. Import the database schema:

   `db/schema.sql`

4. Import the starter FAQ data:

   `db/seed_faqs.sql`

5. Import the expanded FAQ patterns:

   `db/add_nlp_faq_patterns.sql`

Run this migration after importing the schema and starter FAQ data. It adds 48 alternative FAQ patterns across the 12 existing FAQ categories. The migration checks for existing patterns before inserting, preventing duplicates when it is run again.

The seed file contains starter knowledge-base information that can be extended or modified through the administrative interface.

### 5. Configure Environment Variables

Copy `.env.example` to `.env` and configure the required environment variables.

Ensure you configure a secure `SECRET_KEY` and the appropriate database connection settings.

**Never commit your `.env` file or expose your credentials publicly.**

### 6. Create the Administrator Account

```bash
flask --app app create-admin
```

### 7. Download NLTK Resources (Optional)

```bash
python -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet')"
```

These resources support improved text preprocessing and lemmatization.

### 8. Run the Application

```bash
flask --app app run --debug
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## How the System Works

1. A customer submits a message through the chatbot interface.
2. The chatbot preprocesses the text.
3. TF-IDF converts the text into numerical representations.
4. Cosine similarity compares the incoming message against available FAQ questions.
5. The system identifies the most relevant response.
6. If the inquiry cannot be adequately resolved, the customer can access support escalation.
7. Administrators manage FAQs, orders, conversations, escalations, and chatbot performance through the dashboard.

## Order Tracking

Customers can track orders by submitting an order code in the format:

```text
ORD-YYYY-NNNN
```

The system checks the order against the customer's registered email address before returning order information.

## Security Features

- PBKDF2-SHA256 password hashing
- Server-side and client-side input validation
- Account lockout following repeated failed login attempts
- CSRF protection for state-changing requests
- Parameterized SQL queries
- HTTP-only session cookies
- SameSite=Lax cookie configuration

## Project Structure

```text
SupportBot-AI/
│
├── chatbot/                 # Chatbot and NLP logic
├── db/                      # Database schema and seed data
├── models/                  # Application models
├── routes/                   # Application routes
├── services/                  # Application services
├── static/
│   ├── images/
│   │   └── screenshots/      # Application screenshots
│   ├── css/
│   └── js/
├── templates/                 # HTML templates
├── utils/                     # Helper utilities
│
├── app.py                     # Flask application entry point
├── config.py                  # Application configuration
├── database.py                # Database connection utilities
├── requirements.txt            # Python dependencies
├── .env.example               # Environment configuration template
├── .gitignore
└── README.md
```

## Future Improvements

- Integration with external e-commerce platforms
- More advanced NLP models and semantic search
- Expanded chatbot training and evaluation datasets
- Additional analytics and reporting capabilities
- Real-time support agent communication
- Deployment to a cloud hosting platform

## Author

**Emma Ogah**

Computer Engineering | Data Science | Artificial Intelligence | Machine Learning

GitHub: [EmmaOgah](https://github.com/EmmaOgah)

---

*SupportBot AI — Intelligent customer support through automation and NLP.*
