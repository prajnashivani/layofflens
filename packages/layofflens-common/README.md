# layofflens-common

Internal Python package shared by all backend services.

**Allowed imports:** logging, tracing, RabbitMQ event envelope/publisher/consumer, base settings.

**Not allowed:** business logic, service-specific code, database models.

Install in a service venv:

```bash
pip install -e ../../packages/layofflens-common[dev]
```
