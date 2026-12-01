from sqlalchemy import Column, Integer, String



class User():
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)


class Pet():
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    species = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)


class CharacterCreate():
    hitpoints: int
    num_lives: int
    damage_per_attack: int

