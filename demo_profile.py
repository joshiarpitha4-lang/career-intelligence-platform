from careercast.profile import UserProfile

print(UserProfile(name="Sam", skills=["py", "sql"], education_level="Bachelor's", years_experience=2))
try:
    UserProfile(name="Sam", skills=["cooking"], education_level="Bachelor's", years_experience=2)
except Exception as e:
    print("Validation error (expected):", e)
