# Contract analysis agent

Check a short contract section against a list of terms. For example, a reviewer
might want to know when a subscription renews and whether the agreement limits
liability. The agent asks a watsonx.ai model for candidate clauses, then checks
each quotation against the text you supplied.

## Try the sample

Use a synthetic contract first. The model receives the text of the last user
message only. Send text you are authorized to share with your model endpoint.

```json
{
  "contract": "This agreement renews automatically for one year unless cancelled 60 days before expiry. Fees are payable monthly.",
  "terms": ["automatic renewal", "liability cap"]
}
```

The request accepts 1 to 8 distinct terms of up to 160 characters each and a
contract of up to 12,000 characters. Each request is independent.

A possible result inside the assistant message is:

```json
{
  "findings": [
    {
      "term": "automatic renewal",
      "status": "review",
      "quote": "renews automatically for one year",
      "reason": "Check the cancellation deadline."
    },
    {
      "term": "liability cap",
      "status": "no_match_reported"
    }
  ]
}
```

- `review` means the quote occurs verbatim. Read the surrounding clause to
  check its meaning and the model's explanation.
- `no_match_reported` means the model did not identify a clause. Check the
  full contract before concluding that a term is absent.
- `unverified` means the evidence was incomplete or the quote did not match.
  The agent withholds both the quote and the explanation.

An incomplete or malformed model response fails the review. A human reviewer
makes the final assessment. This template does not provide legal advice.

## Set up

Use Python 3.11–3.13, Poetry, and a watsonx.ai deployment space. From the
template directory, install Poetry with pipx if needed, then run:

```sh
pipx install poetry
poetry install --with dev
poetry run pytest -q
```

The tests use a mock model and require no credentials. For a live invocation,
prepare local configuration files:

```sh
cp template.env .env
cp config.toml.example config.toml
```

Set `WATSONX_URL`, `WATSONX_SPACE_ID`, and either `WATSONX_APIKEY` or
`WATSONX_TOKEN` in `.env`. Set `url` under `[deployment.online.parameters]`
in `config.toml` to your service URL and select a chat model available in
your region. Keep credentials out of version control.

## Run and deploy

Extract the last message from the example payload. The local service calls
the configured watsonx.ai model.

```sh
query=$(poetry run python -c 'import json; print(json.load(open("examples/request.json"))["messages"][-1]["content"])')
poetry run watsonx-ai template invoke "$query"
```

To create a deployment in the configured space and send the same request:

```sh
poetry run watsonx-ai service new
poetry run watsonx-ai service invoke "$query"
```

The service returns a single synchronous response. Parse the JSON string in
`choices[0].message.content` for the findings. Input errors return a short
message explaining how to correct the request.

## Files and extensions

- `ai_service.py` creates the model client and handles requests.
- `src/contract_analysis_agent/review.py` validates inputs, constructs the
  prompt and verifies quotations.
- `schema/` describes the request and response envelopes.
- `examples/request.json` contains the sample as a chat request.
- `tests/test_review.py` covers the service, schemas and evidence checks.

To check a different term, edit the list in the sample. To support another
input format, convert it to plain text before calling the service. Preserve
spacing during conversion because quotation checks are exact. When adding
a finding field, update the prompt, validate the field in `review` and add
a test for malformed model output.
