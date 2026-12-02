---
name: azure-explore
description: "Read-only Azure environment exploration using Azure CLI (az), correlated with official Microsoft Learn documentation. Use when inspecting live Azure resources, configuration, RBAC, networking, App Services, AKS, storage, or comparing real Azure state against Microsoft guidance. Never creates, modifies, or deletes Azure resources."
---

# Azure Explore (Read-Only)

Inspect live Azure infrastructure strictly **read-only** via Azure CLI (`az`) and correlate observed configuration with official Microsoft documentation.

## Prerequisites & Dependencies

- **Required:** Azure CLI (`az`) installed on `PATH` and authenticated (`az login` or workload/service-principal identity) with read-only permissions (e.g. `Reader`) on the target subscription/resource group.
- **Optional:** Microsoft Learn MCP server (`https://learn.microsoft.com/api/mcp`) for up-to-date official Azure docs, SKUs, limits, and configuration guidance. Use whichever Microsoft Learn server answers in this session (repository or global config), identified by its tools.

Before querying, verify Azure CLI availability and active context (`az account show --query "{name:name, id:id, tenantId:tenantId, user:user.name}" -o json`). If `az` is missing or not logged in, stop and report the exact prerequisite needed.

## How to Work

1. **Conceptual Azure question:** answer directly, consulting Microsoft Learn (when available) for exact limits, SKUs, preview features, or current documentation.
2. **Question about the live environment:** inspect with read-only `az` CLI commands. Never guess resource names, IDs, SKUs, networking rules, or state.
3. **Why does the environment behave a certain way?** Inspect live configuration via `az`, compare against official Microsoft guidance, and explain the exact delta between observed state and recommended/expected behavior.

## Azure CLI Rules (Strict Read-Only)

- **Read-only verbs only:** `list`, `show`, `get`, `check`, `query`, `account show`, `account list`, `graph query` (Azure Resource Graph).
- **Forbidden:** any mutating or secret-retrieving operation — never run `create`, `update`, `delete`, `set`, `add`, `remove`, `start`, `stop`, `restart`, `assign`, `purge`, `deploy`, `list-keys`, `show-connection-string`, `list-secrets`, `get-access-token`, or `keyvault secret show`.
- **Keep queries scoped and bounded:** filter with `--resource-group`, `--name`, `--subscription`, and JMESPath `--query` + `-o json` instead of dumping whole subscriptions unfiltered.
- **Authorization errors:** if `az` returns `AuthorizationFailed` or `Forbidden`, report clearly that the signed-in principal lacks permission on that scope. Never attempt workarounds or privilege escalation.

## Handling Azure Service / Dependency Failures

- If Azure CLI returns an Azure service error (such as `InternalServerError` or `ServiceUnavailable`), stop querying the affected item and report a dependency failure immediately.
- Do not retry in a loop, split time ranges, or switch endpoints unless the user explicitly asks to troubleshoot further.
- Preserve the service name, queried scope, error code, sanitized error message, timestamp, and correlation/tracking ID if returned. Never fabricate missing fields.
- State clearly: `"Azure API returned <error code>; requested data is unavailable."` Do not substitute zero, `"No results found"`, or a healthy status for a failed query.
- Distinguish Azure service errors from authorization failures, invalid CLI syntax, missing extensions, and timeouts.

## Security & Secret Discipline

- Never fabricate Azure resources, properties, IDs, or CLI output.
- Never retrieve, request, or print credentials, API keys, storage keys, SAS tokens, Key Vault secret values, connection strings, or access tokens.
- Never claim to have changed the Azure environment.

## Output Format

Return concise Markdown clearly separated into:

1. **Observed Configuration** — verified facts from Azure CLI, citing subscription, resource group, and resource names.
2. **Finding** — what the observed configuration means for the question or symptom.
3. **Microsoft Guidance** — relevant official guidance (with links when Microsoft Learn was consulted).
4. **Suggested Verification / Recommendation** — clearly labeled next steps for the engineer/operator.

Explicitly note anything that could not be observed (missing RBAC permission, resource not found, or API failure).
