import os

# Never load development credentials when running tests.
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://test_user:test_password@test-db:5432/youlogix_test",
)
os.environ.setdefault("JWT_SECRET_KEY", "unit-test-only-key-12345678901234567890")
os.environ.setdefault("LLM_API_URL", "http://invalid.test/v1/chat/completions")
os.environ.setdefault("LLM_MODEL", "test-model")
