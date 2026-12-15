from typing import List, Optional
from .. import models, schemas, Oauth2
from fastapi import  Response, status , HTTPException , Depends, APIRouter
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import  get_db

router = APIRouter(
    prefix= "/posts",
    tags=['posts']
)

@router.get("/",  response_model=List[schemas.PostOut])
# @router.get("/")
def get_posts(db: Session = Depends(get_db),
              current_user :  models.User = Depends(Oauth2.get_current_user)
              , Limit : int =10,skip: int =10, search: Optional[str]=""):
    print(current_user.email)
    # posts= db.query(models.Post).filter(models.Post.content.contains(search)).limit(Limit).all()
    posts = db.query(models.Post, func.count(models.Vote.posts_id).label("votes")).join(
    models.Vote ,models.Vote.posts_id == models.Post.id
    , isouter= True).group_by(models.Post.id).filter(models.Post.content.contains(search)).limit(Limit).all()
    
    return posts


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db),
                 current_user : models.User= Depends(Oauth2.get_current_user)):
    
    new_post=models.Post(owner_id=current_user.id, **post.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post



@router.get("/{id}",  response_model=schemas.PostOut)
def get_post(id : int, db: Session = Depends(get_db),current_user :  models.User= Depends(Oauth2.get_current_user)):
   
    # post=db.query(models.Post).filter(models.Post.id==id).first()
    post = db.query(models.Post, func.count(models.Vote.posts_id).label("votes")).join(
    models.Vote ,models.Vote.posts_id == models.Post.id
    , isouter= True).group_by(models.Post.id).filter(models.Post.id==id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                           detail= f"post with {id} was not found")

    return post


@router.delete('/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int,db: Session = Depends(get_db), current_user:  models.User= Depends(Oauth2.get_current_user)):
    deleted_post= db.query(models.Post).filter(models.Post.id==id )
    post= deleted_post.first()
    if post ==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail=f"post with {id} was not found")
    if post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                             detail="not authorized to perform required action")
    deleted_post.delete(synchronize_session=False)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{id}",  response_model=schemas.Post)
def update_post(id: int , post: schemas.PostCreate, db: Session = Depends(get_db),current_user:  models.User= Depends(Oauth2.get_current_user)):
    updated_post=db.query(models.Post).filter(models.Post.id==id)
    u_posts= updated_post.first()

    if u_posts==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                             detail=f"post with {id} was not found")
    if u_posts.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                             detail="not authorized to perform required action")
    updated_post.update(post.dict(),synchronize_session=False)

    db.commit()

    return updated_post.first()