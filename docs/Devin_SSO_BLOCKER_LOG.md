# Devin SSO blocker log

## Status

**Blocked: SSO identity-provider details and an authorized integration credential were not supplied.**

## Scope and safe fallback

The capstone does not assume or fabricate a Devin SSO endpoint, client ID, secret, callback URL, or user identity. The review endpoint uses configurable HTTP Basic credentials as a local development gate and returns `401` when credentials are not configured. A correctly authenticated account without the configured `analyst` role receives `403`.

This fallback is not production SSO. Before production use, the bank's identity owner must provide the approved OIDC/SAML provider metadata, client registration, callback/issuer requirements, and role/claim mapping. Store credentials in a managed secret store, not in source control or committed `.env` files.

## Follow-up checklist

- [ ] Obtain Devin/enterprise identity-provider metadata from the identity owner.
- [ ] Confirm analyst role claim and authorization lifecycle.
- [ ] Implement and test the approved SSO integration before production deployment.
- [ ] Remove the development Basic-authenticator after the SSO path is validated.
