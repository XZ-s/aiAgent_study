import json
from pydantic import BaseModel, Field

class UserInfo(BaseModel):
    name: str = Field(description="用户的姓名")
    age: int = Field(description="用户的年龄")

schema_str = json.dumps(UserInfo.model_json_schema(), ensure_ascii=False,indent=2)
print(schema_str)
