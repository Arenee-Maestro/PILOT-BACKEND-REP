from dotenv import load_dotenv

load_dotenv()

from life_routines import create_app

app = create_app("development")
