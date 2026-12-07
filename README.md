# ThoughtChain: Connect Ideas. Build Knowledge.

## Live Deployment
**Link:** [https://thoughtchain-dicdiquin.onrender.com](https://thoughtchain-dicdiquin.onrender.com)

## Core Features (PD4 Final)
* **Node Management:** Create, read, update, and delete thought nodes.
* **Node Linking:** Connect related nodes to form a chain.
* **Interactive Knowledge Map:** Drag, zoom, and pan a visual network of your thoughts.
* **Role-Based Access Control:** Admins (manual creation via /admin) and Members.
* **Search & Export:** Search by title and export your chain as a .txt file.
* **Password Reset:** Fully functional secure reset flow.

## Test Accounts (For Evaluation)
| Role | Username | Password |
| :--- | :--- | :--- |
| **Admin** | `admin_test` | `ThoughtChain2026!` |
| **Member** | `Jiovvanna` | `Joshua11032004` |

## Setup Instructions (Local Development)
1. Clone the repository.
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Create a `.env` file with your `SECRET_KEY` and `DATABASE_URL`.
6. Run migrations: `python manage.py migrate`
7. Start the server: `python manage.py runserver`

## Deployment Steps (Render)
1. Connected the GitHub repository to Render as a Web Service.
2. Set the Build Command: `pip install -r requirements.txt && python manage.py collectstatic --no-input`
3. Set the Start Command: `python manage.py migrate && gunicorn thoughtchain_dicdiquin_joshua_g8.wsgi:application`
4. Added Environment Variables on Render: `SECRET_KEY`, `DATABASE_URL`, and `DEBUG=False`.
