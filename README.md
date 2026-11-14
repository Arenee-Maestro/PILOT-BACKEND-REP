Backend-practice-project


Project:
Life Routines


Project-Goal:
For full-time employed parents who have a need for scheduled checklist
items that represent events and tasks  tied to important dates. The checklist allow
to add events, add important dates, set alerts and mark items complete. With a set
anticipated future the parent can rely on guidance and true reliance of structure for
organized time. Such as birthdays and school break dates and vacations.


Core Resources:
Scheduled items and/or tasks owned by that parent user


Setup:

Install Python3 version:
Python 3.9+

Clone Repository Commands: 
git clone https://github.com/Arenee-Maestro/PILOT-BACKEND-REP.git 
cd backend-project

Create Virtual Environment Command:
python3 -m venv .venv

Activate Virtual Environment Command:
(Using macOS/Linux) source .venv/bin/activate

Install Dependencies:
pip3 install -r requirements.txt


Environment Variables:

Copy Example FIle to Create Own Local .env:
cp .env.example .env

(Replace/Update values in new own local .env
with personal secrets and settings)

.env Values:
SECRET_KEY = Flask Secret key for session/security features
JWT_SECRET_KEY = Secret key to sign JWT tokens
DATABASE_URL = Database connection string for dev db

(DO NOT COMMIT .env)

.gitignor document should list .env & .env should stay local

(.gitignore IS OKAY TO COMMIT)


Migrations:

Apply Existing Migrations:
(with virtual environment activated)
Run command:  flask db upgrade
(command allows to create/update dev db)
