# CareerPath AI

A skill-based career guidance web app. A student picks a field, rates their current skills, and the app shows which careers fit them best, which skills are missing, and what to improve next. Students can create an account and come back later to find their progress saved.

**Live demo:** https://arunprasath2006.pythonanywhere.com

> Hosted on a free plan, so the first load may be slow.

## Features

- 13 career fields and 44 careers, such as Information Technology, Agriculture, Hospitality, Media and Journalism, Architecture, Sports and Fitness and Public Service
- Rate your own skills and get a match score for every career in the chosen field
- Skill gap view: strong skills, skills to improve, and the priority of each missing skill
- Register and log in; passwords are stored only as a salted hash, never as plain text
- Progress (skills, roadmap ticks, scores) is saved on the server per student
- Works on phone and desktop

## Tech stack

| Part | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Security | Werkzeug password hashing, session cookies |
| Hosting | PythonAnywhere (free plan) |

## How it works

1. Careers, skills and their importance (1 to 5) are stored in SQLite and loaded by `seed.py`.
2. The student rates each skill from 0 to 3.
3. `matching.py` compares the student's levels with the importance of the skills each career needs and returns a match score, the strong skills and the skills to improve.
4. The frontend (`app.html`) shows the results and saves progress through the API.

## API endpoints

| Method | Route | What it does |
|---|---|---|
| GET | `/api/fields` | List all fields |
| GET | `/api/careers/<field>` | Careers and skills of a field |
| POST | `/api/match` | Match scores for a field |
| POST | `/api/gap` | Skill gap for one career |
| POST | `/api/register` | Create an account |
| POST | `/api/login` | Log in |
| POST | `/api/logout` | Log out |
| GET | `/api/me` | Current user |
| GET / POST | `/api/progress` | Load / save progress |

## Project structure

```
careerpath-ai/
├── app.py            # Flask server and API routes
├── database.py       # Database connection and schema
├── seed.py           # Fills the database with fields, careers and skills
├── matching.py       # Match score and skill gap logic
├── index.html        # Home page
├── app.html          # The main app
└── requirements.txt
```

## Run it on your computer

```bash
git clone https://github.com/arunprasath-2006/careerpath-ai.git
cd careerpath-ai
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser. The database is created automatically the first time the server starts.

## Screenshots

_Add screenshots here._

## What I learned

- Building a full flow: database, API, login and a frontend that talks to it
- Storing passwords safely with hashing
- Preparing a project for hosting: turning debug off, keeping the secret key out of the code, and serving only web files so the source code and database cannot be downloaded

## Author

**Arunprasath M**, B.Sc. Computer Science with Data Science student, Chennai
GitHub: [arunprasath-2006](https://github.com/arunprasath-2006)
