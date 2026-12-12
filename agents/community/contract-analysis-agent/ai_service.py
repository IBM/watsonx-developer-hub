def deployable_ai_service(context, url=None, model_id=None):
    import json
    from urllib.parse import urlparse

    from ibm_watsonx_ai import APIClient, Credentials
    from ibm_watsonx_ai.foundation_models import ModelInference

    from contract_analysis_agent.review import read_request, review

    host = urlparse(url).hostname or ""
    client = APIClient(
        credentials=Credentials(
            url=url,
            token=context.generate_token(),
            instance_id=None if host.endswith(".cloud.ibm.com") else "openshift",
        ),
        space_id=context.get_space_id(),
    )
    model = ModelInference(
        model_id=model_id, api_client=client, space_id=context.get_space_id()
    )

    def generate(context):
        try:
            request = read_request(context.get_json())
        except ValueError as error:
            content = (
                str(error)
                + ' Example: {"contract":"Fees are due monthly.","terms":["fees"]}'
            )
        else:
            client.set_token(context.get_token())
            content = json.dumps(review(request, model), ensure_ascii=False)
        message = {"role": "assistant", "content": content}
        return {
            "headers": {"Content-Type": "application/json"},
            "body": {"choices": [{"index": 0, "message": message}]},
        }

    return (generate,)
