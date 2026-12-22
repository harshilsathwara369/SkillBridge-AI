"""Offline recommendation engine. Used automatically when Gemini is unavailable,
so the app always returns a useful plan (and works in demos without internet)."""
from schemas.recommendations import RecommendationResponse, RoadmapDay, SkillRecommendation

RESOURCES = {
    "Python": ["Python Tutorial - docs.python.org/3/tutorial", "Automate the Boring Stuff - automatetheboringstuff.com"],
    "Java": ["Dev.java Learn - dev.java/learn", "Java Programming - MOOC.fi"],
    "JavaScript": ["MDN JavaScript Guide - developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "javascript.info"],
    "TypeScript": ["TypeScript Handbook - typescriptlang.org/docs/handbook"],
    "C++": ["LearnCpp - learncpp.com"],
    "Go": ["A Tour of Go - go.dev/tour"],
    "Rust": ["The Rust Book - doc.rust-lang.org/book"],
    "Kotlin": ["Kotlin Docs - kotlinlang.org/docs"],
    "HTML": ["MDN Learn HTML - developer.mozilla.org/en-US/docs/Learn/HTML"],
    "CSS": ["MDN Learn CSS - developer.mozilla.org/en-US/docs/Learn/CSS"],
    "React": ["React Learn - react.dev/learn"],
    "Angular": ["Angular Tutorials - angular.dev/tutorials"],
    "Vue.js": ["Vue Guide - vuejs.org/guide"],
    "Next.js": ["Next.js Learn - nextjs.org/learn"],
    "Tailwind CSS": ["Tailwind Docs - tailwindcss.com/docs"],
    "Redux": ["Redux Essentials - redux.js.org/tutorials/essentials"],
    "Node.js": ["Node.js Learn - nodejs.org/en/learn"],
    "Express.js": ["Express Guide - expressjs.com/en/guide"],
    "FastAPI": ["FastAPI Tutorial - fastapi.tiangolo.com/tutorial"],
    "Django": ["Django Tutorial - docs.djangoproject.com/en/stable/intro/tutorial01"],
    "Flask": ["Flask Quickstart - flask.palletsprojects.com"],
    "Spring Boot": ["Spring Guides - spring.io/guides"],
    "GraphQL": ["Learn GraphQL - graphql.org/learn"],
    "REST API": ["MDN HTTP Overview - developer.mozilla.org/en-US/docs/Web/HTTP", "Postman Learning Center - learning.postman.com"],
    "SQL": ["SQLBolt - sqlbolt.com", "Mode SQL Tutorial - mode.com/sql-tutorial"],
    "MySQL": ["MySQL Tutorial - dev.mysql.com/doc"],
    "PostgreSQL": ["PostgreSQL Tutorial - postgresql.org/docs/current/tutorial.html"],
    "MongoDB": ["MongoDB University - learn.mongodb.com"],
    "Redis": ["Redis Learn - redis.io/learn"],
    "Firebase": ["Firebase Docs - firebase.google.com/docs"],
    "Git": ["Learn Git Branching - learngitbranching.js.org", "Pro Git Book - git-scm.com/book"],
    "GitHub": ["GitHub Skills - skills.github.com"],
    "Docker": ["Docker Get Started - docs.docker.com/get-started"],
    "Kubernetes": ["Kubernetes Tutorials - kubernetes.io/docs/tutorials"],
    "AWS": ["AWS Skill Builder - skillbuilder.aws"],
    "Azure": ["Microsoft Learn Azure - learn.microsoft.com/training/azure"],
    "Linux": ["Linux Journey - linuxjourney.com"],
    "Terraform": ["HashiCorp Terraform Tutorials - developer.hashicorp.com/terraform/tutorials"],
    "GitHub Actions": ["GitHub Actions Docs - docs.github.com/actions"],
    "Machine Learning": ["Kaggle Learn - kaggle.com/learn", "scikit-learn User Guide - scikit-learn.org/stable/user_guide.html"],
    "Deep Learning": ["PyTorch Tutorials - pytorch.org/tutorials", "TensorFlow Tutorials - tensorflow.org/tutorials"],
    "TensorFlow": ["TensorFlow Tutorials - tensorflow.org/tutorials"],
    "PyTorch": ["PyTorch Tutorials - pytorch.org/tutorials"],
    "Scikit-learn": ["scikit-learn User Guide - scikit-learn.org/stable/user_guide.html"],
    "Pandas": ["Pandas Getting Started - pandas.pydata.org/docs/getting_started", "Kaggle Pandas course - kaggle.com/learn/pandas"],
    "NumPy": ["NumPy Learn - numpy.org/learn"],
    "Power BI": ["Microsoft Learn Power BI - learn.microsoft.com/training/powerplatform/power-bi"],
    "Tableau": ["Tableau Learning - tableau.com/learn"],
    "Data Structures": ["NeetCode Roadmap - neetcode.io/roadmap", "GeeksforGeeks DSA - geeksforgeeks.org/dsa"],
    "Algorithms": ["NeetCode Roadmap - neetcode.io/roadmap", "CS50 - cs50.harvard.edu"],
    "OOP": ["Refactoring Guru - refactoring.guru/design-patterns"],
    "Design Patterns": ["Refactoring Guru - refactoring.guru/design-patterns"],
    "System Design": ["System Design Primer - github.com/donnemartin/system-design-primer"],
    "Operating Systems": ["OSTEP - pages.cs.wisc.edu/~remzi/OSTEP"],
    "DBMS": ["CMU Database Course - youtube.com/@CMUDatabaseGroup"],
    "Computer Networks": ["Computer Networking: A Top-Down Approach (Kurose & Ross)"],
    "Flutter": ["Flutter Docs - docs.flutter.dev"],
    "Android": ["Android Developers - developer.android.com/courses"],
    "React Native": ["React Native Docs - reactnative.dev/docs/getting-started"],
    "Agile": ["Scrum Guide - scrumguides.org"],
    "Testing": ["Testing Library / Jest / PyTest official docs"],
}

PROJECTS = {
    "Programming Languages": ["Build a command-line tool in {skill} (for example a task or expense tracker) and publish it on GitHub.",
                              "Solve 20 beginner-to-medium practice problems in {skill} and keep notes."],
    "Frontend": ["Build a responsive portfolio or dashboard page using {skill}.",
                 "Clone one page of a real website using {skill} to practise layouts and components."],
    "Backend": ["Build a small CRUD API with {skill} including validation and error handling.",
                "Add authentication and pagination to an API built with {skill}."],
    "Databases": ["Design a schema for a student or library system using {skill} and write 15 real queries.",
                  "Connect a small app to {skill} and document the data model."],
    "DevOps & Cloud": ["Set up {skill} for one of your existing projects and write a short README about it.",
                       "Automate a build/deploy workflow using {skill}."],
    "Data & AI": ["Analyse a public Kaggle dataset using {skill} and publish a notebook with insights.",
                  "Build a mini project that uses {skill} end-to-end and write a short report."],
    "Core CS": ["Implement 15 classic problems related to {skill} and explain the time complexity of each.",
                "Write a short blog or notes page explaining {skill} with examples."],
    "Practices & Testing": ["Apply {skill} to one of your existing projects and show the before/after in the README."],
    "Mobile": ["Build a simple 3-screen app using {skill} (list, detail, form)."],
}

REASONS = {
    "High": "{skill} appears prominently in the job requirements and is a core skill for the {role} role.",
    "Medium": "{skill} is requested by the job description and will make your profile noticeably stronger for the {role} role.",
    "Low": "{skill} is a useful supporting skill for the {role} role - learn it after the higher priority gaps.",
}


def _resources(skill: str) -> list[str]:
    return RESOURCES.get(skill) or [
        f"Official {skill} documentation (search: '{skill} getting started')",
        f"roadmap.sh - find the {skill} learning path",
        f"freeCodeCamp / YouTube beginner course for {skill}",
    ]


def build_fallback_recommendations(target_role: str, existing: list[str], missing_details: list[dict]) -> RecommendationResponse:
    recs = []
    for item in missing_details:
        skill, cat, prio = item["name"], item["category"], item["priority"]
        recs.append(
            SkillRecommendation(
                skill=skill,
                priority=prio,
                reason=REASONS[prio].format(skill=skill, role=target_role),
                beginner_action=f"Spend 30 minutes on the official getting-started guide for {skill}, then build and run one tiny example yourself.",
                project_ideas=[p.format(skill=skill) for p in PROJECTS.get(cat, PROJECTS["Data & AI"])][:2],
                learning_resources=_resources(skill)[:3],
            )
        )

    focus = [r.skill for r in recs[:6]]
    roadmap: list[RoadmapDay] = []
    foundation = ", ".join(existing[:3]) if existing else "your current skills"

    roadmap.append(RoadmapDay(day=1, topic="Plan and set up", tasks=[
        f"Review your gap list for {target_role}: " + (", ".join(focus) if focus else "no gaps found"),
        "Create a GitHub repository for your learning projects and set up your editor/tools."],
        expected_outcome="A clear plan, working environment and an empty learning repository."))
    roadmap.append(RoadmapDay(day=2, topic="Revise your foundation", tasks=[
        f"Quickly revise {foundation} - these are the base for the new skills.",
        "Write a one-page checklist of what you want to be able to do after 30 days."],
        expected_outcome="Confidence in your existing foundation and a measurable 30-day goal."))

    learn_days = list(range(3, 23))  # 20 learning days
    if focus:
        per = max(2, len(learn_days) // len(focus))
        idx = 0
        for si, skill in enumerate(focus):
            block = learn_days[idx: idx + per] if si < len(focus) - 1 else learn_days[idx:]
            idx += per
            for bi, day in enumerate(block):
                if bi == 0:
                    topic, tasks, out = (f"{skill}: fundamentals", [
                        f"Follow: {_resources(skill)[0]}",
                        f"Write short notes on the 5 most important concepts of {skill}."],
                        f"You can explain the basics of {skill} in your own words.")
                elif bi == len(block) - 1:
                    topic, tasks, out = (f"{skill}: mini project", [
                        recs[si].project_ideas[0] if recs[si].project_ideas else f"Build a mini project with {skill}.",
                        "Push the code and a short README to GitHub."],
                        f"A published mini project that demonstrates {skill}.")
                else:
                    topic, tasks, out = (f"{skill}: hands-on practice", [
                        f"Do 3-5 practical exercises with {skill} without copying code.",
                        "Fix every error you hit and note what caused it."],
                        f"Practical, hands-on confidence with {skill}.")
                roadmap.append(RoadmapDay(day=day, topic=topic, tasks=tasks, expected_outcome=out))
    else:
        for day in learn_days:
            roadmap.append(RoadmapDay(day=day, topic="Strengthen your portfolio", tasks=[
                "Improve one existing project: tests, README, deployment.", "Practise 2 coding problems."],
                expected_outcome="A more polished project and sharper problem solving."))

    for day in range(23, 28):
        n = day - 22
        roadmap.append(RoadmapDay(day=day, topic=f"Capstone project - part {n} of 5", tasks=[
            f"Build a {target_role}-style project that combines " + (", ".join(focus[:3]) if focus else "your skills") + ".",
            "Commit daily with clear messages."],
            expected_outcome=("A working capstone project" if n == 5 else "Visible progress on the capstone project")))
    roadmap.append(RoadmapDay(day=28, topic="Revise and fill gaps", tasks=[
        "Revisit your weakest topic from your notes.", "Add tests or documentation to the capstone project."],
        expected_outcome="Your weakest topic is now solid."))
    roadmap.append(RoadmapDay(day=29, topic="Update resume and GitHub", tasks=[
        "Add the new skills and the capstone project to your resume with measurable results.",
        "Pin your best repositories and polish READMEs."],
        expected_outcome="A resume and GitHub profile that reflect your new skills."))
    roadmap.append(RoadmapDay(day=30, topic="Mock interview and review", tasks=[
        "Answer 10 interview questions about the new skills out loud.", "Plan your next 30 days."],
        expected_outcome="Interview-ready explanations for every new skill."))

    roadmap.sort(key=lambda d: d.day)
    summary = (
        f"Your resume already covers {len(existing)} of the required skills for {target_role}. "
        f"Focus first on {', '.join(focus[:3]) if focus else 'portfolio polish'}; this offline plan is ordered by priority and ends with a capstone project."
    )
    return RecommendationResponse(target_role=target_role, summary=summary, skill_recommendations=recs, roadmap=roadmap)
