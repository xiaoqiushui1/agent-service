from fastapi import APIRouter, Request, Depends,Header
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from app.infra.database import get_session
from app.modules.chat.schemas import ChatRequest
from app.modules.chat.service import ChatService
from fastapi.sse import EventSourceResponse,ServerSentEvent
router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话的接口"])
#定义获取session和agent的方法
def getservice(
        request: Request,
        session: AsyncSession = Depends(get_session)
):     # 1.创建ChatService,获取启动时的全局Agent
    agent = request.app.state.agent
    chatsevice = ChatService(session,agent)
    return chatsevice
#阻塞式的返回
# @router.post("")
# async def chat(
#         request1:ChatRequest,
#         #从请求头获得用户id(user_id)
#         user_id: Annotated[int,Header(alias="x-user-id")],
#         service: ChatService = Depends(getservice)
# ):
#     # 1.调用(异步函数都要用await)
#     response=await service.chat_stream(user_id,request1)#返回值为字符串
#     # 2.返回
#     return response
#sse流式对话
@router.post("",response_class=EventSourceResponse)
async def chat(
        request1:ChatRequest,
        #从请求头获得用户id(user_id)
        user_id: Annotated[int,Header(alias="x-user-id")],
        service: ChatService = Depends(getservice)
):
    # Generator, 用yield不断生成内容，形成动态列表
    async for sse in service.chat_stream(user_id, request1):
        yield sse

