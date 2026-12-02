from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.schemas import InsuranceAgentContext
from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository


class ChatService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.repository = ChatThreadRepository(session)#初始化类对象，为了用类的查询会话是否为属于当前用户的方法
        self.agent = agent

    async def chat_stream(
        self,
        user_id: int,
        request: ChatRequest,#获取用户输入的消息
    ) -> str:
        # 1.校验会话是否属于当前用户,例如：select * from chat_threads where id='2419e679-9068-45d5-9cf0-38c4190576ac' and user_id=1
        # uuid 查询的时候需要加单引号''
        thread = await self.repository.find_owned(
            request.thread_id,
            user_id,
        )
        if thread is None:
            raise ChatThreadNotFoundError

        # 2.调用Agent
        # 2.1.消息输入
        _input = {"messages": [HumanMessage(content=request.message)]}
        # 2.2.会话ID
        config = {"configurable": {"thread_id": str(request.thread_id)}}
        context =InsuranceAgentContext(user_id=user_id)
        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            context=context,
            version="v3",
        )

        # 2.3.只读取消息中的文本增量
        async for message in stream.messages:
            async for chunk in message.text:
                yield ServerSentEvent(data=chunk, event="message")
        # 2.4.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")

