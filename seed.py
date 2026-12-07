from database import get_db, SCHEMA

DATA = {
 "Engineering": {
  "Mechanical Engineer": {"Maths":4,"CAD":5,"Thermodynamics":4,"Problem solving":5,"Teamwork":3},
  "Civil Engineer": {"Maths":4,"Structural analysis":5,"CAD":4,"Project management":4,"Site safety":3},
  "Software Engineer": {"Programming":5,"Problem solving":5,"Databases":4,"Git":3,"Teamwork":3},
  "Electrical Engineer": {"Circuit design":5,"Maths":4,"Problem solving":4,"Safety standards":4,"Teamwork":3}},
 "Healthcare": {
  "Nurse": {"Patient care":5,"Empathy":5,"Attention to detail":4,"Communication":4,"Teamwork":4},
  "Pharmacist": {"Pharmacology":5,"Attention to detail":5,"Communication":3,"Ethics":4,"Record keeping":3},
  "Physiotherapist": {"Anatomy":5,"Patient care":4,"Empathy":4,"Communication":4,"Fitness knowledge":3},
  "Lab Technician": {"Lab techniques":5,"Attention to detail":5,"Record keeping":4,"Safety standards":4,"Teamwork":2}},
 "Business": {
  "Marketing Executive": {"Communication":5,"Creativity":4,"Social media":4,"Market research":4,"Spreadsheets":3},
  "HR Executive": {"Communication":5,"Recruitment":4,"Empathy":4,"Labour law basics":3,"Organisation":4},
  "Financial Analyst": {"Accounting":5,"Spreadsheets":5,"Analysis":4,"Communication":3,"Attention to detail":4},
  "Operations Manager": {"Leadership":5,"Planning":5,"Problem solving":4,"Communication":4,"Spreadsheets":3}},
 "Design": {
  "Graphic Designer": {"Creativity":5,"Design tools":5,"Typography":4,"Communication":3,"Portfolio building":4},
  "UI/UX Designer": {"Design tools":5,"User research":5,"Creativity":4,"Prototyping":4,"Communication":3},
  "Interior Designer": {"Creativity":5,"CAD":4,"Space planning":5,"Client handling":4,"Budgeting":3},
  "Content Creator": {"Writing":5,"Creativity":5,"Social media":4,"Video editing":3,"Consistency":3}},
 "Education": {
  "School Teacher": {"Subject knowledge":5,"Communication":5,"Patience":4,"Lesson planning":4,"Technology use":3},
  "Corporate Trainer": {"Presentation":5,"Communication":5,"Content design":4,"Subject knowledge":4,"Feedback skills":3},
  "Academic Counsellor": {"Empathy":5,"Communication":5,"Listening":4,"Career knowledge":4,"Organisation":3}},
 "Law": {
  "Legal Associate": {"Legal research":5,"Writing":5,"Critical thinking":5,"Public speaking":3,"Ethics":4},
  "Compliance Officer": {"Regulations knowledge":5,"Attention to detail":5,"Ethics":4,"Communication":3,"Reporting":4},
  "Paralegal": {"Legal research":4,"Drafting":4,"Organisation":5,"Attention to detail":4,"Communication":3}},
 "Information Technology": {
  "Data Analyst": {"SQL":5,"Excel":5,"Python":4,"Data visualisation":4,"Statistics":4},
  "Technical Support Engineer": {"Troubleshooting":5,"Communication":5,"Operating systems":4,"Networking basics":3,"Ticketing tools":3},
  "Software Tester": {"Manual testing":5,"Test case writing":5,"Attention to detail":4,"SQL":3,"Bug reporting":4},
  "Junior Data Scientist": {"Python":5,"Statistics":5,"Machine learning":5,"SQL":3,"Data visualisation":3}},
 "Agriculture": {
  "Agricultural Officer": {"Crop science":5,"Soil management":4,"Communication":4,"Farm planning":4,"Government schemes":3},
  "Horticulturist": {"Plant science":5,"Soil management":4,"Pest management":4,"Record keeping":3,"Teamwork":2},
  "Food Quality Inspector": {"Food safety":5,"Attention to detail":5,"Lab techniques":4,"Record keeping":4,"Regulations knowledge":3}},
 "Hospitality": {
  "Hotel Front Office Executive": {"Communication":5,"Customer service":5,"Computer skills":3,"Problem solving":4,"Languages":3},
  "Event Coordinator": {"Planning":5,"Organisation":5,"Communication":4,"Budgeting":3,"Teamwork":4},
  "Chef": {"Cooking techniques":5,"Food safety":5,"Creativity":4,"Time management":4,"Teamwork":4}},
 "Media and Journalism": {
  "Journalist": {"Writing":5,"Research":5,"Interviewing":4,"Ethics":4,"Social media":3},
  "Video Editor": {"Video editing":5,"Creativity":4,"Storytelling":4,"Design tools":3,"Time management":3},
  "Public Relations Executive": {"Communication":5,"Writing":4,"Social media":4,"Networking":4,"Crisis handling":3}},
 "Architecture": {
  "Architect": {"CAD":5,"Space planning":5,"Creativity":4,"Building regulations":4,"Communication":3},
  "Urban Planner": {"Research":4,"Space planning":4,"Mapping tools":4,"Policy knowledge":4,"Communication":4},
  "Quantity Surveyor": {"Cost estimation":5,"Maths":4,"Contracts":4,"Spreadsheets":4,"Attention to detail":4}},
 "Sports and Fitness": {
  "Fitness Trainer": {"Fitness knowledge":5,"Communication":4,"Motivation skills":4,"Anatomy":4,"Nutrition basics":3},
  "Sports Coach": {"Sport technique":5,"Leadership":5,"Communication":4,"Planning":3,"Patience":3},
  "Sports Manager": {"Planning":5,"Organisation":4,"Communication":4,"Budgeting":3,"Leadership":4}},
 "Public Service": {
  "Civil Services Aspirant": {"General knowledge":5,"Writing":5,"Current affairs":5,"Time management":4,"Ethics":4},
  "Bank Probationary Officer": {"Maths":5,"Reasoning":5,"English":4,"Banking awareness":4,"Communication":3},
  "Social Worker": {"Empathy":5,"Communication":5,"Counselling":4,"Community knowledge":4,"Record keeping":3}}
}

def run():
    db = get_db()
    db.executescript(SCHEMA)
    skill_ids = {}
    for field, careers in DATA.items():
        fid = db.execute("INSERT INTO fields(name) VALUES (?)", (field,)).lastrowid
        for career, req in careers.items():
            cid = db.execute("INSERT INTO careers(field_id,name,description) VALUES (?,?,?)",
                             (fid, career, f"{career} career path in {field}.")).lastrowid
            for skill, imp in req.items():
                if skill not in skill_ids:
                    skill_ids[skill] = db.execute("INSERT INTO skills(name) VALUES (?)", (skill,)).lastrowid
                db.execute("INSERT INTO career_skills VALUES (?,?,?)", (cid, skill_ids[skill], imp))
    db.commit()
    print(f"Seeded {len(DATA)} fields, {sum(len(c) for c in DATA.values())} careers, {len(skill_ids)} skills.")

if __name__ == "__main__":
    run()
