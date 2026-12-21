"""Traces da aplicação, exportados por OTLP/HTTP para o Collector."""

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from . import config


def setup() -> None:
    resource = Resource.create({"service.name": config.OTEL_SERVICE_NAME,
                                "deployment.environment.name": config.APP_ENV})
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=f"{config.OTEL_EXPORTER_OTLP_ENDPOINT}/v1/traces")
    provider.add_span_processor(BatchSpanProcessor(exporter, schedule_delay_millis=1000))
    trace.set_tracer_provider(provider)


def capture_content() -> bool:
    return config.APP_ENV == "development"


def capture_question(span, question: str) -> None:
    if capture_content():
        span.set_attribute("app.question", question)


def capture_answer(span, answer: str) -> None:
    if capture_content():
        span.set_attribute("app.answer", answer)


def capture_messages(span, messages: list[dict]) -> None:
    if not capture_content():
        return
    for message in messages:
        role = message.get("role", "")
        content = message.get("content", "")
        if role == "system":
            span.set_attribute("gen_ai.system_message", content)
        elif role == "user":
            span.set_attribute("gen_ai.user_message", content)


tracer = trace.get_tracer("assistant")
