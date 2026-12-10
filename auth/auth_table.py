from .auth_database import Base, engine
from . import model

Base.metadata.create_all(bind=engine)

print("Authentication tables created")