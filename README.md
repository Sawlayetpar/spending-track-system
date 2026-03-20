# Spending Management System

This project is Spending Management that consists of Streamlit Fronted Application & FastAPI Backend Server

## Project Structure

- **front/**: Contains the Streamlit application code.
- **back/**: Contains the FastAPI backend server code.
- **requirements.txt**: Lists the required Python packages.
- **README.md**: Provides an overview and instructions for the project


## Setup Instructions
**Install dependencies:**:
```commandline
pip install -r requirements.txt
```
**Run the FastAPI server:**:
``` commandline
uvicorn server:app --app-dir back --reload
```
**Run the Streamlit app:**:
```commandline
streamlit run front/app.py
```