"""Role profiles: baseline skills used when a job description is thin or missing."""

ROLE_PROFILES: dict[str, list[str]] = {
    "Full Stack Developer": ["JavaScript", "React", "Node.js", "Express.js", "HTML", "CSS", "SQL", "MongoDB", "Git", "REST API"],
    "Frontend Developer": ["HTML", "CSS", "JavaScript", "React", "TypeScript", "Git", "Responsive Design", "REST API"],
    "Backend Developer": ["Python", "Node.js", "SQL", "REST API", "PostgreSQL", "Docker", "Git", "Authentication", "Microservices"],
    "Java Developer": ["Java", "Spring Boot", "OOP", "SQL", "MySQL", "REST API", "Git", "Data Structures", "Microservices"],
    "Python Developer": ["Python", "Django", "Flask", "FastAPI", "SQL", "REST API", "Git", "OOP", "Testing"],
    "Data Analyst": ["SQL", "Excel", "Python", "Pandas", "Power BI", "Tableau", "Data Visualization", "Statistics", "Data Analysis"],
    "Data Scientist": ["Python", "Machine Learning", "Pandas", "NumPy", "Scikit-learn", "Statistics", "SQL", "Data Visualization", "Deep Learning"],
    "AI / ML Engineer": ["Python", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "NLP", "Generative AI", "Docker", "Git"],
    "DevOps Engineer": ["Linux", "Docker", "Kubernetes", "AWS", "CI/CD", "Git", "Terraform", "Jenkins", "Bash"],
    "Mobile App Developer": ["Flutter", "Dart", "React Native", "Android", "Kotlin", "REST API", "Firebase", "Git"],
    "Software Developer": ["Data Structures", "Algorithms", "OOP", "Git", "SQL", "Python", "Java", "Operating Systems", "DBMS"],
}


def role_names() -> list[str]:
    return list(ROLE_PROFILES)


def baseline_for(role: str) -> list[str]:
    return ROLE_PROFILES.get(role, ROLE_PROFILES["Software Developer"])
