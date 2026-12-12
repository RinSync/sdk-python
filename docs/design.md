# Build asynchronous bot SDK

Status: draft / 0.1.0

Use origin-specific scoped credentials and asyncio-compatible transport. Validate event envelope, deduplicate event IDs, bound retries, prohibit redirects with credentials. Initial models first.

## Acceptance criteria

- Component follows the versioned protocol and fails closed on unsupported versions.
- Unit and integration tests cover invalid inputs and authorization failures.
- Cross-instance behavior is verified with independent authorities before claiming compatibility.
- No secrets in Git; document known limitations and deployment requirements.
