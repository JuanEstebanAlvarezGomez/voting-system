from sqlalchemy.orm import Session
from app import models, schemas

def get_voter(db: Session, voter_id: int):
    return db.query(models.Voter).filter(models.Voter.id == voter_id).first()

def get_voter_by_email(db: Session, email: str):
    return db.query(models.Voter).filter(models.Voter.email == email).first()

def get_voters(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Voter).offset(skip).limit(limit).all()

def create_voter(db: Session, voter: schemas.VoterCreate):
    db_voter = models.Voter(name=voter.name, email=voter.email)
    db.add(db_voter)
    db.commit()
    db.refresh(db_voter)
    return db_voter

def delete_voter(db: Session, voter_id: int):
    voter = get_voter(db, voter_id)
    if voter:
        db.delete(voter)
        db.commit()
    return voter

def get_candidate(db: Session, candidate_id: int):
    return db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()

def get_candidate_by_email(db: Session, email: str):
    return db.query(models.Candidate).filter(models.Candidate.email == email).first()

def get_candidates(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Candidate).offset(skip).limit(limit).all()

def create_candidate(db: Session, candidate: schemas.CandidateCreate):
    db_candidate = models.Candidate(
        name=candidate.name,
        party=candidate.party,
        email=candidate.email
    )
    db.add(db_candidate)
    db.commit()
    db.refresh(db_candidate)
    return db_candidate

def create_vote(db: Session, vote: schemas.VoteCreate):
    db_vote = models.Vote(voter_id=vote.voter_id, candidate_id=vote.candidate_id)
    db.add(db_vote)
    db.commit()
    db.refresh(db_vote)
    return db_vote