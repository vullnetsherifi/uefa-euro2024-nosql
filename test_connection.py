from pymongo import MongoClient

client = MongoClient("mongodb+srv://vs31791_db_user:wJaTgw1KWjYKclK3@football-analytics.wzeuhrt.mongodb.net/?appName=football-analytics")

db = client["football"]
print("Lidhja me MongoDB funksionon!")
print("Databazat:", client.list_database_names())