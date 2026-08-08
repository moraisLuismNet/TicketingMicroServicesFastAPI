from pydantic import BaseModel


class UsersBatchRequest(BaseModel):
    ids: list[int]
