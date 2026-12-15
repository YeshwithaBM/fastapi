from typing import List, Optional
from .. import models, schemas, Oauth2, database
from fastapi import  Response, status , HTTPException , Depends, APIRouter
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/vote",
    tags=["votes"]
)

@router.post('/',status_code=status.HTTP_201_CREATED)
def vote(vote : schemas.Vote , db : Session = Depends(database.get_db), 
         current_user: models.User = Depends(Oauth2.get_current_user)):
    
    vote_query=db.query(models.Vote).filter(models.Vote.posts_id==vote.post_id
                                     , models.Vote.Users_id== current_user.id)
    found_vote= vote_query.first()
    posts = db.query(models.Post).filter(models.Post.id == vote.post_id).first()
    if ( vote.dir==1):
        if found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT
                                , detail= f"user {current_user.id} has already voted on post {vote.post_id}")
        if  not posts :
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND
                                            , detail= f"posts does not exists")
        new_vote = models.Vote(posts_id = vote.post_id, Users_id=current_user.id)
        db.add(new_vote)
        db.commit()
        return {"message ": "successfuly voted post"}
    
    
    else:
        if not posts :
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND
                                                    , detail= f"posts does not exists")
        if not found_vote:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND
                                , detail= f"vote does not exists")
        vote_query.delete(synchronize_session=False)
        db.commit()
        return {"message ": "successfuly deleted post"}





