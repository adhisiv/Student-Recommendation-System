from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")

db = client["student_management"]

users_collection = db["users"]
students_collection = db["students"]