from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator
from typing import Any, Literal

from pydantic import BaseModel

class ChatThreadCreate(BaseModel):
    """创建会话请求"""

    title: str = Field(default="新会话", min_length=1, max_length=200)

    @field_validator("title", mode="before")#校验字段
    @classmethod
    def normalize_title(cls, value: str) -> str:
        return value.strip()#担心传入的值是否为空


class ChatThreadResponse(BaseModel):
    """会话响应"""

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime



class ChatMessageResponse(BaseModel):
    """历史消息"""

    role: Literal["user", "assistant"]#指定只有两种对象类型，一个用户和llm
    content: str


class ChatHistoryResponse(BaseModel):
    """会话历史响应"""

    thread_id: UUID
    messages: list[ChatMessageResponse]#相当于指定列表的类型，