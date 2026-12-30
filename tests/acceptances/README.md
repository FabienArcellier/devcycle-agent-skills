# Acceptance tests

- An acceptance test checks one feature from the business point of view. Its name and its `Rule:` docstring state the business rule, not the function under test.
- Test files are named after the feature they cover, not after a module: `test_<feature>.py`.
- It enters through a public entry point of the application: an API endpoint, a web page or a CLI command. It does not call an internal function to perform the action.
- It checks what the user or the client observes: status, response content, rendered page, exit code, or a business effect such as a recorded order.
- The application code runs for real, from the entry point to the external systems. The database and other services come from [tests/fixtures/README.md](../fixtures/README.md).
- A part of the response that comes from an external system can be simulated in two ways:
  - `requests-mock`, for an HTTP service called by the application;
  - a fixture from `tests/fixtures`.
- Such a fixture stays at a level of abstraction that is understandable from an architecture point of view: it stands for a component visible on an architecture diagram, such as a payment service, an object storage or an identity provider. It does not replace an internal function, class or module.
  - Correct: `with payment_fixtures.payment_service_refuses_card():`
  - Incorrect: `with order_fixtures.patch_compute_total():`
- `unittest.mock` and `monkeypatch` are never used in the test itself.
- Detailed cases, such as every validation error, belong in the unit or integration tests. Acceptance tests cover the main scenario and the important business refusals, such as a missing permission.
- The entry point decides the level: a test that checks a business rule through a public entry point is an acceptance test; a test that calls internal code with an external component is an integration test.
- The writing conventions of `harness/tests-guideline.md` apply.
