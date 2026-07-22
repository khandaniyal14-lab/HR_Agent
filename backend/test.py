from app.resumes.service import process_resume


text = process_resume(
    "uploads/Daniyal Khan_CV.pdf"
)


print(text)