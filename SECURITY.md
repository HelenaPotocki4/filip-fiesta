# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| latest  | ✅ Yes             |
| older   | ❌ No              |

## Reporting a Vulnerability

**⚠️ Do NOT open a public issue for security vulnerabilities.**

If you discover a security vulnerability, please report it responsibly:

1. **Email**: Send details to the repository maintainer (see profile)
2. **GitHub Security Advisories**: Use the [Security tab](../../security/advisories/new) to report privately
3. **Include**:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

## Response Timeline

- **Acknowledgment**: Within 48 hours
- **Assessment**: Within 1 week
- **Fix**: Depends on severity (Critical: ASAP, High: 1 week, Medium: 2 weeks)

## Security Best Practices for Contributors

When contributing code, ensure:

- [ ] No secrets or credentials committed (use environment variables)
- [ ] Input validation on all user-facing endpoints
- [ ] SQL injection prevention (use parameterized queries / ORM)
- [ ] Authentication checks on sensitive operations
- [ ] Sensitive data not logged
- [ ] Dependencies from trusted sources only
- [ ] No hardcoded passwords, tokens, or API keys

## Scope

This policy applies to the project repository and its official releases.
Third-party dependencies have their own security policies.
