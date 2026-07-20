from fastapi import FastAPI, Depends, HTTPException, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta
import pandas as pd
import matplotlib.pyplot as plt
import io

from app.database import SessionLocal, engine
from app import models, schemas, crud
from app.auth import authenticate_user, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="Sistema de Votaciones", version="1.0")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------- AUTENTICACIÓN ----------
@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# ---------- VOTANTES ----------
@app.post("/voters", response_model=schemas.Voter, status_code=201)
def create_voter(
    voter: schemas.VoterCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if crud.get_voter_by_email(db, voter.email):
        raise HTTPException(400, "Email already registered as voter")
    if crud.get_candidate_by_email(db, voter.email):
        raise HTTPException(400, "Email already registered as candidate")
    return crud.create_voter(db, voter)

@app.delete("/voters/{voter_id}", status_code=204)
def delete_voter(
    voter_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    voter = crud.get_voter(db, voter_id)
    if not voter:
        raise HTTPException(404, "Voter not found")
    if voter.has_voted:
        raise HTTPException(400, "Cannot delete voter who has already voted")
    crud.delete_voter(db, voter_id)
    return Response(status_code=204)

@app.get("/voters", response_model=List[schemas.Voter])
def read_voters(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return crud.get_voters(db, skip=skip, limit=limit)

# ---------- CANDIDATOS ----------
@app.post("/candidates", response_model=schemas.Candidate, status_code=201)
def create_candidate(
    candidate: schemas.CandidateCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if candidate.email:
        if crud.get_voter_by_email(db, candidate.email):
            raise HTTPException(400, "Email already registered as voter")
        if crud.get_candidate_by_email(db, candidate.email):
            raise HTTPException(400, "Email already registered as candidate")
    return crud.create_candidate(db, candidate)

@app.get("/candidates", response_model=List[schemas.Candidate])
def read_candidates(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return crud.get_candidates(db, skip=skip, limit=limit)

# ---------- VOTOS ----------
@app.post("/votes", response_model=schemas.Vote, status_code=201)
def create_vote(
    vote: schemas.VoteCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    candidate = crud.get_candidate(db, vote.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    voter = crud.get_voter(db, vote.voter_id)
    if not voter:
        raise HTTPException(status_code=404, detail="Voter not found")
    if voter.has_voted:
        raise HTTPException(status_code=400, detail="Voter has already voted")

    db_vote = models.Vote(voter_id=vote.voter_id, candidate_id=vote.candidate_id)
    db.add(db_vote)
    voter.has_voted = True
    candidate.votes += 1
    db.commit()
    db.refresh(db_vote)
    return db_vote

@app.get("/votes", response_model=List[schemas.Vote])
def read_votes(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return db.query(models.Vote).all()

@app.get("/votes/statistics")
def get_statistics(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    total_voters = db.query(models.Voter).count()
    voted_count = db.query(models.Voter).filter(models.Voter.has_voted == True).count()
    candidates = db.query(models.Candidate).all()
    total_votes = sum(c.votes for c in candidates)
    stats = []
    for c in candidates:
        percentage = (c.votes / total_votes * 100) if total_votes > 0 else 0
        stats.append({
            "candidate_id": c.id,
            "name": c.name,
            "party": c.party,
            "votes": c.votes,
            "percentage": round(percentage, 2)
        })
    return {
        "total_voters": total_voters,
        "voted_count": voted_count,
        "total_votes_cast": total_votes,
        "candidates": stats
    }

@app.get("/votes/chart")
def get_chart(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    candidates = db.query(models.Candidate).all()
    if not candidates:
        raise HTTPException(404, "No candidates to plot")
    data = {"Candidato": [c.name for c in candidates], "Votos": [c.votes for c in candidates]}
    df = pd.DataFrame(data)
    plt.figure(figsize=(10, 6))
    plt.bar(df["Candidato"], df["Votos"], color="skyblue")
    plt.title("Resultados de la votación")
    plt.xlabel("Candidatos")
    plt.ylabel("Número de votos")
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    plt.close()
    return Response(content=buf.getvalue(), media_type="image/png")