from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from runner.protocols import Message


class TaskResult(BaseModel):
    status: Literal["complete", "blocked", "in_progress"]
    summary: str = Field(min_length=1)
    verified: bool


def parse_result(raw: str) -> TaskResult:
    # model_validate_json treats malformed JSON as a ValidationError too.
    return TaskResult.model_validate_json(raw)


def repair_prompt(raw: str, error: ValidationError) -> str:
    problems = "\n".join(f"- {'.'.join(map(str, e['loc'])) or 'output'}: {e['msg']}" for e in error.errors())
    return (
        "Your last reply did not match the schema.\n"
        f"Reply:\n{raw}\n\nProblems:\n{problems}\n\n"
        'Return corrected JSON only: {"status": "complete|blocked|in_progress", "summary": str, "verified": bool}'
    )


def get_result(client, prompt: str, max_attempts: int = 3) -> TaskResult:
    messages = [Message(role="user", content=prompt)]
    for _ in range(max_attempts):
        raw = client.chat(messages, max_tokens=512).content
        try:
            return parse_result(raw)
        except ValidationError as error:
            messages += [
                Message(role="assistant", content=raw),
                Message(role="user", content=repair_prompt(raw, error)),
            ]
    raise ValueError(f"No valid result after {max_attempts} attempts")
