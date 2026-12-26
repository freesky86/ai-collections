if __package__:
    from .agent_loop import run_agent_loop
    from .ai_client import create_ai_client
else:
    from agent_loop import run_agent_loop
    from ai_client import create_ai_client


def main() -> None:
    client, model = create_ai_client()
    user_question = "帮我查一下纽约今天的天气"
    final_answer = run_agent_loop(
        client=client,
        user_prompt=user_question,
        model=model,
        max_steps=10,
    )
    print(final_answer)


if __name__ == "__main__":
    main()