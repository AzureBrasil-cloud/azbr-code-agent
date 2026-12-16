# Licensing

`./status.sh` prints the state and last error. Read-only fields of `<Workspace__Dir>/license/state.json`: `state`, `installationId`, `leaseExpiresAtUtc`, `updatedAtUtc`, `lastError` (`code`, `message`, `traceId`). Never read the other files in `license/`.

## States

| State | Meaning | Operator action |
|---|---|---|
| `Unactivated` | Worker refuses to start | `activate` with an Activation Token (operator types it) |
| `WaitingForLease` | Starting. `LeaseAlreadyActive`: retries every 30 s for up to 6 min, then stops (expected on Windows after `stop`, or after a crash). Server unreachable: retries forever | Wait up to 6 min; make sure no second copy of the workspace runs; check network to `codeagent.azurebrasil.cloud:443` |
| `Authorized` | Healthy, polls Azure DevOps about every minute | None |
| `Degraded` | License Server unreachable; finishes current work, takes nothing new after a few minutes, recovers by itself | Check DNS, proxy (`HTTPS_PROXY`), firewall to port 443 |
| `Denied` | Worker stopped: revoked, expired or company disabled | Contact AzureBrasil. After an extension or re-enabling: `start`. After a revocation: License Replacement |
| `Locked` | Worker stopped: credentials cannot be renewed | License Replacement |

## Do not restart first

| Worker log line | Action |
|---|---|
| `Refresh Token not sent again for installationId ...` | **Do not restart** (it can Lock the installation). Contact AzureBrasil first |
| `Could not store the new Refresh Token in ...` | Fix permissions or free disk space on `<Workspace__Dir>/license/` **before** any restart |

Check for both lines in the latest Worker log before suggesting `start` or `restart`.

## Error codes (`lastError.code`)

| Code | Name | Effect | Action |
|---|---|---|---|
| `acb32a1d-74c2-4084-9e03-6dfc61111817` | ActivationTokenInvalid | `activate` fails | Check the whole token was pasted, or ask for a new one |
| `dbb33fd2-fd0f-4297-9f2d-fb00673e3842` | InstallationIdConflict | `activate` fails | Retry; contact AzureBrasil if it repeats |
| `6615ec1b-dc81-46a8-a2b3-1c36134841e9` | LicenseRevoked | Denied | Contact AzureBrasil; License Replacement |
| `20dc8418-c7d1-4eb7-bc0e-9200432d6d56` | LicenseExpired | Denied | Renew with AzureBrasil, then `start` |
| `632d5ff4-c9d1-43ae-8554-b26f71221132` | CustomerDisabled | Denied | Contact AzureBrasil; after re-enabling, `start` |
| `2dca699d-6a76-4d68-ad8d-a41193c06590` | RefreshTokenInvalid | Locked | License Replacement |
| `04cbc1f3-9b23-4d83-a70c-a8aa7f783614` | RefreshTokenExpired | Locked (30 days offline) | License Replacement |
| `95958048-5913-4e9c-a300-48e5338c08f1` | RefreshTokenReuseDetected | Locked (two copies ran) | Stop every copy, then License Replacement |
| `e7ecd5c6-e1de-4619-9581-79f12da94f30` | InstallationLocked | Locked | License Replacement |
| `fc2389d6-0327-4e22-90f3-0e428052aae5` | LeaseAlreadyActive | WaitingForLease (≤ 6 min) | Wait; confirm one instance per workspace |
| `79cbd0b8-dd3e-4a80-b956-d0f4d7990c8e` | RateLimited | Retries by itself | Nothing (for `activate`, wait a minute) |
| `96128cb9-e2d0-4819-8fab-1b9773d59aaf` | Unexpected | Degraded, retries | Contact AzureBrasil if it lasts over 1 hour |
| `25719ddf-9106-4463-ba91-03a1b5eae88b` | AccessTokenInvalid | Renews and retries | If stopped, `start`; contact AzureBrasil if recurring |
| `6b142ee1-cb1d-4f74-9e86-dd3846de89de` | LeaseSessionSuperseded | Takes a new lease | If repeating, another copy of the workspace runs |

An unknown code is treated like an outage (`Degraded`): send it to AzureBrasil.

## License Replacement (operator runs it, never this skill)

Only after AzureBrasil issues a new Activation Token: confirm `status` shows `not running` (else `stop`), then the operator deletes only `<Workspace__Dir>/license/`, runs `activate` with the new token, then `start` and `status`. Never in any other situation.
