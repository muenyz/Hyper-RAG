import asyncio
from langchain.agents import create_agent
from langchain_core.language_models import FakeListChatModel
from langchain_core.messages import HumanMessage

class SpyModel(FakeListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self

    # Intercept the underlying ainvoke call to inspect the config
    async def ainvoke(self, input, config=None, **kwargs):
        if config is None:
            print("❌ BUG REPRODUCED: config is completely dropped! (config is None)")
        else:
            print(f"✅ FIX WORKS: config received with tags: {config.get('tags')}")
        
        return await super().ainvoke(input, config=config, **kwargs)

async def main():
    model = SpyModel(responses=["I am a spy"])
    agent = create_agent(model=model, tools=[])
    
    # We explicitly pass a config with a specific tag at the top level
    test_config = {"tags":["expected_parent_tag"]}
    
    await agent.ainvoke(
        {"messages":[HumanMessage(content="Hello")]}, 
        config=test_config
    )

if __name__ == "__main__":
    asyncio.run(main())