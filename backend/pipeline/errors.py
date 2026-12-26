class PipelineError(Exception):
    """A data contract was broken. The build stops and publishes nothing."""


def require(condition, message):
    if not condition:
        raise PipelineError(message)
