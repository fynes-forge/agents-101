from pydantic import BaseModel, ValidationError  # noqa: F401

from runner.protocols import Message  # noqa: F401


class TaskResult(BaseModel):
    # TODO: status (only "complete", "blocked" or "in_progress"), summary (non-empty), verified (bool)
    pass


def parse_result(raw: str) -> TaskResult:
    # TODO: validate the raw JSON string in one step so bad JSON and bad fields both raise ValidationError
    raise NotImplementedError


def repair_prompt(raw: str, error: ValidationError) -> str:
    # TODO: show the model its own output and the validation errors, ask for corrected JSON only
    raise NotImplementedError


def get_result(client, prompt: str, max_attempts: int = 3) -> TaskResult:
    # TODO: call the client, try parse_result, on failure send repair_prompt back
    # TODO: after max_attempts raise ValueError instead of looping forever
    raise NotImplementedError
