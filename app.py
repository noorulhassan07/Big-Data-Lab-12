from fastapi import FastAPI
from pyspark.sql import SparkSession
import os

app = FastAPI()

# ENV VARS
SPARK_MASTER = os.getenv("SPARK_MASTER_URL", "spark://spark_master:7077")
DATA_PATH = os.getenv("DATA_PATH", "/app/student_data.csv")

# CREATE SPARK SESSION
spark = SparkSession.builder \
    .appName("StudentAPI") \
    .master(SPARK_MASTER) \
    .config("spark.driver.host", "api_service") \
    .getOrCreate()

# LOAD DATA
df = spark.read.csv(DATA_PATH, header=True, inferSchema=True)

# FIX COLUMN NAMES
for c in df.columns:
    df = df.withColumnRenamed(c, c.replace(" ", "_"))

@app.get("/")
def home():
    return {"message": "Spark Student API Running!"}

@app.get("/students")
def get_students():
    return {"students": df.toPandas().to_dict(orient="records")}

@app.get("/student/{id}")
def get_student(id: int):
    result = df.filter(df.id == id).toPandas().to_dict(orient="records")
    return {"student": result}

@app.get("/semester/{sem}")
def get_by_semester(sem: int):
    result = df.filter(df.semester == sem).toPandas().to_dict(orient="records")
    return {"semester_students": result}

@app.get("/gpa/{min_gpa}")
def get_by_gpa(min_gpa: float):
    result = df.filter(df.gpa >= min_gpa).toPandas().to_dict(orient="records")
    return {"gpa_filtered_students": result}
